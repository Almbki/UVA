"""Device activity router — mirrors the Java DeviceActivityController."""

import logging
from typing import Optional, List

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user, get_current_user_optional
from app.models.models import DeviceActivity, DroneDevice, DeviceRental
from app.utils.response import ok, error

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/device-activities", tags=["设备动态"])


# ---------------------------------------------------------------------------
# GET /device-activities/recent — recent device activities
# ---------------------------------------------------------------------------
@router.get("/recent")
async def get_recent_activities(
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None),
    activity_types: Optional[str] = Query(None, description="逗号分隔的活动类型ID列表"),
    db: AsyncSession = Depends(get_db),
):
    """获取最近设备动态"""
    stmt = select(DeviceActivity)

    if device_id is not None:
        stmt = stmt.where(DeviceActivity.device_id == device_id)

    if activity_types:
        type_list = [int(t.strip()) for t in activity_types.split(",") if t.strip().isdigit()]
        if type_list:
            stmt = stmt.where(DeviceActivity.activity_type.in_(type_list))

    # Count total
    count_result = await db.execute(select(func.count()).select_from(stmt.subquery()))
    total = count_result.scalar() or 0

    # Fetch page
    stmt = stmt.order_by(DeviceActivity.create_time.desc())
    stmt = stmt.offset((page_num - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    activities = result.scalars().all()

    return ok({
        "total": total,
        "pages": (total + page_size - 1) // page_size,
        "current": page_num,
        "size": page_size,
        "records": [{
            "activity_id": a.activity_id,
            "device_id": a.device_id,
            "activity_type": a.activity_type,
            "activity_desc": a.activity_desc,
            "operator_id": a.operator_id,
            "operator_name": a.operator_name,
            "before_status": a.before_status,
            "after_status": a.after_status,
            "create_time": a.create_time.isoformat() if a.create_time else None,
        } for a in activities],
    })


# ---------------------------------------------------------------------------
# GET /device-activities/device/{deviceId} — activities for specific device
# ---------------------------------------------------------------------------
@router.get("/device/{deviceId}")
async def get_device_activities(
    deviceId: int = Path(..., description="设备ID"),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """获取指定设备的最近动态"""
    result = await db.execute(
        select(DeviceActivity)
        .where(DeviceActivity.device_id == deviceId)
        .order_by(DeviceActivity.create_time.desc())
        .limit(limit)
    )
    activities = result.scalars().all()

    return ok([{
        "activity_id": a.activity_id,
        "device_id": a.device_id,
        "activity_type": a.activity_type,
        "activity_desc": a.activity_desc,
        "operator_id": a.operator_id,
        "operator_name": a.operator_name,
        "before_status": a.before_status,
        "after_status": a.after_status,
        "create_time": a.create_time.isoformat() if a.create_time else None,
    } for a in activities])


# ---------------------------------------------------------------------------
# GET /device-activities/my-related — activities related to current user
# ---------------------------------------------------------------------------
@router.get("/my-related")
async def get_my_related_activities(
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取当前用户相关设备的动态"""
    user_id = int(current_user.get("sub", 0))

    # Find devices owned or rented by this user
    device_ids = set()

    # Devices owned by user
    owner_result = await db.execute(
        select(DroneDevice.device_id).where(
            DroneDevice.owner_id == user_id,
            DroneDevice.is_deleted == 0,
        )
    )
    for row in owner_result:
        device_ids.add(row[0])

    # Devices rented by user (flyer)
    flyer_result = await db.execute(
        select(DroneDevice.device_id).where(
            DroneDevice.flyer_id == user_id,
            DroneDevice.is_deleted == 0,
        )
    )
    for row in flyer_result:
        device_ids.add(row[0])

    if not device_ids:
        return ok([])

    # Fetch activities for these devices
    result = await db.execute(
        select(DeviceActivity)
        .where(DeviceActivity.device_id.in_(device_ids))
        .order_by(DeviceActivity.create_time.desc())
        .limit(limit)
    )
    activities = result.scalars().all()

    return ok([{
        "activity_id": a.activity_id,
        "device_id": a.device_id,
        "activity_type": a.activity_type,
        "activity_desc": a.activity_desc,
        "operator_id": a.operator_id,
        "operator_name": a.operator_name,
        "before_status": a.before_status,
        "after_status": a.after_status,
        "create_time": a.create_time.isoformat() if a.create_time else None,
    } for a in activities])
