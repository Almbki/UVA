"""AI诊断控制器 — 作物AI识别诊断."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.schemas import AiDiagnoseRequest
from app.utils.response import ok, error
from app.middleware.auth import get_current_user

import httpx

router = APIRouter(prefix="/api/ai", tags=["AI诊断"])


# ------------------------------------------------------------------
# AI作物诊断
# ------------------------------------------------------------------
@router.post("/diagnose")
async def diagnose(
    dto: AiDiagnoseRequest,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """AI作物病虫害诊断（调用外部AI API）."""
    # TODO: 调用外部AI识别API
    # 示例: POST to external AI service with crop_type and image_url
    #
    # async with httpx.AsyncClient() as client:
    #     resp = await client.post(
    #         settings.AI_DIAGNOSE_URL,
    #         json={"crop_type": dto.crop_type, "image_url": dto.image_url},
    #         timeout=30.0,
    #     )
    #     result = resp.json()
    #
    # 返回模拟诊断结果
    diagnosis_result = {
        "crop_type": dto.crop_type,
        "image_url": dto.image_url,
        "disease_name": "稻瘟病",  # TODO: from AI API
        "confidence": 0.92,  # TODO: from AI API
        "recommended_pesticide": "三环唑、稻瘟灵",
        "control_measures": "1. 及时清除病株残体\n2. 合理施肥避免偏施氮肥\n3. 药剂防治：三环唑喷雾",
        "severity": "中度",
    }

    return ok(data=diagnosis_result, message="诊断完成")
