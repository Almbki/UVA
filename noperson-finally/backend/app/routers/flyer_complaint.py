"""飞手投诉控制器 — 投诉管理."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update

from app.database import get_db
from app.models.models import FlyerComplaint, UserFlyer
from app.utils.response import ok, error
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/api/flyer/complaint", tags=["飞手投诉"])


# ------------------------------------------------------------------
# 添加投诉
# ------------------------------------------------------------------
@router.post("/add")
async def add_complaint(
    order_id: int = Query(..., alias="orderId"),
    target_id: int = Query(..., alias="targetId"),
    reason: str = Query(...),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """提交对飞手的投诉."""
    reporter_id = user.get("user_id")

    complaint = FlyerComplaint(
        order_id=order_id,
        reporter_id=reporter_id,
        target_id=target_id,
        reason=reason,
        status=0,  # 待处理
    )
    db.add(complaint)
    await db.flush()

    # 更新飞手投诉计数
    flyer_result = await db.execute(
        select(UserFlyer).where(UserFlyer.user_id == target_id)
    )
    flyer = flyer_result.scalar_one_or_none()
    if flyer:
        await db.execute(
            update(UserFlyer).where(UserFlyer.flyer_id == flyer.flyer_id).values(
                complaint_count=flyer.complaint_count + 1
            )
        )

    return ok(data={"complaint_id": complaint.id}, message="投诉提交成功")


# ------------------------------------------------------------------
# 获取投诉列表
# ------------------------------------------------------------------
@router.get("/list/{targetId}")
async def complaint_list(
    targetId: int,
    page_num: int = Query(1, alias="pageNum"),
    page_size: int = Query(10, alias="pageSize"),
    db: AsyncSession = Depends(get_db),
):
    """获取指定对象的投诉列表."""
    offset = (page_num - 1) * page_size

    result = await db.execute(
        select(FlyerComplaint)
        .where(FlyerComplaint.target_id == targetId)
        .order_by(FlyerComplaint.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    complaints = result.scalars().all()

    count_result = await db.execute(
        select(func.count(FlyerComplaint.id)).where(FlyerComplaint.target_id == targetId)
    )
    total = count_result.scalar() or 0

    items = [
        {
            "id": c.id,
            "order_id": c.order_id,
            "reporter_id": c.reporter_id,
            "target_id": c.target_id,
            "reason": c.reason,
            "status": c.status,
            "result": c.result,
            "created_at": c.created_at.isoformat() if c.created_at else None,
        }
        for c in complaints
    ]

    return ok(data={"items": items, "total": total, "page_num": page_num, "page_size": page_size})


# ------------------------------------------------------------------
# 处理投诉
# ------------------------------------------------------------------
@router.post("/handle/{id}")
async def handle_complaint(
    id: int,
    status: int = Query(..., description="处理结果状态: 1=处理中, 2=已解决, 3=已驳回"),
    result: str = Query(None),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """处理投诉（管理员操作）."""
    complaint_result = await db.execute(
        select(FlyerComplaint).where(FlyerComplaint.id == id)
    )
    complaint = complaint_result.scalar_one_or_none()
    if complaint is None:
        return error("投诉不存在")

    await db.execute(
        update(FlyerComplaint).where(FlyerComplaint.id == id).values(
            status=status,
            result=result,
        )
    )

    return ok(message="投诉处理完成")


# ------------------------------------------------------------------
# 检查投诉状态
# ------------------------------------------------------------------
@router.get("/check")
async def check_complaint(
    order_id: int = Query(..., alias="orderId"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """检查当前用户是否已投诉过该订单."""
    reporter_id = user.get("user_id")

    result = await db.execute(
        select(FlyerComplaint).where(
            FlyerComplaint.order_id == order_id,
            FlyerComplaint.reporter_id == reporter_id,
        )
    )
    complaint = result.scalar_one_or_none()

    return ok(data={
        "complainted": complaint is not None,
        "status": complaint.status if complaint else None,
    })


# ------------------------------------------------------------------
# 待处理投诉数量
# ------------------------------------------------------------------
@router.get("/pending/count")
async def pending_count(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取待处理投诉数量（管理员）."""
    result = await db.execute(
        select(func.count(FlyerComplaint.id)).where(FlyerComplaint.status == 0)
    )
    count = result.scalar() or 0

    return ok(data={"pending_count": count})
