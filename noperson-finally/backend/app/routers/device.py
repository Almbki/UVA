"""Device management router — mirrors the Java DeviceServiceImpl + DeviceController.

Implements all 12 business logic endpoints from the Java service layer.
"""

import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query, Path, Body
from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.models import DroneDevice, DeviceRental, UserOwner, SysUser
from app.utils.response import ok, error

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/device", tags=["设备"])


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _device_to_dict(d: DroneDevice) -> dict:
    """Serialize a DroneDevice to a flat dict for API responses."""
    return {
        "device_id": d.device_id,
        "owner_id": d.owner_id,
        "flyer_id": d.flyer_id,
        "model": d.model,
        "device_name": d.device_name,
        "serial_number": d.device_no,
        "device_type": d.brand,
        "status": d.status,
        "max_load": float(d.max_load) if d.max_load is not None else None,
        "endurance": d.endurance,
        "manufacturer": d.manufacturer,
        "picture": d.picture,
        "rental_status": d.rental_status,
    }


def _device_detail_dict(d: DroneDevice) -> dict:
    """Serialize a DroneDevice into the detail view structure."""
    status_desc_map = {0: "停用", 1: "正常", 2: "维修中", 3: "已报废"}
    return {
        "device_id": d.device_id,
        "owner_id": d.owner_id,
        "flyer_id": d.flyer_id,
        "model": d.model,
        "device_name": d.device_name,
        "serial_number": d.device_no,
        "device_type": d.brand,
        "status": d.status,
        "status_desc": status_desc_map.get(d.status, "未知"),
        "max_load": float(d.max_load) if d.max_load is not None else None,
        "endurance": d.endurance,
        "manufacturer": d.manufacturer,
        "picture": d.picture,
        "rental_status": d.rental_status if d.rental_status is not None else 0,
        "purchase_time": d.purchase_time.strftime("%Y-%m-%d %H:%M:%S") if d.purchase_time else None,
        "last_maintain_time": d.last_maintain_time.strftime("%Y-%m-%d %H:%M:%S") if d.last_maintain_time else None,
        "insurance_expire_time": d.insurance_expire_time.isoformat() if d.insurance_expire_time else None,
        "create_time": d.create_time.strftime("%Y-%m-%d %H:%M:%S") if d.create_time else None,
        "update_time": d.update_time.strftime("%Y-%m-%d %H:%M:%S") if d.update_time else None,
    }


# ---------------------------------------------------------------------------
# 1. GET /device/available — list available devices (rental_status=0, status=1, is_deleted=0)
# ---------------------------------------------------------------------------
@router.get("/available")
async def get_available_devices(
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取可用设备列表（未被租借且状态正常的设备），分页"""
    # Base conditions: status=NORMAL(1), not deleted, flyer_id is null, rental_status=0
    base = (
        select(DroneDevice)
        .where(
            DroneDevice.status == 1,
            DroneDevice.is_deleted == 0,
            DroneDevice.flyer_id.is_(None),
            DroneDevice.rental_status == 0,
        )
        .order_by(DroneDevice.last_maintain_time.asc().nullslast())
    )

    # Count
    count_stmt = select(func.count()).select_from(base.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar() or 0

    # Paginate
    stmt = base.offset((page_num - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    devices = result.scalars().all()

    return ok({
        "total": total,
        "pages": (total + page_size - 1) // page_size,
        "current": page_num,
        "size": page_size,
        "records": [_device_to_dict(d) for d in devices],
    })


# ---------------------------------------------------------------------------
# 2. GET /device/check-available/{deviceId} — check if device can be rented
# ---------------------------------------------------------------------------
@router.get("/check-available/{deviceId}")
async def check_device_available(
    deviceId: int = Path(..., description="设备ID"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """检查设备是否可租借：status=1, is_deleted=0, flyer_id IS NULL, rental_status=0"""
    result = await db.execute(
        select(DroneDevice).where(DroneDevice.device_id == deviceId)
    )
    device = result.scalar_one_or_none()
    if device is None:
        return ok(False)

    available = (
        device.status == 1
        and device.is_deleted == 0
        and device.flyer_id is None
        and device.rental_status == 0
    )
    return ok(available)


# ---------------------------------------------------------------------------
# 3. POST /device/rent/{deviceId} — rent a device
# ---------------------------------------------------------------------------
@router.post("/rent/{deviceId}")
async def rent_device(
    deviceId: int = Path(..., description="设备ID"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """租借设备：验证可用 → 更新设备(乐观锁) → 创建租借记录"""
    flyer_id = int(current_user.get("sub", 0))
    now = datetime.now()

    # 1. 查询设备
    result = await db.execute(
        select(DroneDevice).where(DroneDevice.device_id == deviceId)
    )
    device = result.scalar_one_or_none()
    if device is None:
        return error("设备不存在")

    # 2. 全面检查可用性 (matches Java rentDevice checks)
    if device.status != 1:
        return error("设备状态不是正常状态")
    if device.is_deleted != 0:
        return error("设备已删除")
    if device.flyer_id is not None:
        return error("设备已被其他飞手租借")
    if device.rental_status != 0:
        return error("设备不可租借")

    # 3. 乐观锁更新设备：确保更新期间设备未被他人修改
    update_result = await db.execute(
        update(DroneDevice)
        .where(
            DroneDevice.device_id == deviceId,
            DroneDevice.rental_status == 0,
            DroneDevice.flyer_id.is_(None),
            DroneDevice.is_deleted == 0,
        )
        .values(
            flyer_id=flyer_id,
            rental_status=1,
            update_time=now,
        )
    )
    if update_result.rowcount == 0:
        await db.rollback()
        return error("设备租借失败，可能被其他飞手抢先租借")

    # 4. 创建租借记录
    rental = DeviceRental(
        device_id=deviceId,
        owner_id=device.owner_id,
        flyer_id=flyer_id,
        rental_start_time=now,
        rental_status=1,          # 1=租借中
        rental_amount=0,          # 默认费用，后续可由订单结算
        payment_status=0,         # 0=未支付
        create_time=now,
    )
    db.add(rental)
    await db.flush()

    logger.info("设备租借成功: deviceId=%s, flyerId=%s, rentalId=%s", deviceId, flyer_id, rental.rental_id)
    return ok("设备租借成功")


# ---------------------------------------------------------------------------
# 4. POST /device/cancel-rental/{deviceId} — cancel rental
# ---------------------------------------------------------------------------
@router.post("/cancel-rental/{deviceId}")
async def cancel_rental(
    deviceId: int = Path(..., description="设备ID"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """取消租借：更新租借记录status=3，重置设备rental_status=0，清除flyer_id"""
    flyer_id = int(current_user.get("sub", 0))
    now = datetime.now()

    # 1. 查询设备
    result = await db.execute(
        select(DroneDevice).where(DroneDevice.device_id == deviceId)
    )
    device = result.scalar_one_or_none()
    if device is None:
        return error("设备不存在")

    # 2. 检查设备是否属于当前飞手且处于租借状态
    if device.flyer_id is None or device.flyer_id != flyer_id:
        return error("设备不属于当前飞手或未处于租借状态")
    if device.status != 1:
        return error("设备状态异常")

    # 3. 查询最新的租借记录 (matches Java: ORDER BY rental_start_time DESC LIMIT 1)
    rental_result = await db.execute(
        select(DeviceRental)
        .where(
            DeviceRental.device_id == deviceId,
            DeviceRental.flyer_id == flyer_id,
            DeviceRental.rental_status == 1,
        )
        .order_by(DeviceRental.rental_start_time.desc())
        .limit(1)
    )
    active_rental = rental_result.scalar_one_or_none()

    if active_rental is not None:
        # 4a. 更新租借记录 status=3 (已取消)
        await db.execute(
            update(DeviceRental)
            .where(DeviceRental.rental_id == active_rental.rental_id)
            .values(
                rental_status=3,
                rental_end_time=now,
                update_time=now,
            )
        )

    # 4b. 更新设备：解除绑定（使用原flyerId做乐观锁）
    update_result = await db.execute(
        update(DroneDevice)
        .where(
            DroneDevice.device_id == deviceId,
            DroneDevice.flyer_id == flyer_id,
            DroneDevice.is_deleted == 0,
        )
        .values(
            flyer_id=None,
            rental_status=0,
            update_time=now,
        )
    )
    if update_result.rowcount == 0:
        await db.rollback()
        return error("设备状态更新失败，可能被其他事务修改")

    logger.info("设备取消租借成功: deviceId=%s, flyerId=%s", deviceId, flyer_id)
    return ok("设备取消租借成功")


# ---------------------------------------------------------------------------
# 5. POST /device/return/{deviceId} — return rented device
# ---------------------------------------------------------------------------
@router.post("/return/{deviceId}")
async def return_device(
    deviceId: int = Path(..., description="设备ID"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """归还设备：更新租借记录status=2，重置设备rental_status=0，清除flyer_id"""
    flyer_id = int(current_user.get("sub", 0))
    now = datetime.now()

    # 1. 查询设备
    result = await db.execute(
        select(DroneDevice).where(DroneDevice.device_id == deviceId)
    )
    device = result.scalar_one_or_none()
    if device is None:
        return error("设备不存在")

    # 2. 检查设备是否属于当前飞手且处于租借状态
    if device.flyer_id is None or device.flyer_id != flyer_id:
        return error("设备不属于当前飞手或未处于租借状态")
    if device.status != 1:
        return error("设备状态异常")

    # 3. 查询最新的租借记录
    rental_result = await db.execute(
        select(DeviceRental)
        .where(
            DeviceRental.device_id == deviceId,
            DeviceRental.flyer_id == flyer_id,
            DeviceRental.rental_status == 1,
        )
        .order_by(DeviceRental.rental_start_time.desc())
        .limit(1)
    )
    active_rental = rental_result.scalar_one_or_none()

    if active_rental is not None:
        # 4a. 更新租借记录 status=2 (已归还)
        await db.execute(
            update(DeviceRental)
            .where(DeviceRental.rental_id == active_rental.rental_id)
            .values(
                rental_status=2,
                rental_end_time=now,
                update_time=now,
            )
        )

    # 4b. 更新设备：解除绑定（使用原flyerId做乐观锁）
    update_result = await db.execute(
        update(DroneDevice)
        .where(
            DroneDevice.device_id == deviceId,
            DroneDevice.flyer_id == flyer_id,
            DroneDevice.is_deleted == 0,
        )
        .values(
            flyer_id=None,
            rental_status=0,
            update_time=now,
        )
    )
    if update_result.rowcount == 0:
        await db.rollback()
        return error("设备状态更新失败，可能被其他事务修改")

    logger.info("设备归还成功: deviceId=%s, flyerId=%s", deviceId, flyer_id)
    return ok("设备归还成功")


# ---------------------------------------------------------------------------
# 6. GET /device/detail/{deviceId} — get device detail with owner info
# ---------------------------------------------------------------------------
@router.get("/detail/{deviceId}")
async def get_device_detail(
    deviceId: int = Path(..., description="设备ID"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取设备详情（包含机主信息）"""
    # 1. 查询设备基本信息
    result = await db.execute(
        select(DroneDevice).where(
            DroneDevice.device_id == deviceId,
            DroneDevice.is_deleted == 0,
        )
    )
    device = result.scalar_one_or_none()
    if device is None:
        return error("设备不存在")

    device_info = _device_detail_dict(device)

    # 2. 查询机主信息 (matches Java: UserOwner + SysUser)
    owner_info = {}
    if device.owner_id is not None:
        # 从 user_owner 表获取机主姓名
        owner_result = await db.execute(
            select(UserOwner).where(
                UserOwner.user_id == device.owner_id,
                UserOwner.is_deleted == 0,
            )
        )
        user_owner = owner_result.scalar_one_or_none()

        if user_owner is not None:
            owner_info["real_name"] = user_owner.real_name

        # 从 sys_user 表获取机主电话
        user_result = await db.execute(
            select(SysUser).where(SysUser.user_id == device.owner_id)
        )
        sys_user = user_result.scalar_one_or_none()
        if sys_user is not None:
            owner_info["phone"] = sys_user.phone

    return ok({
        "device_info": device_info,
        "owner_info": owner_info,
    })


# ---------------------------------------------------------------------------
# 7. GET /device/my-devices — get devices owned by current user
# ---------------------------------------------------------------------------
@router.get("/my-devices")
async def get_my_devices(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取当前用户的设备列表（owner_id 匹配JWT用户）"""
    owner_id = int(current_user.get("sub", 0))

    result = await db.execute(
        select(DroneDevice).where(
            DroneDevice.owner_id == owner_id,
            DroneDevice.is_deleted == 0,
        )
        .order_by(DroneDevice.create_time.desc())
    )
    devices = result.scalars().all()
    return ok([_device_to_dict(d) for d in devices])


# ---------------------------------------------------------------------------
# 8. GET /device/list — paginated device list with optional status filter
# ---------------------------------------------------------------------------
@router.get("/list")
async def get_all_devices(
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status: Optional[int] = Query(None),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取所有设备列表（分页，按创建时间倒序）"""
    owner_id = int(current_user.get("sub", 0))

    # Build base query
    base = select(DroneDevice).where(
        DroneDevice.owner_id == owner_id,
        DroneDevice.is_deleted == 0,
    )

    if status is not None:
        base = base.where(DroneDevice.status == status)

    base = base.order_by(DroneDevice.create_time.desc())

    # Count total
    count_stmt = select(func.count()).select_from(base.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar() or 0

    # Paginate
    stmt = base.offset((page_num - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    devices = result.scalars().all()

    # Build records with owner info (matches Java getAllDevices with DeviceDetailVO + OwnerInfo)
    records = []
    for d in devices:
        device_info = _device_detail_dict(d)

        # 查询机主信息
        owner_info = {}
        if d.owner_id is not None:
            owner_result = await db.execute(
                select(UserOwner).where(
                    UserOwner.user_id == d.owner_id,
                    UserOwner.is_deleted == 0,
                )
            )
            user_owner = owner_result.scalar_one_or_none()
            if user_owner is not None:
                owner_info["real_name"] = user_owner.real_name

            user_result = await db.execute(
                select(SysUser).where(SysUser.user_id == d.owner_id)
            )
            sys_user = user_result.scalar_one_or_none()
            if sys_user is not None:
                owner_info["phone"] = sys_user.phone

        records.append({
            "device_info": device_info,
            "owner_info": owner_info,
        })

    return ok({
        "total": total,
        "pages": (total + page_size - 1) // page_size,
        "current": page_num,
        "size": page_size,
        "records": records,
    })


# ---------------------------------------------------------------------------
# 9. POST /device/add — add new device (owner_id from JWT)
# ---------------------------------------------------------------------------
@router.post("/add")
async def add_device(
    device_data: dict = Body(...),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """添加设备"""
    owner_id = int(current_user.get("sub", 0))
    now = datetime.now()

    # Check serial number (device_no) uniqueness
    serial_number = device_data.get("serialNumber") or device_data.get("serial_number")
    if serial_number:
        existing = await db.execute(
            select(DroneDevice).where(
                DroneDevice.device_no == serial_number,
                DroneDevice.is_deleted == 0,
            )
        )
        if existing.scalar_one_or_none() is not None:
            return error("设备序列号已存在")

    # Build device entity (map Java field names to Python model columns)
    device = DroneDevice(
        owner_id=owner_id,
        device_name=device_data.get("deviceName") or device_data.get("device_name"),
        model=device_data.get("deviceModel") or device_data.get("model"),
        device_no=serial_number,
        manufacturer=device_data.get("manufacturer"),
        brand=device_data.get("brand") or device_data.get("device_type"),
        max_load=float(device_data["maxLoad"]) if device_data.get("maxLoad") else (
            float(device_data["max_load"]) if device_data.get("max_load") else None
        ),
        endurance=str(device_data["endurance"]) if device_data.get("endurance") else None,
        picture=device_data.get("picture"),
        status=1,
        rental_status=0,
        is_deleted=0,
        create_time=now,
    )

    # Parse purchase time if provided
    purchase_date = device_data.get("purchaseDate") or device_data.get("purchase_time")
    if purchase_date:
        try:
            purchase_str = str(purchase_date)
            if "T" not in purchase_str and len(purchase_str) == 10:
                purchase_str += "T00:00:00"
            device.purchase_time = datetime.fromisoformat(purchase_str)
        except (ValueError, TypeError):
            pass

    db.add(device)
    await db.flush()

    # Update owner's device count (matches Java logic)
    owner_result = await db.execute(
        select(UserOwner).where(
            UserOwner.user_id == owner_id,
            UserOwner.is_deleted == 0,
        )
    )
    owner = owner_result.scalar_one_or_none()
    if owner:
        owner.device_total = (owner.device_total or 0) + 1
        owner.available_device_count = (owner.available_device_count or 0) + 1
        owner.update_time = now

    logger.info("设备添加成功: ownerId=%s, deviceName=%s, deviceId=%s",
                owner_id, device.device_name, device.device_id)
    return ok("设备添加成功")


# ---------------------------------------------------------------------------
# 10. DELETE /device/delete/{deviceId} — soft delete (is_deleted=1)
# ---------------------------------------------------------------------------
@router.delete("/delete/{deviceId}")
async def delete_device(
    deviceId: int = Path(..., description="设备ID"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """删除设备（软删除），检查所有权和使用状态"""
    owner_id = int(current_user.get("sub", 0))
    now = datetime.now()

    result = await db.execute(
        select(DroneDevice).where(DroneDevice.device_id == deviceId)
    )
    device = result.scalar_one_or_none()
    if device is None:
        return error("设备不存在")

    if device.owner_id != owner_id:
        return error("您没有权限删除此设备")

    # 检查设备是否正在使用中 (matches Java: status != NORMAL || flyerId != null)
    if device.flyer_id is not None:
        return error("设备正在被租借中，无法删除")

    await db.execute(
        update(DroneDevice)
        .where(DroneDevice.device_id == deviceId)
        .values(is_deleted=1, update_time=now)
    )

    logger.info("设备删除成功: deviceId=%s, ownerId=%s", deviceId, owner_id)
    return ok("设备删除成功")


# ---------------------------------------------------------------------------
# 11. GET /device/rental/history — flyer's rental history with device info
# ---------------------------------------------------------------------------
@router.get("/rental/history")
async def get_rental_history(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取飞手租借历史记录（包含设备信息）"""
    flyer_id = int(current_user.get("sub", 0))

    # 查询飞手的所有租借记录，按租借开始时间倒序
    result = await db.execute(
        select(DeviceRental)
        .where(DeviceRental.flyer_id == flyer_id)
        .order_by(DeviceRental.rental_start_time.desc())
    )
    rentals = result.scalars().all()

    # 转换为前端需要的格式（matches Java getFlyerRentalHistory）
    records = []
    for r in rentals:
        record = {
            "rental_id": r.rental_id,
            "device_id": r.device_id,
            "owner_id": r.owner_id,
            "flyer_id": r.flyer_id,
            "rental_start_time": r.rental_start_time.strftime("%Y-%m-%d %H:%M:%S") if r.rental_start_time else None,
            "rental_end_time": r.rental_end_time.strftime("%Y-%m-%d %H:%M:%S") if r.rental_end_time else None,
            "rental_status": r.rental_status,
            "rental_amount": float(r.rental_amount) if r.rental_amount else None,
            "payment_status": r.payment_status,
            "create_time": r.create_time.strftime("%Y-%m-%d %H:%M:%S") if r.create_time else None,
        }

        # 查询设备信息（matches Java: deviceName, deviceType, picture）
        device_result = await db.execute(
            select(DroneDevice).where(DroneDevice.device_id == r.device_id)
        )
        device = device_result.scalar_one_or_none()
        if device is not None:
            record["device_name"] = device.device_name
            record["device_type"] = device.brand
            record["picture"] = device.picture

        records.append(record)

    return ok(records)


# ---------------------------------------------------------------------------
# 12. GET /device/rental/current — flyer's current active rentals
# ---------------------------------------------------------------------------
@router.get("/rental/current")
async def get_current_rentals(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取飞手当前租借的设备（matches Java getDevicesByFlyerId）"""
    flyer_id = int(current_user.get("sub", 0))

    result = await db.execute(
        select(DroneDevice).where(
            DroneDevice.flyer_id == flyer_id,
            DroneDevice.is_deleted == 0,
        )
        .order_by(DroneDevice.create_time.desc())
    )
    devices = result.scalars().all()
    return ok([_device_to_dict(d) for d in devices])
