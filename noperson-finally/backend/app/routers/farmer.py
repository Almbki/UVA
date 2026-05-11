"""农户控制器 — 飞手查看农户信息."""

from typing import Optional, List, Dict, Any

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.models import SysUser, OrderDemand
from app.schemas.schemas import DemandVO, PageResult
from app.utils.response import ok, error

router = APIRouter(prefix="/farmer", tags=["农户"])


def _get_user_id(current_user: dict) -> int:
    return int(current_user["sub"])


# ------------------------------------------------------------------
# 飞手查询农户列表
# ------------------------------------------------------------------
@router.get("/flyer/getFlyerList")
async def get_farmer_list_for_flyer(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
):
    """飞手浏览农户列表（仅 role_type=1 农户）."""
    query = select(SysUser).where(
        SysUser.role_type == 1,
        SysUser.is_deleted == 0,
    )

    # 总数
    from sqlalchemy import func
    count_result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = count_result.scalar() or 0

    query = query.order_by(SysUser.create_time.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    farmers = result.scalars().all()

    items = [
        {
            "user_id": f.user_id,
            "username": f.username,
            "phone": f.phone,
            "avatar": f.avatar,
            "real_name": f.real_name,
            "role_type": f.role_type,
            "status": f.status,
            "balance": f.balance,
            "create_time": f.create_time.isoformat() if f.create_time else None,
            "last_login_time": f.last_login_time.isoformat() if f.last_login_time else None,
        }
        for f in farmers
    ]

    return ok(data=PageResult(
        items=items,
        total=total,
        page_num=page,
        page_size=page_size,
    ).model_dump())


# ------------------------------------------------------------------
# 飞手查询单个农户详细信息及需求列表
# ------------------------------------------------------------------
@router.get("/flyer/info")
async def get_farmer_info(
    farmerId: int = Query(..., description="农户ID"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """飞手根据 ID 查询农户详细信息及需求列表."""
    # 查询农户信息
    result = await db.execute(
        select(SysUser).where(
            SysUser.user_id == farmerId,
            SysUser.is_deleted == 0,
        )
    )
    farmer = result.scalar_one_or_none()
    if farmer is None:
        return error("农户信息不存在")

    farmer_info = {
        "user_id": farmer.user_id,
        "username": farmer.username,
        "phone": farmer.phone,
        "avatar": farmer.avatar,
        "real_name": farmer.real_name,
        "role_type": farmer.role_type,
        "status": farmer.status,
        "balance": farmer.balance,
        "create_time": farmer.create_time.isoformat() if farmer.create_time else None,
        "last_login_time": farmer.last_login_time.isoformat() if farmer.last_login_time else None,
    }

    # 查询该农户的所有需求
    demand_result = await db.execute(
        select(OrderDemand)
        .where(OrderDemand.farmer_id == farmerId)
        .order_by(OrderDemand.create_time.desc())
    )
    demands = demand_result.scalars().all()

    return ok(data={
        "farmerInfo": farmer_info,
        "demands": [DemandVO.model_validate(d).model_dump() for d in demands],
        "totalDemands": len(demands),
    })
