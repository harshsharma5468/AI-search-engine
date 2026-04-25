import json
from functools import lru_cache

import redis

from app.core.config import get_settings

settings = get_settings()


@lru_cache
def get_redis_client() -> redis.Redis:
    return redis.Redis.from_url(settings.redis_url, decode_responses=True)


def cache_get(key: str):
    try:
        value = get_redis_client().get(key)
        return json.loads(value) if value else None
    except Exception:
        return None


def cache_set(key: str, value, ttl: int = 3600):
    try:
        get_redis_client().setex(key, ttl, json.dumps(value))
    except Exception:
        return None
