"""
캐시 서비스 – Redis가 없는 환경에서는 인메모리 딕셔너리로 폴백합니다.
"""
import hashlib
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# 인메모리 폴백 캐시 (프로세스 재시작 시 초기화됨)
_memory_cache: dict = {}


def _make_key(scenario: str) -> str:
    return "creative:" + hashlib.sha256(scenario.encode()).hexdigest()


async def get_cached_result(scenario: str) -> Optional[str]:
    """캐시에서 결과 URL을 조회합니다."""
    key = _make_key(scenario)

    # Redis 시도
    try:
        import redis.asyncio as aioredis
        import os

        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        r = aioredis.from_url(redis_url, decode_responses=True)
        value = await r.get(key)
        await r.aclose()
        if value:
            logger.info(f"[Cache] Redis 캐시 히트: {key[:20]}…")
            return value
    except Exception:
        pass  # Redis 없으면 메모리 캐시 사용

    # 인메모리 폴백
    value = _memory_cache.get(key)
    if value:
        logger.info(f"[Cache] 메모리 캐시 히트: {key[:20]}…")
    return value


async def set_cache_result(scenario: str, url: str, ttl: int = 86400) -> None:
    """결과 URL을 캐시에 저장합니다 (기본 TTL: 24시간)."""
    key = _make_key(scenario)

    # Redis 시도
    try:
        import redis.asyncio as aioredis
        import os

        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        r = aioredis.from_url(redis_url, decode_responses=True)
        await r.set(key, url, ex=ttl)
        await r.aclose()
        return
    except Exception:
        pass

    # 인메모리 폴백
    _memory_cache[key] = url
    logger.info(f"[Cache] 메모리 캐시 저장: {key[:20]}…")
