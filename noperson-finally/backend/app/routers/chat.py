"""Chat controller — instant messaging: conversations, messages, unread counts."""

from datetime import datetime
from typing import Optional, List

from fastapi import APIRouter, Depends, Query, UploadFile, File
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, and_, delete as sa_delete, update

from app.database import get_db
from app.models.models import Conversation, Message, SysUser
from app.utils.response import ok, error
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/chat", tags=["Chat"])


def _get_user_id(current_user: dict) -> int:
    return int(current_user["sub"])


# ------------------------------------------------------------------
# Request / response DTOs
# ------------------------------------------------------------------
class ConversationCreateDTO(BaseModel):
    user1_id: int
    user2_id: int


class MessageSendDTO(BaseModel):
    conversation_id: int
    receiver_id: int
    content: str
    message_type: int = 1  # 1=text, 2=image, 3=system
    related_order_id: Optional[int] = None


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------
async def _get_user_display_info(db: AsyncSession, uid: int) -> dict:
    """Fetch minimal display info for a user (avatar, real_name)."""
    result = await db.execute(
        select(SysUser.user_id, SysUser.real_name, SysUser.avatar).where(
            SysUser.user_id == uid
        )
    )
    row = result.one_or_none()
    if row is None:
        return {"user_id": uid, "real_name": None, "avatar": None}
    return {"user_id": row.user_id, "real_name": row.real_name, "avatar": row.avatar}


# ------------------------------------------------------------------
# POST /conversation/create  — create conversation between two users
# ------------------------------------------------------------------
@router.post("/conversation/create")
async def create_conversation(
    dto: ConversationCreateDTO,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Create a conversation between two users (or return existing one)."""
    user1_id = dto.user1_id
    user2_id = dto.user2_id

    if user1_id == user2_id:
        return error("Cannot create conversation with yourself")

    # Check for existing conversation (either direction)
    result = await db.execute(
        select(Conversation).where(
            or_(
                and_(
                    Conversation.user1_id == str(user1_id),
                    Conversation.user2_id == str(user2_id),
                ),
                and_(
                    Conversation.user1_id == str(user2_id),
                    Conversation.user2_id == str(user1_id),
                ),
            )
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        return ok(
            data={
                "conversation_id": existing.id,
                "create_time": existing.create_time.isoformat() if existing.create_time else None,
            },
            message="Conversation already exists",
        )

    conversation = Conversation(
        user1_id=str(user1_id),
        user2_id=str(user2_id),
        create_time=datetime.utcnow(),
        update_time=datetime.utcnow(),
    )
    db.add(conversation)
    await db.flush()

    return ok(
        data={
            "conversation_id": conversation.id,
            "create_time": conversation.create_time.isoformat() if conversation.create_time else None,
        },
        message="Conversation created successfully",
    )


# ------------------------------------------------------------------
# GET /conversation/list  — get user's conversations
# ------------------------------------------------------------------
@router.get("/conversation/list")
async def conversation_list(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Get all conversations where the current user is user1 or user2."""
    user_id = _get_user_id(user)

    result = await db.execute(
        select(Conversation).where(
            or_(
                Conversation.user1_id == str(user_id),
                Conversation.user2_id == str(user_id),
            )
        ).order_by(Conversation.update_time.desc())
    )
    conversations = result.scalars().all()

    items = []
    for conv in conversations:
        user1_int = int(conv.user1_id) if conv.user1_id else 0
        user2_int = int(conv.user2_id) if conv.user2_id else 0
        other_user_id = user2_int if user1_int == user_id else user1_int

        # Last message
        last_msg_result = await db.execute(
            select(Message)
            .where(Message.conversation_id == str(conv.id))
            .order_by(Message.message_id.desc())
            .limit(1)
        )
        last_msg = last_msg_result.scalar_one_or_none()

        # Unread count for this user in this conversation
        unread_result = await db.execute(
            select(func.count(Message.message_id)).where(
                Message.conversation_id == str(conv.id),
                Message.receiver_id == user_id,
                Message.is_read == 0,
            )
        )
        unread_count = unread_result.scalar() or 0

        # Get other user's info
        other_info = await _get_user_display_info(db, other_user_id)

        items.append({
            "conversation_id": conv.id,
            "other_user_id": other_user_id,
            "other_user_name": other_info["real_name"],
            "other_user_avatar": other_info["avatar"],
            "last_message": last_msg.content if last_msg else None,
            "last_message_type": last_msg.message_type if last_msg else None,
            "last_message_time": (
                last_msg.create_time.isoformat() if last_msg and last_msg.create_time else None
            ),
            "unread_count": unread_count,
            "create_time": conv.create_time.isoformat() if conv.create_time else None,
            "update_time": conv.update_time.isoformat() if conv.update_time else None,
        })

    return ok(data=items)


# ------------------------------------------------------------------
# POST /message/send  — send message in conversation
# ------------------------------------------------------------------
@router.post("/message/send")
async def send_message(
    dto: MessageSendDTO,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Send a message in a conversation."""
    sender_id = _get_user_id(user)

    # Verify conversation exists
    conv_result = await db.execute(
        select(Conversation).where(Conversation.id == dto.conversation_id)
    )
    conversation = conv_result.scalar_one_or_none()
    if conversation is None:
        return error("Conversation not found")

    # Verify sender is part of the conversation
    user1_int = int(conversation.user1_id) if conversation.user1_id else 0
    user2_int = int(conversation.user2_id) if conversation.user2_id else 0
    if sender_id not in (user1_int, user2_int):
        return error("You are not part of this conversation")

    # Create message
    message = Message(
        conversation_id=str(dto.conversation_id),
        sender_id=sender_id,
        receiver_id=dto.receiver_id,
        message_type=dto.message_type,
        content=dto.content,
        related_order_id=dto.related_order_id,
        is_read=0,
        create_time=datetime.utcnow(),
        update_time=datetime.utcnow(),
    )
    db.add(message)
    await db.flush()

    # Update conversation timestamp
    await db.execute(
        update(Conversation)
        .where(Conversation.id == dto.conversation_id)
        .values(update_time=datetime.utcnow())
    )

    return ok(
        data={
            "message_id": message.message_id,
            "conversation_id": dto.conversation_id,
            "sender_id": sender_id,
            "receiver_id": dto.receiver_id,
            "content": dto.content,
            "create_time": message.create_time.isoformat() if message.create_time else None,
        },
        message="Message sent successfully",
    )


# ------------------------------------------------------------------
# GET /messages  — get messages in conversation (paginated)
# ------------------------------------------------------------------
@router.get("/messages")
async def get_messages(
    conversation_id: int = Query(..., alias="conversationId"),
    user_id: Optional[int] = Query(None, alias="userId"),
    page_num: int = Query(1, alias="pageNum"),
    page_size: int = Query(50, alias="pageSize"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Get messages in a conversation, ordered by time ascending (oldest first)."""
    offset = (page_num - 1) * page_size

    base = select(Message).where(Message.conversation_id == str(conversation_id))

    # Count total
    count_result = await db.execute(
        select(func.count(Message.message_id)).where(
            Message.conversation_id == str(conversation_id)
        )
    )
    total = count_result.scalar() or 0

    # Fetch page
    result = await db.execute(
        base.order_by(Message.create_time.asc())
        .offset(offset)
        .limit(page_size)
    )
    messages = result.scalars().all()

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

    return ok(data={
        "items": items,
        "total": total,
        "page_num": page_num,
        "page_size": page_size,
    })


# ------------------------------------------------------------------
# POST /messages/read  — mark messages as read
# ------------------------------------------------------------------
@router.post("/messages/read")
async def mark_messages_read(
    conversation_id: int = Query(..., alias="conversationId"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Mark all unread messages in a conversation as read for the current user."""
    user_id = _get_user_id(user)

    await db.execute(
        update(Message).where(
            Message.conversation_id == str(conversation_id),
            Message.receiver_id == user_id,
            Message.is_read == 0,
        ).values(is_read=1, update_time=datetime.utcnow())
    )

    return ok(message="Messages marked as read")


# ------------------------------------------------------------------
# GET /unread/count  — count unread messages for user
# ------------------------------------------------------------------
@router.get("/unread/count")
async def unread_count(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Count total unread messages for the current user across all conversations."""
    user_id = _get_user_id(user)

    result = await db.execute(
        select(func.count(Message.message_id)).where(
            Message.receiver_id == user_id,
            Message.is_read == 0,
        )
    )
    count = result.scalar() or 0

    return ok(data={"unread_count": count})


# ------------------------------------------------------------------
# POST /conversation/delete  — delete conversation
# ------------------------------------------------------------------
@router.post("/conversation/delete")
async def delete_conversation(
    conversation_id: int = Query(..., alias="conversationId"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """Delete a conversation and all its messages (hard delete)."""
    user_id = _get_user_id(user)

    # Verify conversation exists and user is part of it
    conv_result = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id)
    )
    conversation = conv_result.scalar_one_or_none()
    if conversation is None:
        return error("Conversation not found")

    user1_int = int(conversation.user1_id) if conversation.user1_id else 0
    user2_int = int(conversation.user2_id) if conversation.user2_id else 0
    if user_id not in (user1_int, user2_int):
        return error("You are not part of this conversation")

    # Delete all messages first
    await db.execute(
        sa_delete(Message).where(Message.conversation_id == str(conversation_id))
    )

    # Delete the conversation
    await db.execute(
        sa_delete(Conversation).where(Conversation.id == conversation_id)
    )

    return ok(message="Conversation deleted successfully")


# ------------------------------------------------------------------
# POST /image/upload  — upload chat image
# ------------------------------------------------------------------
@router.post("/image/upload")
async def upload_chat_image(
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
):
    """Upload a chat image (placeholder — OSS integration pending)."""
    url = f"/upload/chat/{file.filename}"
    return ok(data={"url": url, "filename": file.filename}, message="Upload successful")
