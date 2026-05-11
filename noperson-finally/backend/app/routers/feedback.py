"""反馈控制器 — 需求反馈提交."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.models import DemandFeedback, OrderDemand, SysUser
from app.schemas.schemas import FeedbackCreateDTO
from app.utils.response import ok, error
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/feedback", tags=["反馈"])


# ------------------------------------------------------------------
# 提交需求反馈
# ------------------------------------------------------------------
@router.post("/demand/{demandId}")
async def submit_feedback(
    demandId: int,
    dto: FeedbackCreateDTO,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """农户为需求提交反馈."""
    user_id = user.get("user_id")

    # 检查需求是否存在
    demand_result = await db.execute(
        select(OrderDemand).where(OrderDemand.demand_id == demandId)
    )
    demand = demand_result.scalar_one_or_none()
    if demand is None:
        return error("需求不存在")

    # 获取农户信息
    user_result = await db.execute(
        select(SysUser).where(SysUser.user_id == user_id)
    )
    user_obj = user_result.scalar_one_or_none()

    # 获取飞手信息（如果已接单）
    flyer_name = None
    if demand.flyer_id:
        flyer_result = await db.execute(
            select(SysUser).where(SysUser.user_id == demand.flyer_id)
        )
        flyer_obj = flyer_result.scalar_one_or_none()
        if flyer_obj:
            flyer_name = flyer_obj.real_name

    feedback = DemandFeedback(
        demand_id=demandId,
        farmer_id=user_id,
        farmer_name=user_obj.real_name if user_obj else None,
        flyer_id=demand.flyer_id or 0,
        flyer_name=flyer_name,
        feedback_type=dto.feedback_type,
        feedback_content=dto.feedback_content,
        feedback_images=dto.feedback_images,
    )
    db.add(feedback)
    await db.flush()

    return ok(data={"feedback_id": feedback.id}, message="反馈提交成功")
