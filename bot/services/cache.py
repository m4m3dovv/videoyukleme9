import redis.asyncio as aioredis
import json
import logging
from typing import Optional, Any
from config import settings

logger = logging.getLogger(__name__)

_redis_client: Optional[aioredis.Redis] = None


async def get_redis() -> aioredis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis_client


async def close_redis():
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        _redis_client = None


class CacheService:
    PREFIX = "videobot:"

    @classmethod
    async def get(cls, key: str) -> Optional[Any]:
        try:
            r = await get_redis()
            val = await r.get(f"{cls.PREFIX}{key}")
            if val:
                return json.loads(val)
        except Exception as e:
            logger.warning(f"Redis GET xətası: {e}")
        return None

    @classmethod
    async def set(cls, key: str, value: Any, ttl: int = 300):
        try:
            r = await get_redis()
            await r.setex(f"{cls.PREFIX}{key}", ttl, json.dumps(value))
        except Exception as e:
            logger.warning(f"Redis SET xətası: {e}")

    @classmethod
    async def delete(cls, key: str):
        try:
            r = await get_redis()
            await r.delete(f"{cls.PREFIX}{key}")
        except Exception as e:
            logger.warning(f"Redis DELETE xətası: {e}")

    @classmethod
    async def incr(cls, key: str, ttl: int = 60) -> int:
        try:
            r = await get_redis()
            full_key = f"{cls.PREFIX}{key}"
            val = await r.incr(full_key)
            if val == 1:
                await r.expire(full_key, ttl)
            return val
        except Exception as e:
            logger.warning(f"Redis INCR xətası: {e}")
            return 0

    @classmethod
    async def get_int(cls, key: str) -> int:
        try:
            r = await get_redis()
            val = await r.get(f"{cls.PREFIX}{key}")
            return int(val) if val else 0
        except Exception:
            return 0
