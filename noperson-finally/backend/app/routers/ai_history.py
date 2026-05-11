"""AI诊断历史控制器 — 诊断记录保存和查询."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.models.models import AiDiagnosisHistory
from app.utils.response import ok, error
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/api/ai/history", tags=["AI诊断历史"])


# ------------------------------------------------------------------
# 保存诊断历史
# ------------------------------------------------------------------
@router.post("/save")
async def save_diagnosis_history(
    crop_type: str = Query(..., alias="cropType"),
    image_url: str = Query(..., alias="imageUrl"),
    disease_name: str = Query(None, alias="diseaseName"),
    confidence: int = Query(0),
    recommended_pesticide: str = Query(None, alias="recommendedPesticide"),
    control_measures: str = Query(None, alias="controlMeasures"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """保存AI诊断历史记录."""
    user_id = user.get("user_id")

    history = AiDiagnosisHistory(
        user_id=user_id,
        crop_type=crop_type,
        image_url=image_url,
        disease_name=disease_name,
        confidence=confidence,
        recommended_pesticide=recommended_pesticide,
        control_measures=control_measures,
    )
    db.add(history)
    await db.flush()

    return ok(data={"id": history.id}, message="保存成功")


# ------------------------------------------------------------------
# 按用户获取诊断历史
# ------------------------------------------------------------------
@router.get("/user/{userId}")
async def get_user_history(
    userId: int,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取指定用户的所有诊断历史."""
    result = await db.execute(
        select(AiDiagnosisHistory)
        .where(AiDiagnosisHistory.user_id == userId)
        .order_by(AiDiagnosisHistory.create_time.desc())
    )
    histories = result.scalars().all()

    items = [
        {
            "id": h.id,
            "user_id": h.user_id,
            "crop_type": h.crop_type,
            "image_url": h.image_url,
            "disease_name": h.disease_name,
            "confidence": h.confidence,
            "recommended_pesticide": h.recommended_pesticide,
            "control_measures": h.control_measures,
            "create_time": h.create_time.isoformat() if h.create_time else None,
        }
        for h in histories
    ]

    return ok(data=items)


# ------------------------------------------------------------------
# 分页获取用户诊断历史
# ------------------------------------------------------------------
@router.get("/user/{userId}/page")
async def get_user_history_page(
    userId: int,
    page_num: int = Query(1, alias="pageNum"),
    page_size: int = Query(10, alias="pageSize"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """分页获取指定用户的诊断历史."""
    offset = (page_num - 1) * page_size

    result = await db.execute(
        select(AiDiagnosisHistory)
        .where(AiDiagnosisHistory.user_id == userId)
        .order_by(AiDiagnosisHistory.create_time.desc())
        .offset(offset)
        .limit(page_size)
    )
    histories = result.scalars().all()

    count_result = await db.execute(
        select(func.count(AiDiagnosisHistory.id)).where(AiDiagnosisHistory.user_id == userId)
    )
    total = count_result.scalar() or 0

    items = [
        {
            "id": h.id,
            "user_id": h.user_id,
            "crop_type": h.crop_type,
            "image_url": h.image_url,
            "disease_name": h.disease_name,
            "confidence": h.confidence,
            "recommended_pesticide": h.recommended_pesticide,
            "control_measures": h.control_measures,
            "create_time": h.create_time.isoformat() if h.create_time else None,
        }
        for h in histories
    ]

    return ok(data={"items": items, "total": total, "page_num": page_num, "page_size": page_size})
