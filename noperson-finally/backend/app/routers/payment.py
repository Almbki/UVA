"""支付控制器 — 订单支付、支付状态查询."""

import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.database import get_db
from app.models.models import PaymentRecord, PaymentOrder, OrderDemand
from app.schemas.schemas import PaymentDTO
from app.utils.response import ok, error
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/payment", tags=["支付"])


# ------------------------------------------------------------------
# 为需求支付
# ------------------------------------------------------------------
@router.post("/demand/{demandId}")
async def pay_for_demand(
    demandId: int,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """农户为需求订单发起支付."""
    user_id = user.get("sub")

    # 查询需求订单
    result = await db.execute(
        select(OrderDemand).where(OrderDemand.demand_id == demandId)
    )
    demand = result.scalar_one_or_none()
    if demand is None:
        return error("需求订单不存在")

    # 检查是否已支付
    if demand.payment_status == 1:
        return error("该订单已支付")

    # 检查需求状态是否允许支付（status: 0=待接单, 1=已接单, 2=执行中, 3=已完成, 4=已取消）
    if demand.status in (0, 4):
        return error("当前需求状态不允许支付")

    # 检查支付金额
    payment_amount = demand.payment_amount or demand.budget
    if not payment_amount or payment_amount <= 0:
        return error("支付金额无效")

    # 检查是否已存在待支付记录
    existing_result = await db.execute(
        select(PaymentRecord).where(
            PaymentRecord.order_type == "demand",
            PaymentRecord.order_id == demandId,
            PaymentRecord.status == 0,  # 待支付
        )
    )
    existing = existing_result.scalar_one_or_none()
    if existing is not None:
        return ok(data={
            "payment_id": existing.payment_id,
            "trade_no": existing.trade_no,
            "amount": existing.amount,
            "status": "pending",
        }, message="已有待支付单，无需重复创建")

    # 生成交易号
    trade_no = f"PAY{uuid.uuid4().hex[:16].upper()}"

    # 创建支付记录
    now = datetime.utcnow()
    payment_record = PaymentRecord(
        trade_no=trade_no,
        order_type="demand",
        order_id=demandId,
        payer_id=user_id,
        amount=payment_amount,
        status=0,  # 待支付
        create_time=now,
    )
    db.add(payment_record)
    await db.flush()

    # 更新需求的支付字段
    await db.execute(
        update(OrderDemand)
        .where(OrderDemand.demand_id == demandId)
        .values(
            payment_record_id=payment_record.payment_id,
            payment_method=None,
            update_time=now,
        )
    )

    return ok(data={
        "payment_id": payment_record.payment_id,
        "trade_no": trade_no,
        "amount": payment_amount,
        "status": "pending",
    }, message="支付单创建成功")


# ------------------------------------------------------------------
# 创建支付单
# ------------------------------------------------------------------
@router.post("/create")
async def create_payment(
    dto: PaymentDTO,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """通用创建支付订单."""
    user_id = user.get("sub")

    # 参数校验
    if dto.amount is None or dto.amount <= 0:
        return error("支付金额必须大于0")

    # 验证关联订单存在
    if dto.order_type == "demand":
        result = await db.execute(
            select(OrderDemand).where(OrderDemand.demand_id == dto.order_id)
        )
        demand = result.scalar_one_or_none()
        if demand is None:
            return error("关联需求订单不存在")

    # 生成交易号
    trade_no = f"PAY{uuid.uuid4().hex[:16].upper()}"
    now = datetime.utcnow()

    payment_order = PaymentOrder(
        order_id=str(dto.order_id),
        order_type=str(dto.order_type),
        user_id=user_id,
        amount=dto.amount,
        payment_method=dto.payment_method,
        out_trade_no=trade_no,
        status="WAITING",
        create_time=now,
    )
    db.add(payment_order)
    await db.flush()

    # 同时写入 payment_log
    from app.models.models import PaymentLog
    payment_log = PaymentLog(
        user_id=user_id,
        order_id=str(dto.order_id),
        order_type=str(dto.order_type),
        amount=dto.amount,
        status="WAITING",
        payment_method=dto.payment_method,
        create_time=now,
        remark="支付单创建",
    )
    db.add(payment_log)

    return ok(data={
        "order_id": payment_order.id,
        "trade_no": trade_no,
        "amount": str(dto.amount),
        "payment_method": dto.payment_method,
        "status": "WAITING",
    }, message="支付单创建成功")


# ------------------------------------------------------------------
# 查询支付状态
# ------------------------------------------------------------------
@router.get("/status")
async def query_payment_status(
    orderType: str = Query(..., description="订单类型"),
    orderId: int = Query(..., description="订单ID"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """查询指定订单的支付状态."""
    # 先查 payment_record 表
    result = await db.execute(
        select(PaymentRecord).where(
            PaymentRecord.order_type == orderType,
            PaymentRecord.order_id == orderId,
        ).order_by(PaymentRecord.payment_id.desc())
    )
    record = result.scalar_one_or_none()

    if record is not None:
        return ok(data={
            "payment_id": record.payment_id,
            "trade_no": record.trade_no,
            "order_type": record.order_type,
            "order_id": record.order_id,
            "amount": record.amount,
            "status": record.status,
            "payment_method": record.payment_method,
            "pay_time": record.pay_time.isoformat() if record.pay_time else None,
            "create_time": record.create_time.isoformat() if record.create_time else None,
        })

    # fallback 查 payment_order 表
    result2 = await db.execute(
        select(PaymentOrder).where(
            PaymentOrder.order_type == orderType,
            PaymentOrder.order_id == str(orderId),
        ).order_by(PaymentOrder.id.desc())
    )
    order = result2.scalar_one_or_none()
    if order is not None:
        return ok(data={
            "payment_id": order.id,
            "trade_no": order.out_trade_no,
            "order_type": order.order_type,
            "order_id": order.order_id,
            "amount": str(order.amount),
            "status": order.status,
            "payment_method": order.payment_method,
            "pay_time": order.pay_time.isoformat() if order.pay_time else None,
            "create_time": order.create_time.isoformat() if order.create_time else None,
        })

    return error("支付记录不存在")
