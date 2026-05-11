"""Standard API response wrapper matching the Java Result<T> pattern."""

from typing import Any, Optional
from pydantic import BaseModel


class Result(BaseModel):
    code: int = 200
    message: str = "操作成功"
    data: Optional[Any] = None


def ok(data: Any = None, message: str = "操作成功") -> dict:
    return {"code": 200, "message": message, "data": data}


def error(message: str = "操作失败", code: int = 500) -> dict:
    return {"code": code, "message": message, "data": None}
