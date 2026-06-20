"""
Thin wrapper around Redis. Used to cache the shipments list, which is
read constantly by dashboards but only changes occasionally — a classic
caching win. If Redis is unreachable, we fail open (just skip caching)
so the app still works without it.
"""
import json
import logging

import redis

from app.core.config import settings

logger = logging.getLogger("tracking-service.cache")

try:
    redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True, socket_connect_timeout=2)
    redis_client.ping()
    CACHE_AVAILABLE = True
except Exception as e:
    logger.warning(f"Redis unavailable, caching disabled: {e}")
    redis_client = None
    CACHE_AVAILABLE = False

SHIPMENTS_CACHE_KEY = "cache:shipments:all"
CACHE_TTL_SECONDS = 15  # short TTL: dashboards need near-real-time data, not stale data


def get_cached_shipments() -> list | None:
    if not CACHE_AVAILABLE:
        return None
    try:
        cached = redis_client.get(SHIPMENTS_CACHE_KEY)
        return json.loads(cached) if cached else None
    except Exception as e:
        logger.warning(f"Cache read failed: {e}")
        return None


def set_cached_shipments(shipments: list) -> None:
    if not CACHE_AVAILABLE:
        return
    try:
        redis_client.set(SHIPMENTS_CACHE_KEY, json.dumps(shipments, default=str), ex=CACHE_TTL_SECONDS)
    except Exception as e:
        logger.warning(f"Cache write failed: {e}")


def invalidate_shipments_cache() -> None:
    if not CACHE_AVAILABLE:
        return
    try:
        redis_client.delete(SHIPMENTS_CACHE_KEY)
    except Exception as e:
        logger.warning(f"Cache invalidation failed: {e}")
