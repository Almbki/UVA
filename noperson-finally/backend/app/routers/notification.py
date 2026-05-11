"""通知控制器 — 通知推送、已读管理."""

from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update

from app.database import get_db
from app.models.models import Notification
from app.utils.response import ok, error
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/notification", tags=["通知"])

# 通知类型映射（与 Java NotificationDTO.setTypeWithCode 一致）
NOTIFY_TYPE_MAP = {
    2: "订单通知",
    3: "审核通知",
    4: "评价通知",
}


def _build_notification_item(n: Notification) -> dict:
    """将 Notification ORM 对象转换为前端展示 DTO."""
    type_code = str(n.notify_type) if n.notify_type is not None else None
    type_label = NOTIFY_TYPE_MAP.get(n.notify_type, "系统通知") if type_code else "系统通知"

    return {
        "notice_id": n.notification_id,
        "title": n.title,
        "content": n.content,
        "type": type_label,
        "notify_type": n.notify_type,
        "related_id": n.related_id,
        "is_read": n.is_read,
        "send_time": n.send_time.isoformat() if n.send_time else None,
        "read_time": n.read_time.isoformat() if n.read_time else None,
    }


# ------------------------------------------------------------------
# 获取未读通知数
# ------------------------------------------------------------------
@router.get("/unreadCount")
async def unread_count(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取当前用户的未读通知总数."""
    user_id = user.get("sub")

    result = await db.execute(
        select(func.count(Notification.notification_id)).where(
            Notification.user_id == user_id,
            Notification.is_read == 0,
            Notification.is_deleted == 0,
        )
    )
    count = result.scalar() or 0

    return ok(data=count)


# ------------------------------------------------------------------
# 标记通知已读
# ------------------------------------------------------------------
@router.post("/markAsRead")
async def mark_as_read(
    noticeId: int = Query(..., alias="noticeId"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """标记单条通知为已读."""
    user_id = user.get("sub")

    # 验证通知存在且属于当前用户
    result = await db.execute(
        select(Notification).where(
            Notification.notification_id == noticeId,
            Notification.user_id == user_id,
            Notification.is_deleted == 0,
        )
    )
    notification = result.scalar_one_or_none()
    if notification is None:
        return error("通知不存在")

    # 如果已读则直接返回
    if notification.is_read == 1:
        return ok(data=True, message="该通知已读")

    now = datetime.utcnow()
    await db.execute(
        update(Notification)
        .where(Notification.notification_id == noticeId)
        .values(is_read=1, read_time=now)
    )

    return ok(data=True, message="已标记为已读")


# ------------------------------------------------------------------
# 批量标记已读
# ------------------------------------------------------------------
@router.post("/batchMarkAsRead")
async def batch_mark_as_read(
    noticeIds: List[int] = Body(..., embed=True),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """批量标记多条通知为已读."""
    user_id = user.get("sub")

    if not noticeIds:
        return error("通知ID列表不能为空")

    now = datetime.utcnow()
    result = await db.execute(
        update(Notification).where(
            Notification.notification_id.in_(noticeIds),
            Notification.user_id == user_id,
            Notification.is_deleted == 0,
            Notification.is_read == 0,
        ).values(is_read=1, read_time=now)
    )
    marked_count = result.rowcount

    return ok(data=marked_count, message=f"已批量标记 {marked_count} 条通知为已读")


# ------------------------------------------------------------------
# 获取通知列表（分页）
# ------------------------------------------------------------------
@router.get("/list")
async def notification_list(
    pageNum: int = Query(1, alias="pageNum", ge=1),
    pageSize: int = Query(10, alias="pageSize", ge=1, le=100),
    isRead: int = Query(None, alias="isRead"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """分页获取当前用户的通知列表."""
    user_id = user.get("sub")
    offset = (pageNum - 1) * pageSize

    # 基础查询条件
    base_where = [
        Notification.user_id == user_id,
        Notification.is_deleted == 0,
    ]
    if isRead is not None:
        base_where.append(Notification.is_read == isRead)

    # 查询总数
    count_result = await db.execute(
        select(func.count(Notification.notification_id)).where(*base_where)
    )
    total = count_result.scalar() or 0

    # 分页查询
    query = (
        select(Notification)
        .where(*base_where)
        .order_by(Notification.send_time.desc().nullslast())
        .offset(offset)
        .limit(pageSize)
    )

    result = await db.execute(query)
    notifications = result.scalars().all()

    items = [_build_notification_item(n) for n in notifications]

    return ok(data={
        "items": items,
        "total": total,
        "page_num": pageNum,
        "page_size": pageSize,
    })
