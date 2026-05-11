"""JWT token creation and verification using PyJWT."""

from datetime import datetime, timedelta, timezone
from typing import Any, Union

import jwt

from app.config import get_settings


def create_token(user_id: int, role_type: Union[int, str]) -> str:
    """Create a JWT token with sub=user_id, role=role_type, and expiry.

    role_type can be an int (1=farmer, 2=flyer, 3=owner) or a string ("admin").
    """
    settings = get_settings()
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": user_id,
        "role": role_type,
        "iat": now,
        "exp": now + timedelta(minutes=settings.JWT_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def verify_token(token: str) -> dict:
    """Decode and return the JWT payload. Raises on invalid/expired tokens."""
    settings = get_settings()
    payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    return payload
