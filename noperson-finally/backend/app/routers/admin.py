"""管理后台控制器 — 用户审核、需求管理、设备审核、反馈处理."""

from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, update, or_
from datetime import datetime

from app.database import get_db
from app.models.models import (
    SysAdmin, SysUser, UserFlyer, UserOwner, OrderDemand, DroneDevice,
    Conversation, Message, DemandFeedback, SystemConfig, DeviceActivity,
)
from app.schemas.schemas import AuditDTO, MessageDTO, PageResult
from app.utils.response import ok, error
from app.middleware.auth import get_current_user

router = APIRouter(prefix="/admin", tags=["管理后台"])


# ====================================================================
# 农户管理
# ====================================================================

@router.get("/farmers/page")
async def farmer_page(
    page_num: int = Query(1, alias="pageNum"),
    page_size: int = Query(10, alias="pageSize"),
    keyword: str = Query(None),
    status: int = Query(None),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """分页获取农户列表 (role_type=1), optional keyword on real_name/phone."""
    offset = (page_num - 1) * page_size

    query = select(SysUser).where(SysUser.role_type == 1, SysUser.is_deleted == 0)
    count_query = select(func.count(SysUser.user_id)).where(SysUser.role_type == 1, SysUser.is_deleted == 0)

    if keyword:
        like = f"%{keyword}%"
        cond = or_(SysUser.real_name.like(like), SysUser.phone.like(like))
        query = query.where(cond)
        count_query = count_query.where(cond)
    if status is not None:
        query = query.where(SysUser.status == status)
        count_query = count_query.where(SysUser.status == status)

    result = await db.execute(query.order_by(SysUser.create_time.desc()).offset(offset).limit(page_size))
    farmers = result.scalars().all()

    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    items = [
        {
            "user_id": f.user_id,
            "real_name": f.real_name,
            "phone": f.phone,
            "avatar": f.avatar,
            "status": f.status,
            "audit_status": f.audit_status,
            "balance": float(f.balance) if f.balance else 0,
            "address": f.address,
            "planting_type": f.planting_type,
            "create_time": f.create_time.isoformat() if f.create_time else None,
        }
        for f in farmers
    ]

    return ok(data=PageResult(items=items, total=total, page_num=page_num, page_size=page_size).model_dump())


# ====================================================================
# 飞手管理
# ====================================================================

@router.get("/flyers/page")
async def flyer_page(
    page_num: int = Query(1, alias="pageNum"),
    page_size: int = Query(10, alias="pageSize"),
    keyword: str = Query(None),
    skill_level: str = Query(None, alias="skillLevel"),
    audit_status: int = Query(None, alias="auditStatus"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """分页获取飞手列表, joins SysUser for user info."""
    offset = (page_num - 1) * page_size

    # Build base query joining UserFlyer with SysUser
    query = (
        select(UserFlyer, SysUser)
        .join(SysUser, UserFlyer.user_id == SysUser.user_id)
        .where(UserFlyer.is_deleted == 0)
    )
    count_query = select(func.count(UserFlyer.flyer_id)).where(UserFlyer.is_deleted == 0)

    if keyword:
        like = f"%{keyword}%"
        cond = or_(
            SysUser.real_name.like(like),
            SysUser.phone.like(like),
            UserFlyer.license_no.like(like),
        )
        query = query.where(cond)
        count_query = count_query.where(
            or_(
                SysUser.real_name.like(like),
                SysUser.phone.like(like),
                UserFlyer.license_no.like(like),
            )
        )
    if skill_level:
        query = query.where(UserFlyer.skill_level == skill_level)
        count_query = count_query.where(UserFlyer.skill_level == skill_level)
    if audit_status is not None:
        query = query.where(UserFlyer.audit_status == audit_status)
        count_query = count_query.where(UserFlyer.audit_status == audit_status)

    result = await db.execute(
        query.order_by(UserFlyer.create_time.desc()).offset(offset).limit(page_size)
    )
    rows = result.all()

    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    items = [
        {
            "flyer_id": flyer.flyer_id,
            "user_id": flyer.user_id,
            "real_name": sys_user.real_name,
            "phone": sys_user.phone,
            "avatar": flyer.avatar or sys_user.avatar,
            "license_type": flyer.license_type,
            "license_no": flyer.license_no,
            "skill_level": flyer.skill_level,
            "audit_status": flyer.audit_status,
            "credit_score": flyer.credit_score,
            "reputation": float(flyer.reputation) if flyer.reputation else None,
            "completed_orders": flyer.completed_orders,
            "star_level": flyer.star_level,
            "location": flyer.location,
            "experience": flyer.experience,
            "create_time": flyer.create_time.isoformat() if flyer.create_time else None,
        }
        for flyer, sys_user in rows
    ]

    return ok(data=PageResult(items=items, total=total, page_num=page_num, page_size=page_size).model_dump())


@router.post("/flyers/audit")
async def audit_flyer(
    dto: AuditDTO,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """审核飞手资质 — updates both UserFlyer.audit_status and SysUser.audit_status."""
    flyer_id = dto.id
    if not flyer_id:
        return error("缺少飞手ID")

    result = await db.execute(select(UserFlyer).where(UserFlyer.flyer_id == flyer_id))
    flyer = result.scalar_one_or_none()
    if flyer is None:
        return error("飞手不存在")

    audit_status = dto.audit_status  # 1=通过, 2=拒绝
    now = datetime.utcnow()

    # Update UserFlyer audit fields
    await db.execute(
        update(UserFlyer).where(UserFlyer.flyer_id == flyer_id).values(
            audit_status=audit_status,
            audit_time=now,
            audit_result="通过" if audit_status == 1 else "拒绝",
            audit_remark=dto.reject_reason,
        )
    )

    # Also update SysUser.audit_status to keep in sync
    await db.execute(
        update(SysUser).where(SysUser.user_id == flyer.user_id).values(
            audit_status=audit_status,
        )
    )

    await db.commit()
    return ok(message="审核完成")


# ====================================================================
# 机主管理
# ====================================================================

@router.get("/owners/page")
async def owner_page(
    page_num: int = Query(1, alias="pageNum"),
    page_size: int = Query(10, alias="pageSize"),
    keyword: str = Query(None),
    area: str = Query(None),
    audit_status: int = Query(None, alias="auditStatus"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """分页获取机主列表, joins SysUser for user info."""
    offset = (page_num - 1) * page_size

    query = (
        select(UserOwner, SysUser)
        .join(SysUser, UserOwner.user_id == SysUser.user_id)
        .where(UserOwner.is_deleted == 0)
    )
    count_query = select(func.count(UserOwner.id)).where(UserOwner.is_deleted == 0)

    if keyword:
        like = f"%{keyword}%"
        cond = or_(
            UserOwner.real_name.like(like),
            SysUser.phone.like(like),
            UserOwner.license_number.like(like),
        )
        query = query.where(cond)
        count_query = count_query.where(cond)
    if area:
        query = query.where(UserOwner.common_area.like(f"%{area}%"))
        count_query = count_query.where(UserOwner.common_area.like(f"%{area}%"))
    if audit_status is not None:
        query = query.where(UserOwner.audit_status == audit_status)
        count_query = count_query.where(UserOwner.audit_status == audit_status)

    result = await db.execute(
        query.order_by(UserOwner.create_time.desc()).offset(offset).limit(page_size)
    )
    rows = result.all()

    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    items = [
        {
            "id": owner.id,
            "user_id": owner.user_id,
            "real_name": owner.real_name or sys_user.real_name,
            "phone": sys_user.phone,
            "license_type": owner.license_type,
            "license_number": owner.license_number,
            "audit_status": owner.audit_status,
            "credit_score": owner.credit_score,
            "device_total": owner.device_total,
            "available_device_count": owner.available_device_count,
            "common_area": owner.common_area,
            "avatar": owner.avatar or sys_user.avatar,
            "create_time": owner.create_time.isoformat() if owner.create_time else None,
        }
        for owner, sys_user in rows
    ]

    return ok(data=PageResult(items=items, total=total, page_num=page_num, page_size=page_size).model_dump())


@router.post("/owners/audit")
async def audit_owner(
    dto: AuditDTO,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """审核机主资质 — updates both UserOwner.audit_status and SysUser.audit_status."""
    owner_id = dto.id
    if not owner_id:
        return error("缺少机主ID")

    result = await db.execute(select(UserOwner).where(UserOwner.id == owner_id))
    owner = result.scalar_one_or_none()
    if owner is None:
        return error("机主不存在")

    now = datetime.utcnow()

    # Update UserOwner audit fields
    await db.execute(
        update(UserOwner).where(UserOwner.id == owner_id).values(
            audit_status=dto.audit_status,
            auditor_id=user.get("user_id"),
            audit_time=now,
            reject_reason=dto.reject_reason,
        )
    )

    # Also update SysUser.audit_status to keep in sync
    await db.execute(
        update(SysUser).where(SysUser.user_id == owner.user_id).values(
            audit_status=dto.audit_status,
        )
    )

    await db.commit()
    return ok(message="审核完成")


# ====================================================================
# 需求管理
# ====================================================================

@router.get("/demands/page")
async def demand_page(
    page_num: int = Query(1, alias="pageNum"),
    page_size: int = Query(10, alias="pageSize"),
    status: int = Query(None),
    order_type: int = Query(None, alias="orderType"),
    keyword: str = Query(None),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """分页获取所有需求 with optional status/type filter."""
    offset = (page_num - 1) * page_size

    query = select(OrderDemand)
    count_query = select(func.count(OrderDemand.demand_id))

    if status is not None:
        query = query.where(OrderDemand.status == status)
        count_query = count_query.where(OrderDemand.status == status)
    if order_type is not None:
        query = query.where(OrderDemand.order_type == order_type)
        count_query = count_query.where(OrderDemand.order_type == order_type)
    if keyword:
        like = f"%{keyword}%"
        cond = OrderDemand.land_name.like(like)
        query = query.where(cond)
        count_query = count_query.where(cond)

    result = await db.execute(query.order_by(OrderDemand.create_time.desc()).offset(offset).limit(page_size))
    demands = result.scalars().all()

    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    items = [
        {
            "demand_id": d.demand_id,
            "farmer_id": d.farmer_id,
            "flyer_id": d.flyer_id,
            "order_type": d.order_type,
            "land_name": d.land_name,
            "crop_type": d.crop_type,
            "pest_type": d.pest_type,
            "land_area": d.land_area,
            "budget": float(d.budget) if d.budget else None,
            "status": d.status,
            "payment_status": d.payment_status,
            "create_time": d.create_time.isoformat() if d.create_time else None,
        }
        for d in demands
    ]

    return ok(data=PageResult(items=items, total=total, page_num=page_num, page_size=page_size).model_dump())


@router.get("/demands/{demandId}")
async def demand_detail(
    demandId: int,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取需求详情."""
    result = await db.execute(select(OrderDemand).where(OrderDemand.demand_id == demandId))
    demand = result.scalar_one_or_none()
    if demand is None:
        return error("需求不存在")

    return ok(data={
        "demand_id": demand.demand_id,
        "farmer_id": demand.farmer_id,
        "flyer_id": demand.flyer_id,
        "order_type": demand.order_type,
        "land_name": demand.land_name,
        "land_boundary": demand.land_boundary,
        "crop_type": demand.crop_type,
        "pest_type": demand.pest_type,
        "inspection_purpose": demand.inspection_purpose,
        "expected_resolution": demand.expected_resolution,
        "land_location": demand.land_location,
        "land_area": demand.land_area,
        "expected_time": demand.expected_time.isoformat() if demand.expected_time else None,
        "budget": float(demand.budget) if demand.budget else None,
        "status": demand.status,
        "payment_amount": float(demand.payment_amount) if demand.payment_amount else None,
        "payment_status": demand.payment_status,
        "create_time": demand.create_time.isoformat() if demand.create_time else None,
    })


@router.get("/demands/{demandId}/raw")
async def demand_raw(
    demandId: int,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取需求原始数据（含内部字段）."""
    result = await db.execute(select(OrderDemand).where(OrderDemand.demand_id == demandId))
    demand = result.scalar_one_or_none()
    if demand is None:
        return error("需求不存在")

    return ok(data={
        "demand_id": demand.demand_id,
        "farmer_id": demand.farmer_id,
        "flyer_id": demand.flyer_id,
        "report_id": demand.report_id,
        "device_id": demand.device_id,
        "land_id": demand.land_id,
        "order_type": demand.order_type,
        "status": demand.status,
        "payment_amount": float(demand.payment_amount) if demand.payment_amount else None,
        "payment_status": demand.payment_status,
        "payment_method": demand.payment_method,
        "payment_record_id": demand.payment_record_id,
        "accept_time": demand.accept_time.isoformat() if demand.accept_time else None,
        "start_time": demand.start_time.isoformat() if demand.start_time else None,
        "complete_time": demand.complete_time.isoformat() if demand.complete_time else None,
        "cancel_time": demand.cancel_time.isoformat() if demand.cancel_time else None,
        "cancel_reason": demand.cancel_reason,
        "create_time": demand.create_time.isoformat() if demand.create_time else None,
    })


# ====================================================================
# 设备管理
# ====================================================================

@router.get("/devices/audit/page")
async def device_audit_page(
    page_num: int = Query(1, alias="pageNum"),
    page_size: int = Query(10, alias="pageSize"),
    owner_id: int = Query(None, alias="ownerId"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """分页获取待审核设备 (status=0)."""
    offset = (page_num - 1) * page_size

    base_cond = [DroneDevice.status == 0, DroneDevice.is_deleted == 0]
    if owner_id:
        base_cond.append(DroneDevice.owner_id == owner_id)

    query = select(DroneDevice).where(*base_cond)
    count_query = select(func.count(DroneDevice.device_id)).where(*base_cond)

    result = await db.execute(query.order_by(DroneDevice.create_time.desc()).offset(offset).limit(page_size))
    devices = result.scalars().all()

    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    items = [
        {
            "device_id": d.device_id,
            "owner_id": d.owner_id,
            "model": d.model,
            "device_name": d.device_name,
            "device_no": d.device_no,
            "brand": d.brand,
            "status": d.status,
            "max_load": float(d.max_load) if d.max_load else None,
            "endurance": d.endurance,
            "picture": d.picture,
            "manufacturer": d.manufacturer,
            "rental_status": d.rental_status,
            "create_time": d.create_time.isoformat() if d.create_time else None,
        }
        for d in devices
    ]

    return ok(data=PageResult(items=items, total=total, page_num=page_num, page_size=page_size).model_dump())


@router.get("/devices/page")
async def device_page(
    page_num: int = Query(1, alias="pageNum"),
    page_size: int = Query(10, alias="pageSize"),
    keyword: str = Query(None),
    status: int = Query(None),
    owner_id: int = Query(None, alias="ownerId"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """分页获取所有设备."""
    offset = (page_num - 1) * page_size

    base_cond = [DroneDevice.is_deleted == 0]
    if owner_id:
        base_cond.append(DroneDevice.owner_id == owner_id)

    query = select(DroneDevice).where(*base_cond)
    count_query = select(func.count(DroneDevice.device_id)).where(*base_cond)

    if keyword:
        like = f"%{keyword}%"
        cond = or_(DroneDevice.device_name.like(like), DroneDevice.device_no.like(like))
        query = query.where(cond)
        count_query = count_query.where(cond)
    if status is not None:
        query = query.where(DroneDevice.status == status)
        count_query = count_query.where(DroneDevice.status == status)

    result = await db.execute(query.order_by(DroneDevice.create_time.desc()).offset(offset).limit(page_size))
    devices = result.scalars().all()

    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    items = [
        {
            "device_id": d.device_id,
            "owner_id": d.owner_id,
            "flyer_id": d.flyer_id,
            "model": d.model,
            "device_name": d.device_name,
            "device_no": d.device_no,
            "brand": d.brand,
            "status": d.status,
            "max_load": float(d.max_load) if d.max_load else None,
            "endurance": d.endurance,
            "manufacturer": d.manufacturer,
            "picture": d.picture,
            "rental_status": d.rental_status,
            "create_time": d.create_time.isoformat() if d.create_time else None,
        }
        for d in devices
    ]

    return ok(data=PageResult(items=items, total=total, page_num=page_num, page_size=page_size).model_dump())


@router.get("/devices/{deviceId}")
async def device_detail(
    deviceId: int,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取设备详情."""
    result = await db.execute(select(DroneDevice).where(DroneDevice.device_id == deviceId))
    device = result.scalar_one_or_none()
    if device is None:
        return error("设备不存在")

    return ok(data={
        "device_id": device.device_id,
        "owner_id": device.owner_id,
        "flyer_id": device.flyer_id,
        "model": device.model,
        "device_name": device.device_name,
        "device_no": device.device_no,
        "brand": device.brand,
        "status": device.status,
        "max_load": float(device.max_load) if device.max_load else None,
        "endurance": device.endurance,
        "picture": device.picture,
        "rental_status": device.rental_status,
        "manufacturer": device.manufacturer,
        "purchase_time": device.purchase_time.isoformat() if device.purchase_time else None,
        "insurance_expire_time": device.insurance_expire_time.isoformat() if device.insurance_expire_time else None,
        "working_hours": float(device.working_hours) if device.working_hours else None,
        "create_time": device.create_time.isoformat() if device.create_time else None,
    })


@router.post("/devices/{deviceId}/audit")
async def audit_device(
    deviceId: int,
    body: dict = Body(..., embed=False),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """审核设备 — auditStatus: 1=通过, 2=拒绝; rejectReason optional."""
    audit_status = body.get("auditStatus") or body.get("audit_status")
    reject_reason = body.get("rejectReason") or body.get("reject_reason")

    if audit_status is None:
        return error("缺少审核状态参数")

    result = await db.execute(select(DroneDevice).where(DroneDevice.device_id == deviceId))
    device = result.scalar_one_or_none()
    if device is None:
        return error("设备不存在")

    # 1 → approved (status=1), anything else → rejected (status=-1)
    new_status = 1 if audit_status == 1 else -1
    await db.execute(
        update(DroneDevice).where(DroneDevice.device_id == deviceId).values(
            status=new_status,
            update_time=datetime.utcnow(),
        )
    )

    # Log device activity for audit trail
    activity = DeviceActivity(
        device_id=deviceId,
        activity_type=5,  # audit type
        activity_desc=f"审核{'通过' if new_status == 1 else '拒绝'}" + (f": {reject_reason}" if reject_reason else ""),
        operator_id=user.get("user_id"),
        operator_name="管理员",
        before_status=0,
        after_status=new_status,
        create_time=datetime.utcnow(),
    )
    db.add(activity)

    await db.commit()
    return ok(message="审核完成")


# ====================================================================
# 管理员消息管理
# ====================================================================

@router.get("/messages/conversations")
async def admin_conversations(
    page_num: int = Query(1, alias="pageNum"),
    page_size: int = Query(10, alias="pageSize"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取所有会话列表."""
    offset = (page_num - 1) * page_size

    result = await db.execute(
        select(Conversation).order_by(Conversation.update_time.desc()).offset(offset).limit(page_size)
    )
    conversations = result.scalars().all()

    count_result = await db.execute(select(func.count(Conversation.id)))
    total = count_result.scalar() or 0

    items = [
        {
            "conversation_id": c.id,
            "user1_id": c.user1_id,
            "user2_id": c.user2_id,
            "create_time": c.create_time.isoformat() if c.create_time else None,
            "update_time": c.update_time.isoformat() if c.update_time else None,
        }
        for c in conversations
    ]

    return ok(data=PageResult(items=items, total=total, page_num=page_num, page_size=page_size).model_dump())


@router.get("/messages/{conversationId}")
async def admin_conversation_messages(
    conversationId: str,
    page_num: int = Query(1, alias="pageNum"),
    page_size: int = Query(20, alias="pageSize"),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取指定会话的消息."""
    offset = (page_num - 1) * page_size

    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversationId)
        .order_by(Message.create_time.desc())
        .offset(offset)
        .limit(page_size)
    )
    messages = result.scalars().all()

    count_result = await db.execute(
        select(func.count(Message.message_id)).where(Message.conversation_id == conversationId)
    )
    total = count_result.scalar() or 0

    items = [
        {
            "message_id": m.message_id,
            "conversation_id": m.conversation_id,
            "sender_id": m.sender_id,
            "receiver_id": m.receiver_id,
            "message_type": m.message_type,
            "content": m.content,
            "is_read": m.is_read,
            "create_time": m.create_time.isoformat() if m.create_time else None,
        }
        for m in messages
    ]

    return ok(data=PageResult(items=items, total=total, page_num=page_num, page_size=page_size).model_dump())


@router.post("/messages/send")
async def admin_send_message(
    dto: MessageDTO,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """管理员发送消息 (supports JSON body)."""
    admin_id = user.get("user_id")
    now = datetime.utcnow()

    # Auto-generate conversation_id if not provided
    conversation_id = dto.conversation_id
    if not conversation_id:
        # Create or find existing conversation between admin and receiver
        id_pair = sorted([str(admin_id), str(dto.receiver_id)])
        conversation_id = f"conv_{id_pair[0]}_{id_pair[1]}"

        # Ensure conversation exists
        existing = await db.execute(
            select(Conversation).where(Conversation.id == conversation_id)
        )
        if existing.scalar_one_or_none() is None:
            conv = Conversation(
                id=conversation_id,
                user1_id=str(admin_id),
                user2_id=str(dto.receiver_id),
                create_time=now,
                update_time=now,
            )
            db.add(conv)
    else:
        # Update conversation update_time
        await db.execute(
            update(Conversation)
            .where(Conversation.id == conversation_id)
            .values(update_time=now)
        )

    message = Message(
        conversation_id=conversation_id,
        sender_id=admin_id,
        receiver_id=dto.receiver_id,
        message_type=dto.message_type,
        content=dto.content,
        related_order_id=dto.related_order_id,
        create_time=now,
        update_time=now,
    )
    db.add(message)
    await db.flush()

    return ok(data={
        "message_id": message.message_id,
        "conversation_id": conversation_id,
    }, message="发送成功")


@router.put("/messages/{conversationId}/read")
async def admin_mark_read(
    conversationId: str,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """管理员标记会话消息已读."""
    await db.execute(
        update(Message).where(
            Message.conversation_id == conversationId,
            Message.is_read == 0,
        ).values(is_read=1)
    )

    return ok(message="已标记为已读")


# ====================================================================
# 反馈管理
# ====================================================================

@router.get("/feedback/list")
async def feedback_list(
    page_num: int = Query(1, alias="pageNum"),
    page_size: int = Query(10, alias="pageSize"),
    status: str = Query(None),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """分页获取反馈列表."""
    offset = (page_num - 1) * page_size

    query = select(DemandFeedback)
    count_query = select(func.count(DemandFeedback.id))

    if status:
        query = query.where(DemandFeedback.status == status)
        count_query = count_query.where(DemandFeedback.status == status)

    result = await db.execute(query.order_by(DemandFeedback.create_time.desc()).offset(offset).limit(page_size))
    feedbacks = result.scalars().all()

    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    items = [
        {
            "id": f.id,
            "demand_id": f.demand_id,
            "farmer_id": f.farmer_id,
            "farmer_name": f.farmer_name,
            "flyer_id": f.flyer_id,
            "flyer_name": f.flyer_name,
            "feedback_type": f.feedback_type,
            "feedback_content": f.feedback_content,
            "status": f.status,
            "admin_id": f.admin_id,
            "admin_name": f.admin_name,
            "audit_remark": f.audit_remark,
            "audit_time": f.audit_time.isoformat() if f.audit_time else None,
            "create_time": f.create_time.isoformat() if f.create_time else None,
        }
        for f in feedbacks
    ]

    return ok(data=PageResult(items=items, total=total, page_num=page_num, page_size=page_size).model_dump())


@router.get("/feedback/{feedbackId}")
async def feedback_detail(
    feedbackId: int,
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取反馈详情."""
    result = await db.execute(select(DemandFeedback).where(DemandFeedback.id == feedbackId))
    feedback = result.scalar_one_or_none()
    if feedback is None:
        return error("反馈不存在")

    return ok(data={
        "id": feedback.id,
        "demand_id": feedback.demand_id,
        "farmer_id": feedback.farmer_id,
        "farmer_name": feedback.farmer_name,
        "flyer_id": feedback.flyer_id,
        "flyer_name": feedback.flyer_name,
        "feedback_type": feedback.feedback_type,
        "feedback_content": feedback.feedback_content,
        "feedback_images": feedback.feedback_images,
        "status": feedback.status,
        "admin_id": feedback.admin_id,
        "admin_name": feedback.admin_name,
        "audit_remark": feedback.audit_remark,
        "audit_time": feedback.audit_time.isoformat() if feedback.audit_time else None,
        "create_time": feedback.create_time.isoformat() if feedback.create_time else None,
    })


@router.put("/feedback/{feedbackId}/approve")
async def approve_feedback(
    feedbackId: int,
    remark: str = Query(None),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """审核通过反馈."""
    result = await db.execute(select(DemandFeedback).where(DemandFeedback.id == feedbackId))
    feedback = result.scalar_one_or_none()
    if feedback is None:
        return error("反馈不存在")

    admin_id = user.get("user_id")

    # Look up admin name
    admin_result = await db.execute(select(SysAdmin).where(SysAdmin.id == admin_id))
    admin_obj = admin_result.scalar_one_or_none()
    admin_name = admin_obj.username if admin_obj else "管理员"

    await db.execute(
        update(DemandFeedback).where(DemandFeedback.id == feedbackId).values(
            status="approved",
            admin_id=admin_id,
            admin_name=admin_name,
            audit_remark=remark or "审核通过",
            audit_time=datetime.utcnow(),
        )
    )
    await db.commit()

    return ok(message="审核通过")


@router.put("/feedback/{feedbackId}/reject")
async def reject_feedback(
    feedbackId: int,
    remark: str = Query(...),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """拒绝反馈."""
    result = await db.execute(select(DemandFeedback).where(DemandFeedback.id == feedbackId))
    feedback = result.scalar_one_or_none()
    if feedback is None:
        return error("反馈不存在")

    admin_id = user.get("user_id")

    # Look up admin name
    admin_result = await db.execute(select(SysAdmin).where(SysAdmin.id == admin_id))
    admin_obj = admin_result.scalar_one_or_none()
    admin_name = admin_obj.username if admin_obj else "管理员"

    await db.execute(
        update(DemandFeedback).where(DemandFeedback.id == feedbackId).values(
            status="rejected",
            admin_id=admin_id,
            admin_name=admin_name,
            audit_remark=remark,
            audit_time=datetime.utcnow(),
        )
    )
    await db.commit()

    return ok(message="已拒绝")


# ====================================================================
# 系统配置
# ====================================================================

@router.get("/system/flyer-order-status")
async def get_system_status(
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """获取系统运行状态配置 (flyer_order_status ban switch)."""
    result = await db.execute(
        select(SystemConfig).where(SystemConfig.config_key == "flyer_order_status")
    )
    config = result.scalar_one_or_none()

    return ok(data={
        "config_key": config.config_key if config else "flyer_order_status",
        "config_value": config.config_value if config else "1",
        "config_desc": config.config_desc if config else "飞手接单开关",
    })


@router.put("/system/flyer-order-status")
async def set_system_status(
    body: dict = Body(..., embed=False),
    db: AsyncSession = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    """设置飞手接单状态开关 — accepts {"banned": true/false} or {"configValue": "0"/"1"}."""
    # Support both Java-style `banned` boolean and `configValue` string
    banned = body.get("banned")
    config_value = body.get("configValue") or body.get("config_value")

    if banned is not None:
        config_value = "0" if banned else "1"
    elif config_value is None:
        return error("缺少配置值参数")

    now = datetime.utcnow()
    result = await db.execute(
        select(SystemConfig).where(SystemConfig.config_key == "flyer_order_status")
    )
    config = result.scalar_one_or_none()

    if config:
        await db.execute(
            update(SystemConfig)
            .where(SystemConfig.config_key == "flyer_order_status")
            .values(config_value=str(config_value), update_time=now)
        )
    else:
        new_config = SystemConfig(
            config_key="flyer_order_status",
            config_value=str(config_value),
            config_desc="飞手接单开关",
            create_time=now,
            update_time=now,
        )
        db.add(new_config)

    await db.commit()
    return ok(message="设置成功")
