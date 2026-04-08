"""Redis cache wrapper for Kerala Public Transport API."""

import json
import logging
import os
from typing import Any, Optional

logger = logging.getLogger(__name__)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
DEFAULT_TTL = int(os.getenv("CACHE_TTL_SECONDS", "300"))


class RedisCache:
    """
    Redis-based caching wrapper with JSON serialization.

    Provides simple get/set/delete operations with automatic JSON
    serialization and configurable TTL. Falls back gracefully when
    Redis is unavailable.
    """

    def __init__(self, redis_url: str = REDIS_URL, prefix: str = "ktapi"):
        self.prefix = prefix
        self._redis = None
        self._redis_url = redis_url

    async def _get_redis(self):
        """Lazily initialize Redis connection."""
        if self._redis is None:
            try:
                import redis.asyncio as aioredis
                self._redis = aioredis.from_url(
                    self._redis_url,
                    decode_responses=True,
                    socket_connect_timeout=5,
                )
                await self._redis.ping()
                logger.info("Connected to Redis at %s", self._redis_url)
            except Exception as e:
                logger.warning("Redis unavailable: %s. Caching disabled.", e)
                self._redis = None
        return self._redis

    def _make_key(self, key: str) -> str:
        """Create a prefixed cache key."""
        return f"{self.prefix}:{key}"

    async def get(self, key: str) -> Optional[Any]:
        """
        Get a cached value by key.

        Args:
            key: Cache key.

        Returns:
            Cached value (deserialized from JSON) or None.
        """
        redis = await self._get_redis()
        if redis is None:
            return None

        try:
            value = await redis.get(self._make_key(key))
            if value is not None:
                return json.loads(value)
        except Exception as e:
            logger.error("Cache get error for key '%s': %s", key, e)

        return None

    async def set(self, key: str, value: Any, ttl: int = DEFAULT_TTL) -> bool:
        """
        Set a cached value with TTL.

        Args:
            key: Cache key.
            value: Value to cache (must be JSON-serializable).
            ttl: Time-to-live in seconds.

        Returns:
            True if cached successfully, False otherwise.
        """
        redis = await self._get_redis()
        if redis is None:
            return False

        try:
            serialized = json.dumps(value, default=str)
            await redis.set(self._make_key(key), serialized, ex=ttl)
            return True
        except Exception as e:
            logger.error("Cache set error for key '%s': %s", key, e)
            return False

    async def delete(self, key: str) -> bool:
        """Delete a cached value."""
        redis = await self._get_redis()
        if redis is None:
            return False

        try:
            await redis.delete(self._make_key(key))
            return True
        except Exception as e:
            logger.error("Cache delete error for key '%s': %s", key, e)
            return False

    async def clear_prefix(self, pattern: str = "*") -> int:
        """Clear all cached keys matching a pattern."""
        redis = await self._get_redis()
        if redis is None:
            return 0

        try:
            full_pattern = self._make_key(pattern)
            keys = []
            async for key in redis.scan_iter(match=full_pattern):
                keys.append(key)
            if keys:
                await redis.delete(*keys)
            return len(keys)
        except Exception as e:
            logger.error("Cache clear error: %s", e)
            return 0

    async def close(self):
        """Close the Redis connection."""
        if self._redis:
            await self._redis.close()
            self._redis = None


# Singleton cache instance
cache = RedisCache()
