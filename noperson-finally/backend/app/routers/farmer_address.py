"""Farmer address controller — favorite address management (upsert, query by type)."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete as sa_delete

from app.database import get_db
from app.models.models import FarmerFavoriteAddress
from app.utils.response import ok, error
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/farmer/address", tags=["Farmer Address"])


def _get_user_id(current_user: dict) -> int:
    return int(current_user["sub"])


# ------------------------------------------------------------------
# Request DTO
# ------------------------------------------------------------------
class AddressSaveDTO(BaseModel):
    order_type: int
    land_name: Optional[str] = None
    land_boundary: Optional[str] = None
    crop_type: Optional[str] = None
    land_location: Optional[str] = None
    land_area: Optional[int] = None
    pest_type: Optional[str] = None
    inspection_purpose: Optional[str] = None
    expected_resolution: Optional[str] = None


def _address_to_dict(a: FarmerFavoriteAddress) -> dict:
    return {
        "id": a.id,
        "farmer_id": a.farmer_id,
        "order_type": a.order_type,
        "land_name": a.land_name,
        "land_boundary": a.land_boundary,
        "crop_type": a.crop_type,
        "land_location": a.land_location,
        "land_area": a.land_area,
        "pest_type": a.pest_type,
        "inspection_purpose": a.inspection_purpose,
        "expected_resolution": a.expected_resolution,
        "create_time": a.create_time.isoformat() if a.create_time else None,
        "update_time": a.update_time.isoformat() if a.update_time else None,
    }


# ------------------------------------------------------------------
# GET /list  — get farmer's saved addresses
# ------------------------------------------------------------------
@router.get("/list")
async def address_list(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Get all saved favorite addresses for the current farmer."""
    user_id = _get_user_id(user)

    result = await db.execute(
        select(FarmerFavoriteAddress)
        .where(FarmerFavoriteAddress.farmer_id == user_id)
        .order_by(FarmerFavoriteAddress.create_time.desc())
    )
    addresses = result.scalars().all()

    return ok(data=[_address_to_dict(a) for a in addresses])


# ------------------------------------------------------------------
# GET /by-type  — get address by order_type
# ------------------------------------------------------------------
@router.get("/by-type")
async def address_by_type(
    order_type: int = Query(..., alias="orderType"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Get favorite addresses filtered by order type for the current farmer."""
    user_id = _get_user_id(user)

    result = await db.execute(
        select(FarmerFavoriteAddress).where(
            FarmerFavoriteAddress.farmer_id == user_id,
            FarmerFavoriteAddress.order_type == order_type,
        )
    )
    addresses = result.scalars().all()

    return ok(data=[_address_to_dict(a) for a in addresses])


# ------------------------------------------------------------------
# POST /save  — save/update favorite address (upsert by farmer_id + order_type)
# ------------------------------------------------------------------
@router.post("/save")
async def save_address(
    dto: AddressSaveDTO,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Save or update a favorite address. Upserts by farmer_id + order_type."""
    user_id = _get_user_id(user)
    now = datetime.utcnow()

    # Check for existing address with same farmer_id + order_type
    result = await db.execute(
        select(FarmerFavoriteAddress).where(
            FarmerFavoriteAddress.farmer_id == user_id,
            FarmerFavoriteAddress.order_type == dto.order_type,
        )
    )
    existing = result.scalar_one_or_none()

    if existing:
        # Update existing
        existing.land_name = dto.land_name
        existing.land_boundary = dto.land_boundary
        existing.crop_type = dto.crop_type
        existing.land_location = dto.land_location
        existing.land_area = dto.land_area
        existing.pest_type = dto.pest_type
        existing.inspection_purpose = dto.inspection_purpose
        existing.expected_resolution = dto.expected_resolution
        existing.update_time = now
        await db.flush()
        return ok(data={"id": existing.id}, message="Address updated successfully")
    else:
        # Create new
        address = FarmerFavoriteAddress(
            farmer_id=user_id,
            order_type=dto.order_type,
            land_name=dto.land_name,
            land_boundary=dto.land_boundary,
            crop_type=dto.crop_type,
            land_location=dto.land_location,
            land_area=dto.land_area,
            pest_type=dto.pest_type,
            inspection_purpose=dto.inspection_purpose,
            expected_resolution=dto.expected_resolution,
            create_time=now,
            update_time=now,
        )
        db.add(address)
        await db.flush()
        return ok(data={"id": address.id}, message="Address saved successfully")


# ------------------------------------------------------------------
# DELETE /delete  — delete address by order_type
# ------------------------------------------------------------------
@router.delete("/delete")
async def delete_address(
    order_type: int = Query(..., alias="orderType"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Delete the favorite address for a given order type."""
    user_id = _get_user_id(user)

    # Find the address
    result = await db.execute(
        select(FarmerFavoriteAddress).where(
            FarmerFavoriteAddress.farmer_id == user_id,
            FarmerFavoriteAddress.order_type == order_type,
        )
    )
    address = result.scalar_one_or_none()
    if address is None:
        return error("Address not found for this order type")

    await db.execute(
        sa_delete(FarmerFavoriteAddress).where(
            FarmerFavoriteAddress.farmer_id == user_id,
            FarmerFavoriteAddress.order_type == order_type,
        )
    )

    return ok(message="Address deleted successfully")
