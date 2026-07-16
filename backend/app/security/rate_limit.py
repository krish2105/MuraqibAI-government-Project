"""Redis token-bucket rate limiter (per-user + per-IP).

Falls back to an in-process bucket when Redis is unavailable (tests / offline dev)
so the limiter always works and never crashes a request path.
"""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass

from app.config import settings

try:  # pragma: no cover - import guard
    import redis as redis_lib
except Exception:  # pragma: no cover
    redis_lib = None


@dataclass
class RateResult:
    allowed: bool
    remaining: int
    retry_after: int


class _InMemoryBucket:
    """Sliding-window counter used when Redis isn't reachable."""

    def __init__(self) -> None:
        self._hits: dict[str, list[float]] = {}
        self._lock = threading.Lock()

    def hit(self, key: str, limit: int, window: int) -> RateResult:
        now = time.time()
        with self._lock:
            hits = [t for t in self._hits.get(key, []) if now - t < window]
            if len(hits) >= limit:
                retry = int(window - (now - hits[0])) + 1
                self._hits[key] = hits
                return RateResult(False, 0, max(retry, 1))
            hits.append(now)
            self._hits[key] = hits
            return RateResult(True, limit - len(hits), 0)


class RateLimiter:
    def __init__(self) -> None:
        self._mem = _InMemoryBucket()
        self._redis = None
        if redis_lib is not None:
            try:
                self._redis = redis_lib.from_url(settings.redis_url, socket_connect_timeout=1)
                self._redis.ping()
            except Exception:
                self._redis = None

    def check(
        self,
        identifier: str,
        limit: int | None = None,
        window: int = 60,
    ) -> RateResult:
        limit = limit or settings.rate_limit_per_minute
        if self._redis is None:
            return self._mem.hit(identifier, limit, window)

        # Redis fixed-window token bucket with atomic INCR + EXPIRE.
        try:
            key = f"ratelimit:{identifier}:{int(time.time() // window)}"
            pipe = self._redis.pipeline()
            pipe.incr(key, 1)
            pipe.expire(key, window)
            count, _ = pipe.execute()
            if count > limit:
                return RateResult(False, 0, window)
            return RateResult(True, max(limit - count, 0), 0)
        except Exception:
            return self._mem.hit(identifier, limit, window)


limiter = RateLimiter()
