"""Device image upload/delete router — mirrors the Java DeviceImageController."""

import logging
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, UploadFile, File, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user
from app.utils.response import ok, error
from app.utils.oss_util import upload_file, delete_file

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/device/image", tags=["设备图片"])


# ---------------------------------------------------------------------------
# POST /device/image/upload — upload device image
# ---------------------------------------------------------------------------
@router.post("/upload")
async def upload_device_image(
    file: UploadFile = File(..., description="设备图片文件"),
    current_user: dict = Depends(get_current_user),
):
    """上传设备图片"""
    try:
        # Read file content
        content = await file.read()

        # Generate unique object name under device/ folder
        ext = ""
        if file.filename and "." in file.filename:
            ext = "." + file.filename.rsplit(".", 1)[1]
        object_name = f"device/{datetime.now().strftime('%Y%m%d%H%M%S')}_{uuid.uuid4().hex[:8]}{ext}"

        # Upload to OSS
        image_url = upload_file(content, object_name)

        logger.info("设备图片上传成功: %s", image_url)
        return ok(image_url, message="图片上传成功")
    except Exception as e:
        logger.error("设备图片上传失败: %s", e)
        return error(f"图片上传失败: {e}")


# ---------------------------------------------------------------------------
# DELETE /device/image/delete — delete device image
# ---------------------------------------------------------------------------
@router.delete("/delete")
async def delete_device_image(
    filePath: str = Query(..., description="图片路径（OSS object key）"),
    current_user: dict = Depends(get_current_user),
):
    """删除设备图片"""
    try:
        delete_file(filePath)

        logger.info("设备图片删除成功: %s", filePath)
        return ok(None, message="图片删除成功")
    except Exception as e:
        logger.error("设备图片删除失败: %s", e)
        return error(f"图片删除失败: {e}")
