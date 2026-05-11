"""消息控制器 — 站内消息、会话管理."""

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_, update

from app.database import get_db
from app.models.models import Message, Conversation, SysUser
from app.schemas.schemas import MessageDTO
from app.utils.response import ok, error
from app.middleware.auth import get_current_user

router = APIRouter(tags=["消息"])


# ------------------------------------------------------------------
# 发送消息
# ------------------------------------------------------------------
@router.post("/message/send")
async def send_message(
    dto: MessageDTO,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """发送站内消息."""
    sender_id = user.get("sub")

    # 验证接收者存在
    receiver_result = await db.execute(
        select(SysUser).where(SysUser.user_id == dto.receiver_id, SysUser.is_deleted == 0)
    )
    receiver = receiver_result.scalar_one_or_none()
    if receiver is None:
        return error("接收用户不存在")

    # 内容校验
    if not dto.content or not dto.content.strip():
        return error("消息内容不能为空")

    now = datetime.utcnow()

    # 如果没有 conversation_id，查找或创建会话
    conversation_id = dto.conversation_id
    if not conversation_id:
        # 查找两个用户之间的已有会话
        result = await db.execute(
            select(Conversation).where(
                or_(
                    and_(
                        Conversation.user1_id == str(sender_id),
                        Conversation.user2_id == str(dto.receiver_id),
                    ),
                    and_(
                        Conversation.user1_id == str(dto.receiver_id),
                        Conversation.user2_id == str(sender_id),
                    ),
                )
            )
        )
        conversation = result.scalar_one_or_none()
        if conversation is None:
            conversation = Conversation(
                user1_id=str(sender_id),
                user2_id=str(dto.receiver_id),
                create_time=now,
                update_time=now,
            )
            db.add(conversation)
            await db.flush()
        conversation_id = str(conversation.id)
    else:
        # 验证会话存在
        conv_result = await db.execute(
            select(Conversation).where(Conversation.id == int(conversation_id))
        )
        conv = conv_result.scalar_one_or_none()
        if conv is None:
            return error("会话不存在")

    # 创建消息
    message = Message(
        conversation_id=conversation_id,
        sender_id=sender_id,
        receiver_id=dto.receiver_id,
        message_type=dto.message_type,
        content=dto.content.strip(),
        related_order_id=dto.related_order_id,
        is_read=0,
        create_time=now,
        update_time=now,
    )
    db.add(message)
    await db.flush()

    # 更新会话最后活跃时间
    await db.execute(
        update(Conversation)
        .where(Conversation.id == int(conversation_id))
        .values(update_time=now)
    )

    return ok(data={
        "message_id": message.message_id,
        "conversation_id": conversation_id,
        "sender_id": sender_id,
        "receiver_id": dto.receiver_id,
        "content": dto.content.strip(),
        "create_time": now.isoformat(),
    }, message="消息发送成功")


# ------------------------------------------------------------------
# 获取用户的会话列表
# ------------------------------------------------------------------
@router.get("/message/conversations")
async def get_conversations(
    page: int = Query(1, ge=1),
    pageSize: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取当前用户的所有会话（分页），含最后一条消息和未读计数."""
    user_id = user.get("sub")
    user_id_str = str(user_id)
    offset = (page - 1) * pageSize

    # 查询总数
    count_result = await db.execute(
        select(func.count(Conversation.id)).where(
            or_(
                Conversation.user1_id == user_id_str,
                Conversation.user2_id == user_id_str,
            )
        )
    )
    total = count_result.scalar() or 0

    # 分页查询会话
    result = await db.execute(
        select(Conversation).where(
            or_(
                Conversation.user1_id == user_id_str,
                Conversation.user2_id == user_id_str,
            )
        )
        .order_by(Conversation.update_time.desc().nullslast())
        .offset(offset)
        .limit(pageSize)
    )
    conversations = result.scalars().all()

    items = []
    for conv in conversations:
        # 确定对方用户ID
        other_user_id = (
            int(conv.user2_id) if conv.user1_id == user_id_str else int(conv.user1_id)
        )

        # 查询对方用户信息
        other_user_result = await db.execute(
            select(SysUser).where(SysUser.user_id == other_user_id)
        )
        other_user = other_user_result.scalar_one_or_none()
        other_user_name = other_user.real_name or other_user.username if other_user else None
        other_user_avatar = other_user.avatar if other_user else None

        # 查询最后一条消息
        last_msg_result = await db.execute(
            select(Message)
            .where(Message.conversation_id == str(conv.id))
            .order_by(Message.message_id.desc())
            .limit(1)
        )
        last_msg = last_msg_result.scalar_one_or_none()

        # 查询未读消息数（发给我的、未读的）
        unread_result = await db.execute(
            select(func.count(Message.message_id)).where(
                Message.conversation_id == str(conv.id),
                Message.receiver_id == user_id,
                Message.is_read == 0,
            )
        )
        unread_count = unread_result.scalar() or 0

        items.append({
            "conversation_id": conv.id,
            "other_user_id": other_user_id,
            "other_user_name": other_user_name,
            "other_user_avatar": other_user_avatar,
            "last_message": last_msg.content if last_msg else None,
            "last_message_time": last_msg.create_time.isoformat() if last_msg and last_msg.create_time else None,
            "unread_count": unread_count,
        })

    return ok(data={"items": items, "total": total, "page_num": page, "page_size": pageSize})


# ------------------------------------------------------------------
# 获取会话中的消息
# ------------------------------------------------------------------
@router.get("/message/messages/{conversationId}")
async def get_messages(
    conversationId: str,
    pageNum: int = Query(1, alias="pageNum", ge=1),
    pageSize: int = Query(20, alias="pageSize", ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取指定会话的消息列表（分页）."""
    user_id = user.get("sub")
    offset = (pageNum - 1) * pageSize

    # 验证会话存在
    conv_result = await db.execute(
        select(Conversation).where(Conversation.id == int(conversationId))
    )
    conversation = conv_result.scalar_one_or_none()
    if conversation is None:
        return error("会话不存在")

    # 验证用户属于该会话
    user_id_str = str(user_id)
    if conversation.user1_id != user_id_str and conversation.user2_id != user_id_str:
        return error("无权访问该会话")

    # 查询总数
    count_result = await db.execute(
        select(func.count(Message.message_id)).where(
            Message.conversation_id == conversationId
        )
    )
    total = count_result.scalar() or 0

    # 分页查询消息（按时间正序，最早的在前）
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversationId)
        .order_by(Message.create_time.desc())
        .offset(offset)
        .limit(pageSize)
    )
    messages = result.scalars().all()

    # 自动标记对方发给我的消息为已读
    await db.execute(
        update(Message).where(
            Message.conversation_id == conversationId,
            Message.receiver_id == user_id,
            Message.is_read == 0,
        ).values(is_read=1)
    )

    # 反转为正序（最早的在前）
    messages = list(reversed(messages))

    items = [
        {
            "message_id": m.message_id,
            "conversation_id": m.conversation_id,
            "sender_id": m.sender_id,
            "receiver_id": m.receiver_id,
            "message_type": m.message_type,
            "content": m.content,
            "is_read": m.is_read,
            "related_order_id": m.related_order_id,
            "create_time": m.create_time.isoformat() if m.create_time else None,
        }
        for m in messages
    ]

    return ok(data={"items": items, "total": total, "page_num": pageNum, "page_size": pageSize})


# ------------------------------------------------------------------
# 标记会话消息已读
# ------------------------------------------------------------------
@router.put("/message/messages/{conversationId}/read")
async def mark_as_read(
    conversationId: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """标记指定会话的所有未读消息为已读."""
    user_id = user.get("sub")

    # 验证会话存在
    conv_result = await db.execute(
        select(Conversation).where(Conversation.id == int(conversationId))
    )
    conversation = conv_result.scalar_one_or_none()
    if conversation is None:
        return error("会话不存在")

    # 执行标记
    result = await db.execute(
        update(Message).where(
            Message.conversation_id == conversationId,
            Message.receiver_id == user_id,
            Message.is_read == 0,
        ).values(is_read=1, update_time=datetime.utcnow())
    )
    marked_count = result.rowcount

    return ok(data={"marked_count": marked_count}, message=f"已标记 {marked_count} 条消息为已读")


# ------------------------------------------------------------------
# 获取未读消息数
# ------------------------------------------------------------------
@router.get("/message/unread/count")
async def unread_count(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取当前用户的全局未读消息总数."""
    user_id = user.get("sub")

    result = await db.execute(
        select(func.count(Message.message_id)).where(
            Message.receiver_id == user_id,
            Message.is_read == 0,
        )
    )
    count = result.scalar() or 0

    return ok(data={"unread_count": count})


# ------------------------------------------------------------------
# 检查/创建管理员会话
# ------------------------------------------------------------------
@router.post("/message/check-admin-conversation")
async def check_admin_conversation(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """检查是否存在与管理员的会话，不存在则创建."""
    user_id = user.get("sub")
    now = datetime.utcnow()

    # 查询管理员角色用户 (role_type=0)
    admin_result = await db.execute(
        select(SysUser).where(SysUser.role_type == 0, SysUser.is_deleted == 0)
    )
    admin = admin_result.scalars().first()
    if admin is None:
        return error("系统管理员不存在")

    # 查找已有会话
    conv_result = await db.execute(
        select(Conversation).where(
            or_(
                and_(
                    Conversation.user1_id == str(user_id),
                    Conversation.user2_id == str(admin.user_id),
                ),
                and_(
                    Conversation.user1_id == str(admin.user_id),
                    Conversation.user2_id == str(user_id),
                ),
            )
        )
    )
    conversation = conv_result.scalar_one_or_none()

    if conversation is None:
        conversation = Conversation(
            user1_id=str(user_id),
            user2_id=str(admin.user_id),
            create_time=now,
            update_time=now,
        )
        db.add(conversation)
        await db.flush()

    return ok(data={
        "conversation_id": conversation.id,
        "admin_id": admin.user_id,
        "admin_name": admin.real_name or admin.username,
        "admin_avatar": admin.avatar,
        "other_user_type": 4,
    })
