"""认证控制器 — 登录、注册、发送验证码."""

import random
import re

from fastapi import APIRouter, Depends
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models.models import SysUser, SysAdmin, UserFlyer, UserOwner
from app.schemas.schemas import LoginDTO, RegisterDTO, LoginResponseVO
from app.utils.response import ok, error
from app.utils.jwt_util import create_token
from app.utils.redis_util import get_redis

router = APIRouter(tags=["认证"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

ROLE_MAP = {"farmer": 1, "flyer": 2, "owner": 3}
ROLE_NAME_MAP = {1: "农户", 2: "飞手", 3: "机主"}
ROLE_CODE_MAP = {1: "farmer", 2: "flyer", 3: "owner"}


def _verify_password(plain: str, hashed: str) -> bool:
    """Verify password — supports both BCrypt and plain text (for initial data)."""
    if hashed.startswith("$2a$") or hashed.startswith("$2b$"):
        return pwd_context.verify(plain, hashed)
    return plain == hashed


def _hash_password(plain: str) -> str:
    return pwd_context.hash(plain)


def _audit_status_desc(status: int) -> str:
    return {0: "待审核", 1: "已通过", 2: "已拒绝"}.get(status, "未知状态")


# ------------------------------------------------------------------
# 发送验证码
# ------------------------------------------------------------------
@router.post("/auth/send-code")
@router.post("/api/auth/send-code")
async def send_code(phone: str, role: str, db: AsyncSession = Depends(get_db)):
    """发送登录验证码到手机 (模拟: 打印到控制台 + 存 Redis)."""
    if role == "admin":
        return error("管理员不支持验证码登录")

    if not re.match(r"^1[3-9]\d{9}$", phone):
        return error("手机号格式不正确")

    # 查用户
    result = await db.execute(
        select(SysUser).where(SysUser.phone == phone, SysUser.is_deleted == 0)
    )
    user = result.scalar_one_or_none()
    if user is None:
        return error("用户不存在")

    expected_role = ROLE_MAP.get(role)
    if expected_role is None or expected_role != user.role_type:
        return error("用户角色不匹配")

    # 生成 6 位验证码
    code = "".join(str(random.randint(0, 9)) for _ in range(6))

    # 存 Redis, 60 秒过期
    redis = await get_redis()
    redis_key = f"{role}Id:{user.user_id}:code"
    await redis.setex(redis_key, 60, code)

    print(f"==== 验证码发送 ====\n手机号: {phone}\n验证码: {code}\nRedis Key: {redis_key}\n=================")
    return ok(message="验证码已发送")


# ------------------------------------------------------------------
# 登录
# ------------------------------------------------------------------
@router.post("/auth/login")
@router.post("/api/auth/login")
async def login(dto: LoginDTO, db: AsyncSession = Depends(get_db)):
    """多身份登录 — 管理员(用户名+密码) / 农户·飞手·机主(手机号+密码或验证码)."""

    # ---- 管理员登录 ----
    if dto.role == "admin" and dto.username:
        result = await db.execute(
            select(SysAdmin).where(SysAdmin.username == dto.username)
        )
        admin = result.scalar_one_or_none()
        if admin is None:
            return error("管理员不存在")
        if admin.status != 1:
            return error("管理员账号已禁用")
        if not dto.password:
            return error("密码不能为空")
        if not _verify_password(dto.password, admin.password):
            return error("密码错误")

        token = create_token(user_id=admin.id, role_type="admin")
        return ok(data=LoginResponseVO(
            token=token,
            user_id=admin.id,
            role_type=0,
            real_name=admin.username,
            avatar=None,
        ).model_dump())

    # ---- 普通用户登录 ----
    if not dto.phone:
        return error("请输入手机号")

    result = await db.execute(
        select(SysUser).where(SysUser.phone == dto.phone, SysUser.is_deleted == 0)
    )
    user = result.scalar_one_or_none()
    if user is None:
        return error("用户不存在")

    # 密码登录
    if dto.password:
        if not _verify_password(dto.password, user.password):
            return error("手机号或密码错误")
    # 验证码登录
    elif dto.code:
        redis = await get_redis()
        role_code = ROLE_CODE_MAP.get(user.role_type, "farmer")
        redis_key = f"{role_code}Id:{user.user_id}:code"
        stored_code = await redis.get(redis_key)
        if stored_code is None:
            return error("验证码已过期或不存在")
        if dto.code != stored_code:
            return error("验证码错误")
        await redis.delete(redis_key)
    else:
        return error("请提供密码或验证码")

    # 审核状态校验 (农户不需要)
    if user.role_type in (2, 3):
        if user.audit_status == 2:
            return error("您的资质审核未通过，无法登录")
        # 待审核允许登录 (和 Java 行为一致)

    # 更新最后登录时间
    from datetime import datetime
    user.last_login_time = datetime.now()

    token = create_token(user_id=user.user_id, role_type=user.role_type)
    return ok(data=LoginResponseVO(
        token=token,
        user_id=user.user_id,
        role_type=user.role_type,
        real_name=user.real_name,
        avatar=user.avatar,
    ).model_dump())


# ------------------------------------------------------------------
# 注册
# ------------------------------------------------------------------
@router.post("/auth/register")
@router.post("/api/auth/register")
async def register(dto: RegisterDTO, db: AsyncSession = Depends(get_db)):
    """支持农户、飞手、机主三种角色注册."""
    # 检查手机号
    result = await db.execute(select(SysUser).where(SysUser.phone == dto.phone))
    if result.scalar_one_or_none():
        return error("该手机号已注册")

    role_type = ROLE_MAP.get(dto.role)
    if role_type is None:
        return error("无效的角色类型")

    new_user = SysUser(
        phone=dto.phone,
        username=dto.phone,
        password=_hash_password(dto.password),
        real_name=dto.real_name,
        role_type=role_type,
        status=1,
        is_deleted=0,
        audit_status=1 if role_type == 1 else 0,  # 农户直接通过
        balance=0,
    )
    db.add(new_user)
    await db.flush()  # get user_id

    # 为飞手/机主创建角色表记录
    if role_type == 2:
        db.add(UserFlyer(user_id=new_user.user_id, audit_status=0, is_deleted=0))
    elif role_type == 3:
        db.add(UserOwner(user_id=new_user.user_id, audit_status=0, is_deleted=0))

    return ok(message="注册成功，请登录")
