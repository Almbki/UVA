"""Owner (device owner) controller — qualification management, device stats, common area."""

from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.models import UserOwner, DroneDevice
from app.schemas.schemas import OwnerQualificationDTO, OwnerInfoVO, PageResult
from app.utils.response import ok, error

router = APIRouter(prefix="/owner", tags=["Owner"])


def _get_user_id(current_user: dict) -> int:
    return int(current_user["sub"])


# ------------------------------------------------------------------
# Request DTOs
# ------------------------------------------------------------------
class OwnerQualificationSubmitDTO(BaseModel):
    real_name: Optional[str] = None
    license_type: Optional[str] = None
    license_number: Optional[str] = None
    license_urls: Optional[List[str]] = None
    common_area: Optional[str] = None


class CommonAreaDTO(BaseModel):
    common_area: str


class OwnerDeviceStatVO(BaseModel):
    total_devices: int = 0
    available_devices: int = 0
    rented_devices: int = 0
    maintenance_devices: int = 0


# ------------------------------------------------------------------
# POST /upload-qualification  — owner uploads qualification files
# ------------------------------------------------------------------
@router.post("/upload-qualification")
async def upload_qualification(
    dto: OwnerQualificationDTO,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Upload owner qualification files (business license, etc.)."""
    user_id = _get_user_id(current_user)
    now = datetime.utcnow()

    result = await db.execute(
        select(UserOwner).where(UserOwner.user_id == user_id)
    )
    owner = result.scalar_one_or_none()

    if owner is None:
        owner = UserOwner(
            user_id=user_id,
            real_name=dto.real_name,
            license_type=dto.license_type,
            license_number=dto.license_number,
            license_urls=dto.license_urls,
            audit_status=0,
            create_time=now,
            update_time=now,
        )
        db.add(owner)
    else:
        owner.real_name = dto.real_name
        owner.license_type = dto.license_type
        owner.license_number = dto.license_number
        if dto.license_urls:
            owner.license_urls = dto.license_urls
        owner.audit_status = 0  # re-submit → pending
        owner.update_time = now

    await db.flush()
    return ok(message="Qualification uploaded, pending platform review")


# ------------------------------------------------------------------
# POST /qualification/submit  — submit / update owner qualification data
# ------------------------------------------------------------------
@router.post("/qualification/submit")
async def submit_qualification(
    dto: OwnerQualificationSubmitDTO,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Submit or update owner qualification data (new user or re-submit after rejection)."""
    user_id = _get_user_id(current_user)
    now = datetime.utcnow()

    result = await db.execute(
        select(UserOwner).where(UserOwner.user_id == user_id)
    )
    owner = result.scalar_one_or_none()

    if owner is None:
        owner = UserOwner(
            user_id=user_id,
            real_name=dto.real_name,
            license_type=dto.license_type,
            license_number=dto.license_number,
            license_urls=",".join(dto.license_urls) if dto.license_urls else "",
            common_area=dto.common_area,
            audit_status=0,
            create_time=now,
            update_time=now,
        )
        db.add(owner)
    else:
        if dto.real_name:
            owner.real_name = dto.real_name
        if dto.license_type:
            owner.license_type = dto.license_type
        if dto.license_number:
            owner.license_number = dto.license_number
        if dto.license_urls:
            owner.license_urls = ",".join(dto.license_urls)
        if dto.common_area:
            owner.common_area = dto.common_area
        owner.audit_status = 0  # re-submit → pending
        owner.update_time = now

    await db.flush()
    return ok(message="Qualification submitted, pending review")


# ------------------------------------------------------------------
# GET /detail  — get owner detail (from JWT)
# ------------------------------------------------------------------
@router.get("/detail")
async def get_owner_detail(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get the current logged-in owner's detail info."""
    user_id = _get_user_id(current_user)

    result = await db.execute(
        select(UserOwner).where(UserOwner.user_id == user_id)
    )
    owner = result.scalar_one_or_none()
    if owner is None:
        return error("Owner info does not exist")

    return ok(data=OwnerInfoVO.model_validate(owner).model_dump())


# ------------------------------------------------------------------
# PUT /common-area  — update common area
# ------------------------------------------------------------------
@router.put("/common-area")
async def update_common_area(
    dto: CommonAreaDTO,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update the owner's common working area."""
    user_id = _get_user_id(current_user)

    result = await db.execute(
        select(UserOwner).where(UserOwner.user_id == user_id)
    )
    owner = result.scalar_one_or_none()
    if owner is None:
        return error("Owner info does not exist")

    owner.common_area = dto.common_area
    owner.update_time = datetime.utcnow()

    return ok(message="Common area updated successfully")


# ------------------------------------------------------------------
# GET /device/stat  — device statistics for owner
# ------------------------------------------------------------------
@router.get("/device/stat")
async def get_device_stat(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get device statistics (total, available, rented, maintenance) for the owner."""
    user_id = _get_user_id(current_user)

    # Verify owner record exists
    result = await db.execute(
        select(UserOwner).where(UserOwner.user_id == user_id)
    )
    owner = result.scalar_one_or_none()
    if owner is None:
        return error("Owner info does not exist")

    # Query all devices for this owner
    device_result = await db.execute(
        select(DroneDevice).where(
            DroneDevice.owner_id == user_id,
            DroneDevice.is_deleted == 0,
        )
    )
    devices = device_result.scalars().all()

    total = len(devices)
    available = sum(1 for d in devices if d.status == 1 and d.rental_status == 0)
    rented = sum(1 for d in devices if d.rental_status == 1)
    maintenance = sum(1 for d in devices if d.status == 2)

    stat = OwnerDeviceStatVO(
        total_devices=total,
        available_devices=available,
        rented_devices=rented,
        maintenance_devices=maintenance,
    )

    return ok(data=stat.model_dump())


# ------------------------------------------------------------------
# GET /page  — paginated owner list (admin)
# ------------------------------------------------------------------
@router.get("/page")
async def get_owner_page(
    db: AsyncSession = Depends(get_db),
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    area: Optional[str] = Query(None, description="Area filter"),
    audit_status: Optional[int] = Query(None, description="Audit status"),
):
    """Admin paginated owner list with optional filters."""
    query = select(UserOwner).where(UserOwner.is_deleted == 0)

    if area:
        query = query.where(UserOwner.common_area.contains(area))
    if audit_status is not None:
        query = query.where(UserOwner.audit_status == audit_status)

    # Count
    count_result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = count_result.scalar() or 0

    # Paginate
    query = query.order_by(UserOwner.create_time.desc())
    query = query.offset((page_num - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    owners = result.scalars().all()

    return ok(data=PageResult(
        items=[OwnerInfoVO.model_validate(o).model_dump() for o in owners],
        total=total,
        page_num=page_num,
        page_size=page_size,
    ).model_dump())
