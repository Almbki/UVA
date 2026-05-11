"""Flyer controller — qualification upload, info management, listing queries."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.models import UserFlyer, UserOwner, SysUser
from app.schemas.schemas import (
    FlyerQualificationDTO,
    FlyerUpdateDTO,
    FlyerVO,
    OwnerInfoVO,
    PageResult,
)
from app.utils.response import ok, error

router = APIRouter(prefix="/flyer", tags=["Flyer"])


def _get_user_id(current_user: dict) -> int:
    return int(current_user["sub"])


# ------------------------------------------------------------------
# POST /upload-qualification  — upload flyer qualifications
# ------------------------------------------------------------------
@router.post("/upload-qualification")
async def upload_qualification(
    dto: FlyerQualificationDTO,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Upload flyer qualification files (license and/or insurance)."""
    user_id = _get_user_id(current_user)

    result = await db.execute(
        select(UserFlyer).where(UserFlyer.user_id == user_id)
    )
    flyer = result.scalar_one_or_none()

    now = datetime.utcnow()

    if flyer is None:
        flyer = UserFlyer(
            user_id=user_id,
            license_type=dto.license_type,
            license_no=dto.license_no,
            license_url=dto.license_url,
            insurance_no=dto.insurance_no,
            insurance_url=dto.insurance_url,
            skill_level=dto.skill_level,
            audit_status=0,  # pending review
            create_time=now,
            update_time=now,
        )
        db.add(flyer)
    else:
        flyer.license_type = dto.license_type
        flyer.license_no = dto.license_no
        if dto.license_url:
            flyer.license_url = dto.license_url
        flyer.insurance_no = dto.insurance_no
        if dto.insurance_url:
            flyer.insurance_url = dto.insurance_url
        flyer.skill_level = dto.skill_level
        flyer.audit_status = 0  # re-submit → pending review
        flyer.update_time = now

    await db.flush()
    return ok(message="Qualification uploaded, pending platform review")


# ------------------------------------------------------------------
# PUT /update-info  — update flyer profile fields
# ------------------------------------------------------------------
@router.put("/update-info")
async def update_flyer_info(
    dto: FlyerUpdateDTO,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update flyer personal info (location, price, experience, etc.)."""
    user_id = _get_user_id(current_user)

    result = await db.execute(
        select(UserFlyer).where(UserFlyer.user_id == user_id)
    )
    flyer = result.scalar_one_or_none()
    if flyer is None:
        return error("Flyer info does not exist. Please upload qualifications first.")

    update_data = dto.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if hasattr(flyer, field):
            setattr(flyer, field, value)
    flyer.update_time = datetime.utcnow()

    return ok(message="Flyer info updated successfully")


# ------------------------------------------------------------------
# GET /info  — get own flyer info (from JWT)
# ------------------------------------------------------------------
@router.get("/info")
async def get_own_flyer_info(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get the current logged-in flyer's own profile."""
    user_id = _get_user_id(current_user)

    result = await db.execute(
        select(UserFlyer).where(UserFlyer.user_id == user_id)
    )
    flyer = result.scalar_one_or_none()
    if flyer is None:
        return error("Flyer info does not exist")

    return ok(data=FlyerVO.model_validate(flyer).model_dump())


# ------------------------------------------------------------------
# GET /info/{flyerId}  — get flyer info by user_id
# ------------------------------------------------------------------
@router.get("/info/{flyerId}")
async def get_flyer_info_by_id(
    flyerId: int,
    db: AsyncSession = Depends(get_db),
):
    """Get flyer profile by user_id (e.g. farmer viewing flyer details)."""
    result = await db.execute(
        select(UserFlyer).where(UserFlyer.user_id == flyerId)
    )
    flyer = result.scalar_one_or_none()
    if flyer is None:
        return error("Flyer info not found")

    return ok(data=FlyerVO.model_validate(flyer).model_dump())


# ------------------------------------------------------------------
# GET /page  — paginated flyer list (audit_status=1)
# ------------------------------------------------------------------
@router.get("/page")
async def get_flyer_page(
    db: AsyncSession = Depends(get_db),
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    skill_level: Optional[str] = Query(None, description="Skill level filter"),
    audit_status: Optional[int] = Query(None, description="Audit status: 0-pending, 1-passed, 2-rejected"),
):
    """Paginated flyer list with optional filters. Defaults to audit_status=1."""
    if audit_status is None:
        audit_status = 1  # default: only approved flyers

    query = select(UserFlyer).where(
        UserFlyer.is_deleted == 0,
        UserFlyer.audit_status == audit_status,
    )

    if skill_level:
        query = query.where(UserFlyer.skill_level == skill_level)

    # Count
    count_result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = count_result.scalar() or 0

    # Paginate
    query = query.order_by(UserFlyer.create_time.desc())
    query = query.offset((page_num - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    flyers = result.scalars().all()

    return ok(data=PageResult(
        items=[FlyerVO.model_validate(f).model_dump() for f in flyers],
        total=total,
        page_num=page_num,
        page_size=page_size,
    ).model_dump())


# ------------------------------------------------------------------
# GET /farmer/list  — flyers available for farmers (audit_status=1, is_free=1)
# ------------------------------------------------------------------
@router.get("/farmer/list")
async def get_flyers_for_farmer(
    db: AsyncSession = Depends(get_db),
    page_num: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    skill_level: Optional[str] = Query(None, description="Skill level filter"),
    is_free: Optional[int] = Query(None, description="Free status: 0-busy, 1-free"),
):
    """Farmer query: only approved, available flyers."""
    query = select(UserFlyer).where(
        UserFlyer.is_deleted == 0,
        UserFlyer.audit_status == 1,
    )

    if skill_level:
        query = query.where(UserFlyer.skill_level == skill_level)
    if is_free is not None:
        query = query.where(UserFlyer.is_free == is_free)

    # Count
    count_result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = count_result.scalar() or 0

    # Paginate — order by reputation descending
    query = query.order_by(UserFlyer.reputation.desc())
    query = query.offset((page_num - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    flyers = result.scalars().all()

    return ok(data=PageResult(
        items=[FlyerVO.model_validate(f).model_dump() for f in flyers],
        total=total,
        page_num=page_num,
        page_size=page_size,
    ).model_dump())


# ------------------------------------------------------------------
# GET /owners/list  — all owners (role_type=3)
# ------------------------------------------------------------------
@router.get("/owners/list")
async def get_all_owners(
    db: AsyncSession = Depends(get_db),
):
    """Get all device owners (role_type=3 in sys_user)."""
    result = await db.execute(
        select(UserOwner)
        .join(SysUser, SysUser.user_id == UserOwner.user_id)
        .where(
            UserOwner.is_deleted == 0,
            SysUser.role_type == 3,
            SysUser.is_deleted == 0,
        )
        .order_by(UserOwner.create_time.desc())
    )
    owners = result.scalars().all()

    return ok(data=[OwnerInfoVO.model_validate(o).model_dump() for o in owners])
