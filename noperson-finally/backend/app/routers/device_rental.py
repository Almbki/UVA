"""Device rental router — mirrors the Java DeviceRentalController."""

import logging
from typing import Optional, List

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.models import DeviceRental, DroneDevice
from app.utils.response import ok, error

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/rental", tags=["设备租借"])


# ---------------------------------------------------------------------------
# GET /rental/my-history — owner's rental history
# ---------------------------------------------------------------------------
@router.get("/my-history")
async def get_my_rental_history(
    limit: int = Query(10, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取当前用户的租借历史记录"""
    user_id = int(current_user.get("sub", 0))

    result = await db.execute(
        select(DeviceRental)
        .where(DeviceRental.owner_id == user_id)
        .order_by(DeviceRental.create_time.desc())
        .limit(limit)
    )
    rentals = result.scalars().all()

    return ok([{
        "rental_id": r.rental_id,
        "device_id": r.device_id,
        "owner_id": r.owner_id,
        "flyer_id": r.flyer_id,
        "rental_start_time": r.rental_start_time.isoformat() if r.rental_start_time else None,
        "rental_end_time": r.rental_end_time.isoformat() if r.rental_end_time else None,
        "rental_status": r.rental_status,
        "rental_amount": float(r.rental_amount) if r.rental_amount else None,
        "payment_status": r.payment_status,
        "payment_time": r.payment_time.isoformat() if r.payment_time else None,
        "remark": r.remark,
        "create_time": r.create_time.isoformat() if r.create_time else None,
        "update_time": r.update_time.isoformat() if r.update_time else None,
    } for r in rentals])


# ---------------------------------------------------------------------------
# GET /rental/device-history/{deviceId} — device rental history
# ---------------------------------------------------------------------------
@router.get("/device-history/{deviceId}")
async def get_device_rental_history(
    deviceId: int = Path(..., description="设备ID"),
    limit: int = Query(10, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取设备的租借历史记录"""
    result = await db.execute(
        select(DeviceRental)
        .where(DeviceRental.device_id == deviceId)
        .order_by(DeviceRental.create_time.desc())
        .limit(limit)
    )
    rentals = result.scalars().all()

    return ok([{
        "rental_id": r.rental_id,
        "device_id": r.device_id,
        "owner_id": r.owner_id,
        "flyer_id": r.flyer_id,
        "rental_start_time": r.rental_start_time.isoformat() if r.rental_start_time else None,
        "rental_end_time": r.rental_end_time.isoformat() if r.rental_end_time else None,
        "rental_status": r.rental_status,
        "rental_amount": float(r.rental_amount) if r.rental_amount else None,
        "payment_status": r.payment_status,
        "payment_time": r.payment_time.isoformat() if r.payment_time else None,
        "remark": r.remark,
        "create_time": r.create_time.isoformat() if r.create_time else None,
        "update_time": r.update_time.isoformat() if r.update_time else None,
    } for r in rentals])


# ---------------------------------------------------------------------------
# GET /rental/current/{deviceId} — current rental for device
# ---------------------------------------------------------------------------
@router.get("/current/{deviceId}")
async def get_current_rental(
    deviceId: int = Path(..., description="设备ID"),
    db: AsyncSession = Depends(get_db),
):
    """获取设备当前的租借状态"""
    result = await db.execute(
        select(DeviceRental)
        .where(
            DeviceRental.device_id == deviceId,
            DeviceRental.rental_status == 1,  # Active rental
        )
        .order_by(DeviceRental.create_time.desc())
        .limit(1)
    )
    rental = result.scalar_one_or_none()
    if rental is None:
        return ok(None)

    return ok({
        "rental_id": rental.rental_id,
        "device_id": rental.device_id,
        "owner_id": rental.owner_id,
        "flyer_id": rental.flyer_id,
        "rental_start_time": rental.rental_start_time.isoformat() if rental.rental_start_time else None,
        "rental_end_time": rental.rental_end_time.isoformat() if rental.rental_end_time else None,
        "rental_status": rental.rental_status,
        "rental_amount": float(rental.rental_amount) if rental.rental_amount else None,
        "payment_status": rental.payment_status,
        "payment_time": rental.payment_time.isoformat() if rental.payment_time else None,
        "remark": rental.remark,
        "create_time": rental.create_time.isoformat() if rental.create_time else None,
        "update_time": rental.update_time.isoformat() if rental.update_time else None,
    })


# ---------------------------------------------------------------------------
# GET /rental/active — flyer's active rentals (with device info)
# ---------------------------------------------------------------------------
@router.get("/active")
async def get_active_rentals(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """查询飞手的活跃租借记录"""
    flyer_id = int(current_user.get("sub", 0))

    # Get active rentals for this flyer
    result = await db.execute(
        select(DeviceRental)
        .where(
            DeviceRental.flyer_id == flyer_id,
            DeviceRental.rental_status == 1,  # Active
        )
        .order_by(DeviceRental.create_time.desc())
    )
    rentals = result.scalars().all()

    # Enrich with device info
    enriched = []
    for rental in rentals:
        item = {
            "rental_id": rental.rental_id,
            "device_id": rental.device_id,
            "owner_id": rental.owner_id,
            "flyer_id": rental.flyer_id,
            "rental_start_time": rental.rental_start_time.isoformat() if rental.rental_start_time else None,
            "rental_end_time": rental.rental_end_time.isoformat() if rental.rental_end_time else None,
            "rental_status": rental.rental_status,
            "rental_amount": float(rental.rental_amount) if rental.rental_amount else None,
            "payment_status": rental.payment_status,
            "payment_time": rental.payment_time.isoformat() if rental.payment_time else None,
            "remark": rental.remark,
            "create_time": rental.create_time.isoformat() if rental.create_time else None,
            "update_time": rental.update_time.isoformat() if rental.update_time else None,
        }

        # Fetch device info
        device_result = await db.execute(
            select(DroneDevice).where(DroneDevice.device_id == rental.device_id)
        )
        device = device_result.scalar_one_or_none()
        if device:
            item["device_name"] = device.device_name
            item["model"] = device.model
            item["device_type"] = device.device_type
            item["picture"] = device.picture
        else:
            item["device_name"] = "未知设备"
            item["model"] = "未知型号"
            item["device_type"] = "未知类型"
            item["picture"] = ""

        enriched.append(item)

    return ok(enriched)


# ---------------------------------------------------------------------------
# GET /rental/dynamics — device activity dynamics (paginated)
# ---------------------------------------------------------------------------
@router.get("/dynamics")
async def get_device_dynamics(
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """获取设备动态记录（分页查询所有租赁记录）"""
    # Count total
    count_result = await db.execute(select(func.count()).select_from(DeviceRental))
    total = count_result.scalar() or 0

    # Fetch page
    result = await db.execute(
        select(DeviceRental)
        .order_by(DeviceRental.create_time.desc())
        .offset((page_num - 1) * page_size)
        .limit(page_size)
    )
    rentals = result.scalars().all()

    return ok({
        "total": total,
        "pages": (total + page_size - 1) // page_size,
        "current": page_num,
        "size": page_size,
        "records": [{
            "rental_id": r.rental_id,
            "device_id": r.device_id,
            "owner_id": r.owner_id,
            "flyer_id": r.flyer_id,
            "rental_start_time": r.rental_start_time.isoformat() if r.rental_start_time else None,
            "rental_end_time": r.rental_end_time.isoformat() if r.rental_end_time else None,
            "rental_status": r.rental_status,
            "rental_amount": float(r.rental_amount) if r.rental_amount else None,
            "payment_status": r.payment_status,
            "payment_time": r.payment_time.isoformat() if r.payment_time else None,
            "remark": r.remark,
            "create_time": r.create_time.isoformat() if r.create_time else None,
            "update_time": r.update_time.isoformat() if r.update_time else None,
        } for r in rentals],
    })
