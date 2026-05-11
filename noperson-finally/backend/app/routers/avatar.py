"""头像控制器 — 头像上传和代理."""

from fastapi import APIRouter, Depends, UploadFile, File, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.database import get_db
from app.models.models import SysUser
from app.utils.response import ok, error
from app.middleware.auth import get_current_user

router = APIRouter(tags=["头像"])


# ------------------------------------------------------------------
# 上传头像
# ------------------------------------------------------------------
@router.post("/file/upload")
async def upload_avatar(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """上传用户头像."""
    user_id = user.get("user_id")

    # 验证文件类型
    allowed_types = {"image/jpeg", "image/png", "image/gif", "image/webp"}
    if file.content_type not in allowed_types:
        return error("不支持的图片格式")

    # 验证文件大小（最大5MB）
    contents = await file.read()
    if len(contents) > 5 * 1024 * 1024:
        return error("文件大小不能超过5MB")

    # TODO: upload to OSS
    # from app.utils.oss_util import upload_to_oss
    # url = await upload_to_oss(file, folder="avatars")
    url = f"/upload/avatars/{user_id}/{file.filename}"

    # 更新用户头像
    await db.execute(
        update(SysUser).where(SysUser.user_id == user_id).values(avatar=url)
    )

    return ok(data={"url": url}, message="头像上传成功")


# ------------------------------------------------------------------
# 代理头像URL
# ------------------------------------------------------------------
@router.get("/file/proxy/{userId}/avatar")
async def proxy_avatar(
    userId: int,
    db: AsyncSession = Depends(get_db),
):
    """获取用户头像URL（重定向到实际OSS地址）."""
    result = await db.execute(
        select(SysUser.avatar).where(SysUser.user_id == userId)
    )
    avatar_url = result.scalar_one_or_none()

    if not avatar_url:
        # 返回默认头像
        return ok(data={"url": "/images/default-avatar.png"})

    # TODO: 在生产环境中应重定向到OSS签名URL
    return ok(data={"url": avatar_url})
