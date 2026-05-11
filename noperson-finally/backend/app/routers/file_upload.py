"""文件上传控制器 — OSS文件上传."""

from fastapi import APIRouter, Depends, UploadFile, File

from app.utils.response import ok, error
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/upload", tags=["文件上传"])


# ------------------------------------------------------------------
# 上传图片
# ------------------------------------------------------------------
@router.post("/image")
async def upload_image(
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
):
    """上传图片到OSS."""
    # 验证文件类型
    allowed_types = {"image/jpeg", "image/png", "image/gif", "image/webp"}
    if file.content_type not in allowed_types:
        return error("不支持的图片格式，仅支持 JPEG, PNG, GIF, WebP")

    # 验证文件大小（最大10MB）
    contents = await file.read()
    if len(contents) > 10 * 1024 * 1024:
        return error("文件大小不能超过10MB")

    # TODO: upload to OSS via oss_util
    # from app.utils.oss_util import upload_to_oss
    # url = await upload_to_oss(file, folder="images")
    url = f"/upload/images/{file.filename}"

    return ok(data={"url": url, "filename": file.filename, "size": len(contents)}, message="上传成功")
