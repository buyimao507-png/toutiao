import json
import logging
from typing import Any

import os
import redis.asyncio as redis
from urllib.parse import urlparse

from config.settings import REDIS_URL

logger = logging.getLogger(__name__)

_parsed = urlparse(REDIS_URL)
redis_client = redis.from_url(
    REDIS_URL,
    decode_responses=True,
    socket_connect_timeout=0.5,
    socket_timeout=0.5,
)

# 熔断：Redis 连续失败后短时间跳过，避免每次请求都等超时
_redis_disabled_until = 0.0


def _redis_available() -> bool:
    import time
    return time.time() >= _redis_disabled_until


def _disable_redis(seconds: float = 30.0):
    import time
    global _redis_disabled_until
    _redis_disabled_until = time.time() + seconds


async def get_cache(key: str):
    if not _redis_available():
        return None
    try:
        return await redis_client.get(key)
    except Exception as e:
        logger.warning("读取缓存失败 key=%s: %s", key, e)
        _disable_redis()
        return None


async def get_json_cache(key: str):
    if not _redis_available():
        return None
    try:
        data = await redis_client.get(key)
        if data:
            return json.loads(data)
        return None
    except Exception as e:
        logger.warning("读取JSON缓存失败 key=%s: %s", key, e)
        _disable_redis()
        return None


async def set_cache(key: str, value: Any, expire: int = 3600):
    if not _redis_available():
        return False
    try:
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False)
        await redis_client.setex(key, expire, value)
        return True
    except Exception as e:
        logger.warning("写入缓存失败 key=%s: %s", key, e)
        _disable_redis()
        return False


async def delete_cache(key: str):
    if not _redis_available():
        return False
    try:
        await redis_client.delete(key)
        return True
    except Exception as e:
        logger.warning("删除缓存失败 key=%s: %s", key, e)
        _disable_redis()
        return False


async def delete_cache_prefix(prefix: str):
    """清理指定前缀的所有缓存键（Redis 不可用时静默忽略）。"""
    if not _redis_available():
        return False
    try:
        keys = [key async for key in redis_client.scan_iter(match=f"{prefix}*")]
        if keys:
            await redis_client.delete(*keys)
        return True
    except Exception as e:
        logger.warning("批量删除缓存失败 prefix=%s: %s", prefix, e)
        _disable_redis()
        return False
