"""轮播图控制器 — Banner CRUD."""

from fastapi import APIRouter, Depends, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update, delete

from app.database import get_db
from app.models.models import Banner
from app.schemas.schemas import BannerCreateDTO
from app.utils.response import ok, error
from app.middleware.auth import get_current_user, get_current_user_optional

router = APIRouter(tags=["轮播图"])


# ------------------------------------------------------------------
# 获取活跃轮播图（公开）
# ------------------------------------------------------------------
@router.get("/api/banners")
async def get_active_banners(
    db: AsyncSession = Depends(get_db),
):
    """获取当前激活的轮播图（无需登录）."""
    result = await db.execute(
        select(Banner)
        .where(Banner.status == 1)
        .order_by(Banner.sort.asc())
    )
    banners = result.scalars().all()

    items = [
        {
            "id": b.id,
            "title": b.title,
            "image_url": b.image_url,
            "type": b.type,
            "sort": b.sort,
        }
        for b in banners
    ]

    return ok(data=items)


# ------------------------------------------------------------------
# 获取所有轮播图（管理后台）
# ------------------------------------------------------------------
@router.get("/api/admin/banners")
async def get_all_banners(
    page_num: int = Query(1, alias="pageNum"),
    page_size: int = Query(10, alias="pageSize"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """分页获取所有轮播图（管理员）."""
    offset = (page_num - 1) * page_size

    result = await db.execute(
        select(Banner).order_by(Banner.sort.asc()).offset(offset).limit(page_size)
    )
    banners = result.scalars().all()

    count_result = await db.execute(select(func.count(Banner.id)))
    total = count_result.scalar() or 0

    items = [
        {
            "id": b.id,
            "title": b.title,
            "image_url": b.image_url,
            "type": b.type,
            "sort": b.sort,
            "status": b.status,
            "create_time": b.create_time.isoformat() if b.create_time else None,
        }
        for b in banners
    ]

    return ok(data={"items": items, "total": total, "page_num": page_num, "page_size": page_size})


# ------------------------------------------------------------------
# 创建轮播图
# ------------------------------------------------------------------
@router.post("/api/admin/banners")
async def create_banner(
    dto: BannerCreateDTO,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """创建新的轮播图."""
    banner = Banner(
        title=dto.title,
        image_url=dto.image_url,
        type=str(dto.type) if dto.type else None,
        sort=dto.sort or 0,
        status=dto.status if dto.status is not None else 1,
    )
    db.add(banner)
    await db.flush()

    return ok(data={"id": banner.id}, message="创建成功")


# ------------------------------------------------------------------
# 更新轮播图
# ------------------------------------------------------------------
@router.put("/api/admin/banners/{id}")
async def update_banner(
    id: int,
    dto: BannerCreateDTO,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """更新轮播图信息."""
    result = await db.execute(select(Banner).where(Banner.id == id))
    banner = result.scalar_one_or_none()
    if banner is None:
        return error("轮播图不存在")

    await db.execute(
        update(Banner).where(Banner.id == id).values(
            title=dto.title,
            image_url=dto.image_url,
            type=str(dto.type) if dto.type else banner.type,
            sort=dto.sort if dto.sort is not None else banner.sort,
            status=dto.status if dto.status is not None else banner.status,
        )
    )

    return ok(message="更新成功")


# ------------------------------------------------------------------
# 删除轮播图
# ------------------------------------------------------------------
@router.delete("/api/admin/banners/{id}")
async def delete_banner(
    id: int,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """删除轮播图."""
    result = await db.execute(select(Banner).where(Banner.id == id))
    banner = result.scalar_one_or_none()
    if banner is None:
        return error("轮播图不存在")

    await db.execute(delete(Banner).where(Banner.id == id))

    return ok(message="删除成功")


# ------------------------------------------------------------------
# 上传轮播图图片
# ------------------------------------------------------------------
@router.post("/api/admin/banners/upload")
async def upload_banner_image(
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
):
    """上传轮播图图片到OSS."""
    # TODO: upload to OSS via oss_util
    # from app.utils.oss_util import upload_to_oss
    # url = await upload_to_oss(file, folder="banners")
    url = f"/upload/banners/{file.filename}"

    return ok(data={"url": url, "filename": file.filename}, message="上传成功")
