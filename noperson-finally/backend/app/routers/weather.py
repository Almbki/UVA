"""天气控制器 — 雷达图、台风路径."""

from fastapi import APIRouter, Depends

from app.utils.response import ok, error
from app.middleware.auth import get_current_user_optional

import httpx

router = APIRouter(prefix="/api/weather", tags=["天气"])


# ------------------------------------------------------------------
# 获取雷达图URL
# ------------------------------------------------------------------
@router.get("/radar")
async def get_radar_image():
    """获取气象雷达图URL（公开接口）."""
    # TODO: 从气象API获取最新雷达图URL
    # 示例: GET https://api.qweather.com/v7/radar/now
    # 或使用中央气象台雷达图接口
    radar_url = "https://weather.com/images/radar.png"  # placeholder

    return ok(data={
        "url": radar_url,
        "description": "全国气象雷达拼图",
    })


# ------------------------------------------------------------------
# 获取台风路径
# ------------------------------------------------------------------
@router.get("/typhoon")
async def get_typhoon_image():
    """获取台风路径图URL（公开接口）."""
    # TODO: 从气象API获取台风路径数据
    # 示例: GET https://typhoon.nmc.cn/weatherservice/typhoon/jsons/list_default
    typhoon_url = "https://typhoon.nmc.cn/images/typhoon.png"  # placeholder

    return ok(data={
        "url": typhoon_url,
        "description": "台风路径实时图",
    })
