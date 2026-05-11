"""飞手评价控制器 — 评价管理."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update

from app.database import get_db
from app.models.models import FlyerEvaluation, UserFlyer
from app.schemas.schemas import EvaluationDTO
from app.utils.response import ok, error
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/api/flyer/evaluation", tags=["飞手评价"])


# ------------------------------------------------------------------
# 添加评价
# ------------------------------------------------------------------
@router.post("/add")
async def add_evaluation(
    order_id: int = Query(..., alias="orderId"),
    flyer_id: int = Query(..., alias="flyerId"),
    score_quality: int = Query(..., alias="scoreQuality"),
    score_punctuality: int = Query(..., alias="scorePunctuality"),
    score_attitude: int = Query(..., alias="scoreAttitude"),
    score_efficiency: int = Query(..., alias="scoreEfficiency"),
    comment: str = Query(None),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """为飞手添加评价."""
    farmer_id = user.get("user_id")

    # 检查是否已评价过
    existing = await db.execute(
        select(FlyerEvaluation).where(
            FlyerEvaluation.order_id == order_id,
            FlyerEvaluation.farmer_id == farmer_id,
        )
    )
    if existing.scalar_one_or_none():
        return error("您已评价过该订单")

    evaluation = FlyerEvaluation(
        order_id=order_id,
        flyer_id=flyer_id,
        farmer_id=farmer_id,
        score_quality=score_quality,
        score_punctuality=score_punctuality,
        score_attitude=score_attitude,
        score_efficiency=score_efficiency,
        comment=comment,
    )
    db.add(evaluation)
    await db.flush()

    # TODO: 异步更新飞手的综合评分和统计
    return ok(data={"evaluation_id": evaluation.id}, message="评价成功")


# ------------------------------------------------------------------
# 获取飞手评价列表
# ------------------------------------------------------------------
@router.get("/list/{userId}")
async def evaluation_list(
    userId: int,
    page_num: int = Query(1, alias="pageNum"),
    page_size: int = Query(10, alias="pageSize"),
    db: AsyncSession = Depends(get_db),
):
    """获取指定飞手的评价列表."""
    offset = (page_num - 1) * page_size

    result = await db.execute(
        select(FlyerEvaluation)
        .where(FlyerEvaluation.flyer_id == userId)
        .order_by(FlyerEvaluation.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    evaluations = result.scalars().all()

    count_result = await db.execute(
        select(func.count(FlyerEvaluation.id)).where(FlyerEvaluation.flyer_id == userId)
    )
    total = count_result.scalar() or 0

    items = [
        {
            "id": e.id,
            "order_id": e.order_id,
            "flyer_id": e.flyer_id,
            "farmer_id": e.farmer_id,
            "score_quality": e.score_quality,
            "score_punctuality": e.score_punctuality,
            "score_attitude": e.score_attitude,
            "score_efficiency": e.score_efficiency,
            "comment": e.comment,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        }
        for e in evaluations
    ]

    return ok(data={"items": items, "total": total, "page_num": page_num, "page_size": page_size})


# ------------------------------------------------------------------
# 获取好评率
# ------------------------------------------------------------------
@router.get("/positive-rate/{userId}")
async def positive_rate(
    userId: int,
    db: AsyncSession = Depends(get_db),
):
    """获取飞手好评率（score >= 4 为好评）."""
    # 总评价数
    total_result = await db.execute(
        select(func.count(FlyerEvaluation.id)).where(FlyerEvaluation.flyer_id == userId)
    )
    total = total_result.scalar() or 0

    if total == 0:
        return ok(data={"positive_rate": 0, "total": 0, "positive_count": 0})

    # 好评数（四维度均分 >= 4）
    positive_result = await db.execute(
        select(func.count(FlyerEvaluation.id)).where(
            FlyerEvaluation.flyer_id == userId,
            (
                FlyerEvaluation.score_quality
                + FlyerEvaluation.score_punctuality
                + FlyerEvaluation.score_attitude
                + FlyerEvaluation.score_efficiency
            ) >= 16,  # 4 * 4 = 16
        )
    )
    positive_count = positive_result.scalar() or 0
    rate = round(positive_count / total * 100, 1) if total > 0 else 0

    return ok(data={"positive_rate": rate, "total": total, "positive_count": positive_count})


# ------------------------------------------------------------------
# 获取评价数量
# ------------------------------------------------------------------
@router.get("/count/{userId}")
async def evaluation_count(
    userId: int,
    db: AsyncSession = Depends(get_db),
):
    """获取飞手评价总数."""
    result = await db.execute(
        select(func.count(FlyerEvaluation.id)).where(FlyerEvaluation.flyer_id == userId)
    )
    count = result.scalar() or 0

    return ok(data={"count": count})


# ------------------------------------------------------------------
# 检查是否已评价
# ------------------------------------------------------------------
@router.get("/check")
async def check_evaluation(
    order_id: int = Query(..., alias="orderId"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """检查当前用户是否已对指定订单评价过."""
    farmer_id = user.get("user_id")

    result = await db.execute(
        select(FlyerEvaluation).where(
            FlyerEvaluation.order_id == order_id,
            FlyerEvaluation.farmer_id == farmer_id,
        )
    )
    evaluation = result.scalar_one_or_none()

    return ok(data={"evaluated": evaluation is not None})


# ------------------------------------------------------------------
# 更新飞手信用分
# ------------------------------------------------------------------
@router.post("/update-credit/{flyerId}")
async def update_credit(
    flyerId: int,
    credit_delta: int = Query(..., alias="creditDelta", description="信用分变化量，正加负减"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """更新飞手信用分（管理员操作）."""
    result = await db.execute(select(UserFlyer).where(UserFlyer.flyer_id == flyerId))
    flyer = result.scalar_one_or_none()
    if flyer is None:
        return error("飞手不存在")

    new_score = max(0, flyer.credit_score + credit_delta)
    await db.execute(
        update(UserFlyer).where(UserFlyer.flyer_id == flyerId).values(credit_score=new_score)
    )

    return ok(data={"credit_score": new_score}, message="信用分更新成功")
