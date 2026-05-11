"""Async Redis client helper."""

import redis.asyncio as aioredis

from app.config import get_settings

_client: aioredis.Redis | None = None


async def get_redis() -> aioredis.Redis:
    """Return a shared async Redis connection (created on first call)."""
    global _client
    if _client is None:
        settings = get_settings()
        _client = aioredis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            decode_responses=True,
        )
    return _client


async def close_redis() -> None:
    """Close the shared Redis connection (call on app shutdown)."""
    global _client
    if _client is not None:
        await _client.close()
        _client = None
