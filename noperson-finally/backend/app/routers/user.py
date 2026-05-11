"""User controller — profile view/edit, balance, recharge, withdrawal, transactions."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.models import SysUser, TransactionRecord
from app.schemas.schemas import UserInfoVO, UserInfoUpdateDTO, BalanceUpdateDTO, PageResult
from app.utils.response import ok, error

router = APIRouter(prefix="/user", tags=["User"])


def _get_user_id(current_user: dict) -> int:
    """Extract user ID from JWT payload."""
    return int(current_user["sub"])


# ------------------------------------------------------------------
# GET /info  — get current user info
# ------------------------------------------------------------------
@router.get("/info")
async def get_user_info(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get the current logged-in user's full profile."""
    user_id = _get_user_id(current_user)
    result = await db.execute(select(SysUser).where(SysUser.user_id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        return error("User not found")
    return ok(data=UserInfoVO.model_validate(user).model_dump())


# ------------------------------------------------------------------
# PUT /info  — update user fields
# ------------------------------------------------------------------
@router.put("/info")
async def update_user_info(
    dto: UserInfoUpdateDTO,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update the current user's profile fields."""
    user_id = _get_user_id(current_user)
    result = await db.execute(select(SysUser).where(SysUser.user_id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        return error("User not found")

    update_data = dto.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)

    return ok(message="Profile updated successfully")


# ------------------------------------------------------------------
# GET /balance  — get user balance
# ------------------------------------------------------------------
@router.get("/balance")
async def get_balance(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get the current user's balance."""
    user_id = _get_user_id(current_user)
    result = await db.execute(select(SysUser).where(SysUser.user_id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        return error("User not found")
    return ok(data={"balance": user.balance})


# ------------------------------------------------------------------
# POST /balance/update  — generic balance update
# ------------------------------------------------------------------
@router.post("/balance/update")
async def update_balance(
    dto: BalanceUpdateDTO,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update balance by amount (positive to add, negative to subtract)."""
    user_id = _get_user_id(current_user)
    result = await db.execute(select(SysUser).where(SysUser.user_id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        return error("User not found")

    new_balance = user.balance + dto.amount
    if new_balance < 0:
        return error("Insufficient balance")
    user.balance = new_balance

    return ok(message="Balance updated successfully")


# ------------------------------------------------------------------
# POST /balance/recharge  — add to balance + create TransactionRecord(INCOME)
# ------------------------------------------------------------------
@router.post("/balance/recharge")
async def recharge_balance(
    dto: BalanceUpdateDTO,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Recharge: add amount to balance and record an INCOME transaction."""
    user_id = _get_user_id(current_user)
    if dto.amount <= 0:
        return error("Recharge amount must be greater than 0")

    result = await db.execute(select(SysUser).where(SysUser.user_id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        return error("User not found")

    user.balance += dto.amount

    # Create transaction record
    transaction = TransactionRecord(
        user_id=user_id,
        amount=dto.amount,
        transaction_type="INCOME",
        status=1,
        description="Account recharge",
        create_time=datetime.utcnow(),
        update_time=datetime.utcnow(),
    )
    db.add(transaction)
    await db.flush()

    return ok(data={"balance": user.balance}, message="Recharge successful")


# ------------------------------------------------------------------
# POST /balance/withdraw  — subtract from balance + create TransactionRecord(EXPENSE)
# ------------------------------------------------------------------
@router.post("/balance/withdraw")
async def withdraw_balance(
    dto: BalanceUpdateDTO,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Withdraw: subtract amount from balance and record an EXPENSE transaction."""
    user_id = _get_user_id(current_user)
    if dto.amount <= 0:
        return error("Withdrawal amount must be greater than 0")

    result = await db.execute(select(SysUser).where(SysUser.user_id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        return error("User not found")

    if user.balance < dto.amount:
        return error("Insufficient balance")

    user.balance -= dto.amount

    # Create transaction record
    transaction = TransactionRecord(
        user_id=user_id,
        amount=dto.amount,
        transaction_type="EXPENSE",
        status=1,
        description="Account withdrawal",
        create_time=datetime.utcnow(),
        update_time=datetime.utcnow(),
    )
    db.add(transaction)
    await db.flush()

    return ok(data={"balance": user.balance}, message="Withdrawal successful")


# ------------------------------------------------------------------
# GET /transactions  — paginated transaction history
# ------------------------------------------------------------------
@router.get("/transactions")
async def get_transactions(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    start_time: Optional[str] = Query(None, description="Start time: yyyy-MM-dd HH:mm:ss"),
    end_time: Optional[str] = Query(None, description="End time: yyyy-MM-dd HH:mm:ss"),
    transaction_type: Optional[str] = Query(None, description="Transaction type: INCOME / EXPENSE"),
):
    """Get paginated transaction history for the current user."""
    user_id = _get_user_id(current_user)

    query = select(TransactionRecord).where(TransactionRecord.user_id == user_id)

    # Filter by time range
    if start_time:
        try:
            start_dt = datetime.strptime(start_time, "%Y-%m-%d %H:%M:%S")
            query = query.where(TransactionRecord.create_time >= start_dt)
        except ValueError:
            return error("Invalid start_time format. Use yyyy-MM-dd HH:mm:ss")
    if end_time:
        try:
            end_dt = datetime.strptime(end_time, "%Y-%m-%d %H:%M:%S")
            query = query.where(TransactionRecord.create_time <= end_dt)
        except ValueError:
            return error("Invalid end_time format. Use yyyy-MM-dd HH:mm:ss")

    # Filter by transaction type
    if transaction_type:
        query = query.where(TransactionRecord.transaction_type == transaction_type)

    # Count
    count_result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = count_result.scalar() or 0

    # Paginate
    query = query.order_by(TransactionRecord.create_time.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    records = result.scalars().all()

    items = []
    for r in records:
        items.append({
            "id": r.id,
            "user_id": r.user_id,
            "amount": float(r.amount) if r.amount else 0,
            "transaction_type": r.transaction_type,
            "status": r.status,
            "description": r.description,
            "related_demand_id": r.related_demand_id,
            "create_time": r.create_time.isoformat() if r.create_time else None,
            "update_time": r.update_time.isoformat() if r.update_time else None,
        })

    return ok(data=PageResult(
        items=items,
        total=total,
        page_num=page,
        page_size=page_size,
    ).model_dump())
