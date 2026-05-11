"""地图代理控制器 — 代理腾讯地图API请求."""

from fastapi import APIRouter, Depends, Query
import httpx

from app.utils.response import ok, error
from app.middleware.auth import get_current_user_optional

router = APIRouter(prefix="/ws", tags=["地图代理"])


# TODO: 从 config 中读取腾讯地图密钥
TENCENT_MAP_KEY = "YOUR_TENCENT_MAP_KEY"  # Replace with settings value


# ------------------------------------------------------------------
# 代理区划子节点查询
# ------------------------------------------------------------------
@router.get("/district/v1/getchildren")
async def proxy_get_children(
    parent_id: int = Query(..., alias="id", description="父级行政区划ID"),
):
    """代理腾讯地图 — 获取下级行政区划."""
    url = f"https://apis.map.qq.com/ws/district/v1/getchildren"
    params = {"id": parent_id, "key": TENCENT_MAP_KEY}

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, params=params)
            data = resp.json()
        return ok(data=data)
    except httpx.RequestError as e:
        return error(f"地图服务请求失败: {str(e)}")
    except Exception as e:
        return error(f"代理请求异常: {str(e)}")


# ------------------------------------------------------------------
# 代理区划列表查询
# ------------------------------------------------------------------
@router.get("/district/v1/list")
async def proxy_list_districts(
    nation: int = Query(1, description="国家ID，中国=1"),
):
    """代理腾讯地图 — 获取一级行政区划列表."""
    url = f"https://apis.map.qq.com/ws/district/v1/list"
    params = {"nation": nation, "key": TENCENT_MAP_KEY}

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(url, params=params)
            data = resp.json()
        return ok(data=data)
    except httpx.RequestError as e:
        return error(f"地图服务请求失败: {str(e)}")
    except Exception as e:
        return error(f"代理请求异常: {str(e)}")
