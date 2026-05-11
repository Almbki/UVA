"""FastAPI dependency for JWT authentication."""

from typing import Optional

from fastapi import Header, HTTPException

from app.utils.jwt_util import verify_token


async def get_current_user(authorization: str = Header(...)) -> dict:
    """Extract the Bearer token from the Authorization header, verify it,
    and return the decoded JWT payload.

    Raises HTTPException 401 if the token is missing, malformed, or expired.
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="无效的认证凭证")

    token = authorization[len("Bearer "):]
    try:
        payload = verify_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="认证凭证已过期或无效")

    return payload


async def get_current_user_optional(
    authorization: Optional[str] = Header(None),
) -> Optional[dict]:
    """Same as :func:`get_current_user` but returns ``None`` when no token is
    provided instead of raising an error.
    """
    if authorization is None or not authorization.startswith("Bearer "):
        return None

    token = authorization[len("Bearer "):]
    try:
        payload = verify_token(token)
    except Exception:
        return None

    return payload
