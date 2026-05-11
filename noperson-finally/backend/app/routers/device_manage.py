"""Device maintenance router — mirrors the Java DeviceManageController."""

import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.models import DeviceMaintainRecord
from app.utils.response import ok, error

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/device/maintain", tags=["设备维护"])


# ---------------------------------------------------------------------------
# POST /device/maintain/audit/{recordId} — audit maintenance record
# ---------------------------------------------------------------------------
@router.post("/audit/{recordId}")
async def audit_maintenance_record(
    recordId: int = Path(..., description="维护记录ID"),
    status: int = Query(..., description="审核状态：1-通过 2-拒绝"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """审核维护记录（管理员操作）"""
    admin_id = int(current_user.get("sub", 0))

    result = await db.execute(
        select(DeviceMaintainRecord).where(
            DeviceMaintainRecord.record_id == recordId,
        )
    )
    record = result.scalar_one_or_none()
    if record is None:
        return error("维护记录不存在")

    if status not in (1, 2):
        return error("无效的审核状态")

    record.status = status
    record.update_time = datetime.now()

    # TODO: If approved, possibly update device status back to normal

    logger.info("维护记录审核完成: recordId=%s, status=%s, adminId=%s", recordId, status, admin_id)
    return ok("审核成功")


# ---------------------------------------------------------------------------
# GET /device/maintain/list/{deviceId} — list maintenance records for device
# ---------------------------------------------------------------------------
@router.get("/list/{deviceId}")
async def list_maintenance_records(
    deviceId: int = Path(..., description="设备ID"),
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """查询设备维护记录"""
    # Count total
    count_result = await db.execute(
        select(func.count()).where(DeviceMaintainRecord.device_id == deviceId)
    )
    total = count_result.scalar() or 0

    # Fetch page
    result = await db.execute(
        select(DeviceMaintainRecord)
        .where(DeviceMaintainRecord.device_id == deviceId)
        .order_by(DeviceMaintainRecord.create_time.desc())
        .offset((page_num - 1) * page_size)
        .limit(page_size)
    )
    records = result.scalars().all()

    return ok({
        "total": total,
        "pages": (total + page_size - 1) // page_size,
        "current": page_num,
        "size": page_size,
        "records": [{
            "record_id": r.record_id,
            "device_id": r.device_id,
            "operator_id": r.operator_id,
            "maintain_type": r.maintain_type,
            "fault_description": r.fault_description,
            "maintain_content": r.maintain_content,
            "cost": r.cost,
            "replace_parts": r.replace_parts,
            "maintain_time": r.maintain_time.isoformat() if r.maintain_time else None,
            "status": r.status,
            "create_time": r.create_time.isoformat() if r.create_time else None,
        } for r in records],
    })


# ---------------------------------------------------------------------------
# GET /device/maintain/last/{deviceId} — get last maintenance record
# ---------------------------------------------------------------------------
@router.get("/last/{deviceId}")
async def get_last_maintenance(
    deviceId: int = Path(..., description="设备ID"),
    db: AsyncSession = Depends(get_db),
):
    """查询设备最近维护记录"""
    result = await db.execute(
        select(DeviceMaintainRecord)
        .where(DeviceMaintainRecord.device_id == deviceId)
        .order_by(DeviceMaintainRecord.create_time.desc())
        .limit(1)
    )
    record = result.scalar_one_or_none()
    if record is None:
        return ok(None)

    return ok({
        "record_id": record.record_id,
        "device_id": record.device_id,
        "operator_id": record.operator_id,
        "maintain_type": record.maintain_type,
        "fault_description": record.fault_description,
        "maintain_content": record.maintain_content,
        "cost": record.cost,
        "replace_parts": record.replace_parts,
        "maintain_time": record.maintain_time.isoformat() if record.maintain_time else None,
        "status": record.status,
        "create_time": record.create_time.isoformat() if record.create_time else None,
    })


# ---------------------------------------------------------------------------
# GET /device/maintain/check/{deviceId} — check if device needs maintenance
# ---------------------------------------------------------------------------
@router.get("/check/{deviceId}")
async def check_need_maintenance(
    deviceId: int = Path(..., description="设备ID"),
    db: AsyncSession = Depends(get_db),
):
    """检查设备是否需要维护"""
    # TODO: Implement maintenance-needed logic (e.g., days since last maintenance > threshold)
    # For now, check if there are any pending maintenance records
    result = await db.execute(
        select(func.count()).where(
            DeviceMaintainRecord.device_id == deviceId,
            DeviceMaintainRecord.status == 0,  # Pending/unfinished maintenance
        )
    )
    pending_count = result.scalar() or 0

    # Also check last maintenance time
    last_result = await db.execute(
        select(DeviceMaintainRecord)
        .where(DeviceMaintainRecord.device_id == deviceId)
        .order_by(DeviceMaintainRecord.create_time.desc())
        .limit(1)
    )
    last_record = last_result.scalar_one_or_none()

    needs_maintenance = pending_count > 0
    if last_record and last_record.maintain_time:
        days_since = (datetime.now() - last_record.maintain_time).days
        # TODO: Make threshold configurable via SystemConfig
        if days_since > 90:
            needs_maintenance = True

    return ok(needs_maintenance)
