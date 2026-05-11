"""JWT工具控制器 — 令牌生成（测试用）."""

from fastapi import APIRouter, Depends, Query

from app.utils.response import ok, error
from app.utils.jwt_util import create_token

router = APIRouter(prefix="/api/jwt", tags=["JWT工具"])


# ------------------------------------------------------------------
# 获取JWT Token（测试用）
# ------------------------------------------------------------------
@router.get("/token")
async def get_token(
    user_id: int = Query(1, alias="userId"),
    role_type: int = Query(1, alias="roleType"),
):
    """生成一个JWT Token（仅用于测试）.
    生产环境应禁用此接口。
    """
    token = create_token(user_id=user_id, role_type=role_type)

    return ok(data={
        "token": token,
        "user_id": user_id,
        "role_type": role_type,
    })


# ------------------------------------------------------------------
# 生成Ed25519密钥对
# ------------------------------------------------------------------
@router.get("/generate-key-pair")
async def generate_key_pair():
    """生成Ed25519密钥对（用于JWT签名）."""
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        from cryptography.hazmat.primitives import serialization

        private_key = Ed25519PrivateKey.generate()
        public_key = private_key.public_key()

        private_bytes = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
        public_bytes = public_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )

        return ok(data={
            "private_key": private_bytes.decode("utf-8"),
            "public_key": public_bytes.decode("utf-8"),
        }, message="密钥对生成成功")
    except ImportError:
        return error("需要安装 cryptography 库: pip install cryptography")
    except Exception as e:
        return error(f"密钥生成失败: {str(e)}")
