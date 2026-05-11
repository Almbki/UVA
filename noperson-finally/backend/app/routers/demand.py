"""Demand / order router — mirrors the Java DemandController + AllDemandServiceImpl.

Status codes (matching SprayDemandStatusEnum):
  0 = pending (待接取)
  1 = accepted/processing (处理中)
  2 = in-progress (作业中)
  3 = completed (已完成)
  5 = cancelled (已取消)

Flow:  0 → accept → 1 → start → 2 → complete → 3
       0/1 → cancel → 5
"""

import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Path, Query, Body
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.models import (
    OrderDemand,
    SystemConfig,
    SysUser,
    UserFlyer,
    SettlementRecord,
    TransactionRecord,
)
from app.schemas.schemas import OrderDemandDTO
from app.utils.response import ok, error

logger = logging.getLogger(__name__)

router = APIRouter(tags=["需求订单"])

# ---------------------------------------------------------------------------
# Status / type constants (matches Java SprayDemandStatusEnum / OrderTypeEnum)
# ---------------------------------------------------------------------------
STATUS_PENDING = 0      # 待接取
STATUS_ACCEPTED = 1     # 处理中 (accepted)
STATUS_IN_PROGRESS = 2  # 作业中
STATUS_COMPLETED = 3    # 已完成
STATUS_CANCELLED = 5    # 已取消

ORDER_TYPE_SPRAY = 1
ORDER_TYPE_INSPECTION = 2

STATUS_DESC = {
    0: "待接取",
    1: "处理中",
    2: "作业中",
    3: "已完成",
    5: "已取消",
}

ORDER_TYPE_DESC = {
    1: "喷洒",
    2: "巡检",
}


# ===================================================================
# 1. POST /demand/order/create — create new demand order
# ===================================================================
@router.post("/demand/order/create")
async def create_order(
    dto: OrderDemandDTO = Body(...),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """农户创建订单（支持喷洒和巡检）"""
    farmer_id = int(current_user.get("sub", 0))

    # --- validation ---------------------------------------------------
    if dto.order_type is None:
        return error("订单类型不能为空", code=400)

    if dto.budget is None or dto.budget <= 0:
        return error("预算必须大于0", code=400)

    if dto.land_area is None or dto.land_area <= 0:
        return error("地块面积必须大于0", code=400)

    # Type-specific validation
    if dto.order_type == ORDER_TYPE_SPRAY:
        if not dto.pest_type or not dto.pest_type.strip():
            return error("病虫害类型不能为空", code=400)
    elif dto.order_type == ORDER_TYPE_INSPECTION:
        if not dto.inspection_purpose or not dto.inspection_purpose.strip():
            return error("巡检目的不能为空", code=400)
        if not dto.expected_resolution:
            return error("期望分辨率不能为空", code=400)

    # --- check farmer balance -----------------------------------------
    farmer_result = await db.execute(
        select(SysUser).where(SysUser.user_id == farmer_id)
    )
    farmer = farmer_result.scalar_one_or_none()
    if farmer is None:
        return error("农户不存在", code=404)

    current_balance = float(farmer.balance or 0)
    if current_balance < float(dto.budget):
        return error("农户余额不足，请先充值", code=400)

    # --- deduct balance -----------------------------------------------
    farmer.balance = current_balance - float(dto.budget)
    db.add(farmer)

    # --- parse expected_time ------------------------------------------
    expected_time = None
    if dto.expected_time:
        try:
            expected_time = datetime.fromisoformat(dto.expected_time)
        except (ValueError, TypeError):
            pass

    now = datetime.now()

    # --- create demand record -----------------------------------------
    demand = OrderDemand(
        farmer_id=farmer_id,
        order_type=dto.order_type,
        land_name=dto.land_name,
        land_boundary=dto.land_boundary,
        crop_type=dto.crop_type,
        pest_type=dto.pest_type,
        inspection_purpose=dto.inspection_purpose,
        expected_resolution=dto.expected_resolution,
        land_location=dto.land_location,
        land_area=dto.land_area,
        expected_time=expected_time,
        budget=dto.budget,
        payment_amount=float(dto.budget),
        status=STATUS_PENDING,
        payment_status=1,          # 已通过余额扣款
        payment_time=now,
        payment_method="balance",
        create_time=now,
        update_time=now,
    )
    db.add(demand)
    await db.flush()              # demand.demand_id now available

    # --- transaction record (farmer expense) --------------------------
    order_desc = ORDER_TYPE_DESC.get(dto.order_type, "未知")
    tx = TransactionRecord(
        user_id=farmer_id,
        amount=float(dto.budget),
        transaction_type="expense",
        status=1,
        description=f"创建订单支付{order_desc}费用",
        related_demand_id=demand.demand_id,
        create_time=now,
    )
    db.add(tx)
    await db.commit()
    await db.refresh(demand)

    message = f"{order_desc}需求发布成功，等待匹配飞手"
    return ok({"message": message, "order_id": demand.demand_id})


# ===================================================================
# 2. POST /demand/spray/publish — alias for create
# ===================================================================
@router.post("/demand/spray/publish")
async def publish_spray_demand(
    dto: OrderDemandDTO = Body(...),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """发布喷洒需求（兼容旧接口，实际调用 createOrder 逻辑）"""
    return await create_order(dto, current_user, db)


# ===================================================================
# 3. GET /demand/spray/farmer/list — farmer's demand list (paginated)
# ===================================================================
@router.get("/demand/spray/farmer/list")
async def get_farmer_demand_list(
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    statusStr: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """农户查看自己所有需求列表"""
    farmer_id = int(current_user.get("sub", 0))
    status_int = _parse_status(statusStr)
    return await _get_farmer_demands(db, farmer_id, page_num, page_size, status_int, None)


# ===================================================================
# 4. GET /demand/farmer/all-list — same as above (all types)
# ===================================================================
@router.get("/demand/farmer/all-list")
async def get_farmer_all_list(
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    statusStr: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """农户查看自己所有需求列表（包含喷洒和巡检）"""
    farmer_id = int(current_user.get("sub", 0))
    status_int = _parse_status(statusStr)
    return await _get_farmer_demands(db, farmer_id, page_num, page_size, status_int, None)


# ===================================================================
# 5. GET /demand/spray/farmer/spray-only
# ===================================================================
@router.get("/demand/spray/farmer/spray-only")
async def get_farmer_spray_demands(
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    statusStr: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """农户只查看自己的喷洒需求"""
    farmer_id = int(current_user.get("sub", 0))
    status_int = _parse_status(statusStr)
    return await _get_farmer_demands(db, farmer_id, page_num, page_size, status_int, ORDER_TYPE_SPRAY)


# ===================================================================
# 6. GET /demand/spray/farmer/inspection-only
# ===================================================================
@router.get("/demand/spray/farmer/inspection-only")
async def get_farmer_inspection_demands(
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    statusStr: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """农户只查看自己的巡检需求"""
    farmer_id = int(current_user.get("sub", 0))
    status_int = _parse_status(statusStr)
    return await _get_farmer_demands(db, farmer_id, page_num, page_size, status_int, ORDER_TYPE_INSPECTION)


# ===================================================================
# 7. GET /demand/{demandId} — demand detail
# ===================================================================
@router.get("/demand/{demandId}")
async def get_demand_detail(
    demandId: str = Path(..., description="需求ID"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取需求详情"""
    if demandId == "NaN" or not demandId.isdigit():
        return ok(None)

    demand_id = int(demandId)
    user_id = int(current_user.get("sub", 0))
    role = current_user.get("role", "")

    result = await db.execute(
        select(OrderDemand).where(OrderDemand.demand_id == demand_id)
    )
    demand = result.scalar_one_or_none()
    if demand is None:
        return error("需求不存在")

    # Farmer can only view own demands; flyer can view all
    if role == "farmer" and demand.farmer_id != user_id:
        return error("无权限查看此需求")

    vo = await _demand_to_vo(demand, db)
    return ok(vo)


# ===================================================================
# 8. POST /demand/cancel/{demandId} — cancel demand
# ===================================================================
@router.post("/demand/cancel/{demandId}")
async def cancel_demand(
    demandId: str = Path(..., description="需求ID"),
    reason: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """农户取消需求"""
    if not demandId.isdigit():
        return error("需求ID格式错误", code=400)

    demand_id = int(demandId)
    farmer_id = int(current_user.get("sub", 0))

    result = await db.execute(
        select(OrderDemand).where(OrderDemand.demand_id == demand_id)
    )
    demand = result.scalar_one_or_none()
    if demand is None:
        return error("需求不存在")

    # --- permission: farmer must own the demand -----------------------
    if demand.farmer_id != farmer_id:
        return error("您没有权限取消此需求")

    # --- status must be 0 or 1 ----------------------------------------
    if demand.status not in (STATUS_PENDING, STATUS_ACCEPTED):
        return error("当前状态不允许取消需求")

    now = datetime.now()

    # --- refund if already paid ----------------------------------------
    need_refund = (
        demand.payment_status == 1
        and demand.payment_amount is not None
        and float(demand.payment_amount) > 0
    )
    refund_amount = float(demand.payment_amount) if need_refund and demand.payment_amount is not None else 0.0

    demand.status = STATUS_CANCELLED
    demand.cancel_time = now
    demand.cancel_reason = reason
    demand.update_time = now

    if need_refund:
        farmer_result = await db.execute(
            select(SysUser).where(SysUser.user_id == farmer_id)
        )
        farmer = farmer_result.scalar_one_or_none()
        if farmer:
            farmer.balance = float(farmer.balance or 0) + refund_amount
            db.add(farmer)

            order_desc = ORDER_TYPE_DESC.get(demand.order_type, "未知")
            tx = TransactionRecord(
                user_id=farmer_id,
                amount=refund_amount,
                transaction_type="income",
                status=1,
                description=f"订单取消退款 - {order_desc}订单",
                related_demand_id=demand_id,
                create_time=now,
            )
            db.add(tx)

    await db.commit()

    logger.info("需求取消: demandId=%s, farmerId=%s, reason=%s", demand_id, farmer_id, reason)
    return ok("需求取消成功")


# ===================================================================
# 9. POST /demand/spray/accept/{demandId} — flyer accepts demand
# ===================================================================
@router.post("/demand/spray/accept/{demandId}")
async def accept_demand(
    demandId: str = Path(..., description="需求ID"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """飞手接单"""
    if not demandId.isdigit():
        return error("需求ID格式错误", code=400)

    demand_id = int(demandId)
    flyer_id = int(current_user.get("sub", 0))

    # --- global flyer-order ban check ---------------------------------
    if await _is_flyer_order_banned(db):
        return error("由于天气问题，目前禁止接单！")

    # --- flyer must not have unfinished orders -------------------------
    if await _has_unfinished_order(db, flyer_id):
        return error("您有未完成的订单，无法接新单")

    # --- fetch demand --------------------------------------------------
    result = await db.execute(
        select(OrderDemand).where(OrderDemand.demand_id == demand_id)
    )
    demand = result.scalar_one_or_none()
    if demand is None:
        return error("需求不存在")

    # --- status must be pending (0) ------------------------------------
    if demand.status != STATUS_PENDING:
        return error("需求状态错误，无法接取")

    now = datetime.now()

    demand.flyer_id = flyer_id
    demand.status = STATUS_ACCEPTED
    demand.accept_time = now
    demand.update_time = now

    # If already paid, set payment_amount from budget
    if demand.payment_status == 1:
        demand.payment_amount = float(demand.budget) if demand.budget else 0.0

    await db.commit()
    await db.refresh(demand)

    vo = await _demand_to_vo(demand, db)
    logger.info("飞手接单成功: demandId=%s, flyerId=%s", demand_id, flyer_id)
    return ok(vo)


# ===================================================================
# 10. POST /demand/start-work — start work on demand
# ===================================================================
@router.post("/demand/start-work")
async def start_work(
    params: dict = Body(...),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """飞手开始工作"""
    demand_id = _extract_demand_id(params)
    if demand_id is None:
        return error("需求ID不能为空")

    flyer_id = int(current_user.get("sub", 0))

    result = await db.execute(
        select(OrderDemand).where(OrderDemand.demand_id == demand_id)
    )
    demand = result.scalar_one_or_none()
    if demand is None:
        return error("需求不存在")

    # --- verify flyer ownership ----------------------------------------
    if demand.flyer_id != flyer_id:
        return error("您没有权限操作此需求")

    # --- status must be 1 (accepted) -----------------------------------
    if demand.status != STATUS_ACCEPTED:
        return error("需求状态错误，无法开始工作")

    now = datetime.now()
    demand.status = STATUS_IN_PROGRESS
    demand.start_time = now
    demand.update_time = now

    await db.commit()

    logger.info("飞手开始工作: demandId=%s, flyerId=%s", demand_id, flyer_id)
    return ok(True)


# ===================================================================
# 11. POST /demand/complete-work — complete work
# ===================================================================
@router.post("/demand/complete-work")
async def complete_work(
    params: dict = Body(...),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """飞手完成作业并确认（平台抽成 10%，飞手获得 90%）"""
    demand_id = _extract_demand_id(params)
    if demand_id is None:
        return error("需求ID不能为空")

    flyer_id = int(current_user.get("sub", 0))

    result = await db.execute(
        select(OrderDemand).where(OrderDemand.demand_id == demand_id)
    )
    demand = result.scalar_one_or_none()
    if demand is None:
        return error("需求不存在")

    # --- verify flyer ownership ----------------------------------------
    if demand.flyer_id is None:
        return error("订单未分配飞手，请先接单")

    if demand.flyer_id != flyer_id:
        return error("无权操作此订单: 订单属于其他飞手")

    # --- status must be 1 (accepted) or 2 (in-progress) ----------------
    if demand.status not in (STATUS_ACCEPTED, STATUS_IN_PROGRESS):
        return error("需求状态错误，无法执行此操作")

    now = datetime.now()
    demand.status = STATUS_COMPLETED
    demand.complete_time = now
    demand.update_time = now

    # --- settlement: platform fee 10%, flyer income 90% ----------------
    order_amount = float(demand.payment_amount) if demand.payment_amount else float(demand.budget or 0)

    if order_amount > 0:
        platform_fee = order_amount * 0.1
        flyer_income = order_amount - platform_fee

        # Credit flyer balance
        flyer_user_result = await db.execute(
            select(SysUser).where(SysUser.user_id == flyer_id)
        )
        flyer_user = flyer_user_result.scalar_one_or_none()
        if flyer_user:
            flyer_user.balance = float(flyer_user.balance or 0) + flyer_income
            db.add(flyer_user)

            # Transaction record for flyer income
            tx = TransactionRecord(
                user_id=flyer_id,
                amount=flyer_income,
                transaction_type="income",
                status=1,
                description="订单完成收入",
                related_demand_id=demand_id,
                create_time=now,
            )
            db.add(tx)

        # Settlement record
        settlement = SettlementRecord(
            flyer_id=flyer_id,
            order_id=demand_id,
            order_type="demand",
            order_amount=order_amount,
            platform_fee=platform_fee,
            flyer_income=flyer_income,
            status=1,
            settlement_time=now,
            create_time=now,
        )
        db.add(settlement)

    # --- update flyer completed_orders ---------------------------------
    flyer_info_result = await db.execute(
        select(UserFlyer).where(UserFlyer.user_id == flyer_id)
    )
    flyer_info = flyer_info_result.scalar_one_or_none()
    if flyer_info:
        flyer_info.completed_orders = (flyer_info.completed_orders or 0) + 1
        db.add(flyer_info)

    await db.commit()

    logger.info(
        "飞手完成作业: demandId=%s, flyerId=%s, amount=%.2f",
        demand_id, flyer_id, order_amount,
    )
    return ok(True)


# ===================================================================
# 12. GET /demand/spray/flyer/all-demands — available for flyers
# ===================================================================
@router.get("/demand/spray/flyer/all-demands")
async def get_flyer_all_demands(
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    skill_level: Optional[str] = Query(None),
    location: Optional[str] = Query(None),
    statusStr: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """飞手查询所有农户需求列表（主要展示待接取的需求）"""
    if await _is_flyer_order_banned(db):
        return _paginate(page_num, page_size, 0, [])

    status_int = _parse_status(statusStr)

    # Default to pending when no status specified
    if status_int is None:
        stmt = select(OrderDemand).where(OrderDemand.status == STATUS_PENDING)
    else:
        stmt = select(OrderDemand).where(OrderDemand.status == status_int)

    if location and location.strip():
        stmt = stmt.where(OrderDemand.land_location.like(f"%{location.strip()}%"))

    # Count
    count_result = await db.execute(select(func.count()).select_from(stmt.subquery()))
    total = count_result.scalar() or 0

    # Paginate
    stmt = stmt.order_by(OrderDemand.create_time.desc())
    stmt = stmt.offset((page_num - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    demands = result.scalars().all()

    # Convert to VO, anonymize farmer_id
    vos = []
    for d in demands:
        vo = await _demand_to_vo(d, db)
        vo["farmer_id"] = None          # protect farmer privacy
        vos.append(vo)

    return _paginate(page_num, page_size, total, vos)


# ===================================================================
# 13. GET /demand/spray/flyer/spray-only — spray demands for flyers
# ===================================================================
@router.get("/demand/spray/flyer/spray-only")
async def get_flyer_spray_demands(
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    skill_level: Optional[str] = Query(None),
    location: Optional[str] = Query(None),
    statusStr: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """飞手只查询喷洒需求列表"""
    return await _get_flyer_demands_by_type(
        db, page_num, page_size, location, statusStr, ORDER_TYPE_SPRAY
    )


# ===================================================================
# 14. GET /demand/spray/flyer/inspection-only — inspection for flyers
# ===================================================================
@router.get("/demand/spray/flyer/inspection-only")
async def get_flyer_inspection_demands(
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    skill_level: Optional[str] = Query(None),
    location: Optional[str] = Query(None),
    statusStr: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """飞手只查询巡检需求列表"""
    return await _get_flyer_demands_by_type(
        db, page_num, page_size, location, statusStr, ORDER_TYPE_INSPECTION
    )


# ===================================================================
# 15. GET /demand/spray/flyer/my-demands — flyer's accepted demands
# ===================================================================
@router.get("/demand/spray/flyer/my-demands")
async def get_flyer_my_demands(
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    statusStr: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """飞手查询自己已接单的需求列表"""
    flyer_id = int(current_user.get("sub", 0))
    status_int = _parse_status(statusStr)

    stmt = select(OrderDemand).where(OrderDemand.flyer_id == flyer_id)

    if status_int is not None:
        stmt = stmt.where(OrderDemand.status == status_int)

    count_result = await db.execute(select(func.count()).select_from(stmt.subquery()))
    total = count_result.scalar() or 0

    stmt = stmt.order_by(OrderDemand.accept_time.desc())
    stmt = stmt.offset((page_num - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    demands = result.scalars().all()

    vos = [await _demand_to_vo(d, db) for d in demands]
    return _paginate(page_num, page_size, total, vos)


# ===================================================================
# 16. GET /demand/system/flyer-order-status — system config
# ===================================================================
@router.get("/demand/system/flyer-order-status")
async def get_flyer_order_status(
    db: AsyncSession = Depends(get_db),
):
    """获取飞手接单控制状态"""
    is_banned = await _is_flyer_order_banned(db)
    return ok(is_banned)


# ===================================================================
# 17. POST /demand/spray/match — placeholder matching
# ===================================================================
@router.post("/demand/spray/match")
async def match_spray_demand(
    dto: OrderDemandDTO = Body(...),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """智能匹配飞手和设备（placeholder）"""
    return ok([])


# ===================================================================
# Helper functions
# ===================================================================

def _parse_status(status_str: Optional[str]) -> Optional[int]:
    """Parse status string to int; returns None when invalid / empty."""
    if status_str and status_str.strip() and status_str != "undefined":
        try:
            return int(status_str)
        except (ValueError, TypeError):
            return None
    return None


def _extract_demand_id(params: dict) -> Optional[int]:
    """Extract ``demandId`` from an arbitrary JSON body."""
    val = params.get("demandId")
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return int(val)
    if isinstance(val, str) and val.isdigit():
        return int(val)
    return None


async def _is_flyer_order_banned(db: AsyncSession) -> bool:
    """Return True when the system-wide flyer order ban is active."""
    result = await db.execute(
        select(SystemConfig).where(SystemConfig.config_key == "flyer_order_banned")
    )
    cfg = result.scalar_one_or_none()
    return cfg.config_value == "true" if cfg else False


async def _has_unfinished_order(db: AsyncSession, flyer_id: int) -> bool:
    """Check whether *flyer_id* has any demand NOT in completed / cancelled."""
    result = await db.execute(
        select(func.count()).select_from(OrderDemand).where(
            and_(
                OrderDemand.flyer_id == flyer_id,
                OrderDemand.status.notin_([STATUS_COMPLETED, STATUS_CANCELLED]),
            )
        )
    )
    return (result.scalar() or 0) > 0


async def _get_username(db: AsyncSession, user_id: int) -> Optional[str]:
    """Look up ``username`` for *user_id*."""
    result = await db.execute(
        select(SysUser.username).where(SysUser.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def _demand_to_vo(demand: OrderDemand, db: AsyncSession) -> dict:
    """Convert an ``OrderDemand`` entity into the JSON-safe VO dict."""
    flyer_name = await _get_username(db, demand.flyer_id) if demand.flyer_id else None
    farmer_name = await _get_username(db, demand.farmer_id) if demand.farmer_id else None

    status = demand.status
    order_type = demand.order_type
    payment_status = demand.payment_status

    return {
        "demand_id": demand.demand_id,
        "farmer_id": demand.farmer_id,
        "flyer_id": demand.flyer_id,
        "flyer_name": flyer_name,
        "farmer_name": farmer_name,
        "report_id": demand.report_id,
        "land_name": demand.land_name,
        "land_id": demand.land_id,
        "land_location": demand.land_location,
        "crop_type": demand.crop_type,
        "pest_type": demand.pest_type,
        "land_area": demand.land_area,
        "budget": float(demand.budget) if demand.budget else None,
        "expected_time": demand.expected_time.isoformat() if demand.expected_time else None,
        "status": status,
        "status_desc": STATUS_DESC.get(status, "未知状态"),
        "order_type": order_type,
        "order_type_desc": ORDER_TYPE_DESC.get(order_type, "未知类型"),
        "inspection_purpose": demand.inspection_purpose,
        "expected_resolution": demand.expected_resolution,
        "accept_time": demand.accept_time.isoformat() if demand.accept_time else None,
        "start_time": demand.start_time.isoformat() if demand.start_time else None,
        "complete_time": demand.complete_time.isoformat() if demand.complete_time else None,
        "cancel_time": demand.cancel_time.isoformat() if demand.cancel_time else None,
        "cancel_reason": demand.cancel_reason,
        "payment_amount": float(demand.payment_amount) if demand.payment_amount else None,
        "payment_status": payment_status,
        "payment_status_desc": _payment_status_desc(payment_status),
        "payment_time": demand.payment_time.isoformat() if demand.payment_time else None,
        "payment_method": demand.payment_method,
        "create_time": demand.create_time.isoformat() if demand.create_time else None,
        "update_time": demand.update_time.isoformat() if demand.update_time else None,
    }


def _payment_status_desc(ps: Optional[int]) -> str:
    if ps is None or ps == 0:
        return "未支付"
    if ps == 1:
        return "已支付"
    if ps == 2:
        return "支付失败"
    return "未知状态"


# ---------------------------------------------------------------------------
# Common paginated queries
# ---------------------------------------------------------------------------

async def _get_farmer_demands(
    db: AsyncSession,
    farmer_id: int,
    page_num: int,
    page_size: int,
    status_int: Optional[int],
    order_type: Optional[int],
):
    """Paginated farmer demand list, optionally filtered by *order_type*."""
    stmt = select(OrderDemand).where(OrderDemand.farmer_id == farmer_id)

    if status_int is not None:
        stmt = stmt.where(OrderDemand.status == status_int)
    if order_type is not None:
        stmt = stmt.where(OrderDemand.order_type == order_type)

    count_result = await db.execute(select(func.count()).select_from(stmt.subquery()))
    total = count_result.scalar() or 0

    stmt = stmt.order_by(OrderDemand.create_time.desc())
    stmt = stmt.offset((page_num - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    demands = result.scalars().all()

    vos = [await _demand_to_vo(d, db) for d in demands]
    return _paginate(page_num, page_size, total, vos)


async def _get_flyer_demands_by_type(
    db: AsyncSession,
    page_num: int,
    page_size: int,
    location: Optional[str],
    status_str: Optional[str],
    order_type: int,
):
    """Paginated demand list for flyers, filtered by *order_type*."""
    if await _is_flyer_order_banned(db):
        return _paginate(page_num, page_size, 0, [])

    status_int = _parse_status(status_str)

    if status_int is None:
        stmt = select(OrderDemand).where(OrderDemand.status == STATUS_PENDING)
    else:
        stmt = select(OrderDemand).where(OrderDemand.status == status_int)

    stmt = stmt.where(OrderDemand.order_type == order_type)

    if location and location.strip():
        stmt = stmt.where(OrderDemand.land_location.like(f"%{location.strip()}%"))

    count_result = await db.execute(select(func.count()).select_from(stmt.subquery()))
    total = count_result.scalar() or 0

    stmt = stmt.order_by(OrderDemand.create_time.desc())
    stmt = stmt.offset((page_num - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    demands = result.scalars().all()

    vos = []
    for d in demands:
        vo = await _demand_to_vo(d, db)
        vo["farmer_id"] = None          # anonymize
        vos.append(vo)

    return _paginate(page_num, page_size, total, vos)


def _paginate(page_num: int, page_size: int, total: int, records: list) -> dict:
    """Build the paginated wrapper matching the Java ``Page<DemandVO>`` format."""
    pages = (total + page_size - 1) // page_size if page_size > 0 else 0
    return ok({
        "total": total,
        "pages": pages,
        "current": page_num,
        "size": page_size,
        "records": records,
    })
