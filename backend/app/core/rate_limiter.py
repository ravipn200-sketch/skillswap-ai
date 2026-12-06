import time
from collections import defaultdict, deque
from threading import Lock
from typing import Deque, Dict

from fastapi import Request, status
from app.core.exceptions import AppException


class SlidingWindowRateLimiter:
    """In-memory sliding-window rate limiter keyed by client IP and route scope."""

    def __init__(self, max_requests: int, window_seconds: int, scope: str) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.scope = scope
        self._hits: Dict[str, Deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def check(self, key: str) -> None:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            bucket = self._hits[key]
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()
            if len(bucket) >= self.max_requests:
                raise AppException(
                    message="Too many requests. Please wait a moment and try again.",
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    error_code="RATE_LIMIT_EXCEEDED",
                )
            bucket.append(now)

    def reset(self) -> None:
        """Clear all recorded hits (useful for test isolation)."""
        with self._lock:
            self._hits.clear()

    async def __call__(self, request: Request) -> None:
        client_ip = request.client.host if request.client else "unknown"
        self.check(f"{self.scope}:{client_ip}")


login_rate_limiter = SlidingWindowRateLimiter(
    max_requests=10,
    window_seconds=60,
    scope="auth_login",
)

recovery_rate_limiter = SlidingWindowRateLimiter(
    max_requests=5,
    window_seconds=60,
    scope="auth_recovery",
)

custom_skill_rate_limiter = SlidingWindowRateLimiter(
    max_requests=15,
    window_seconds=60,
    scope="custom_skill_create",
)

course_write_rate_limiter = SlidingWindowRateLimiter(
    max_requests=20,
    window_seconds=60,
    scope="course_write",
)

matching_rate_limiter = SlidingWindowRateLimiter(
    max_requests=20,
    window_seconds=60,
    scope="matching_api",
)

community_post_rate_limiter = SlidingWindowRateLimiter(
    max_requests=20,
    window_seconds=60,
    scope="community_post",
)

messaging_rate_limiter = SlidingWindowRateLimiter(
    max_requests=30,
    window_seconds=60,
    scope="private_messaging",
)

certificate_verify_rate_limiter = SlidingWindowRateLimiter(
    max_requests=30,
    window_seconds=60,
    scope="certificate_verify",
)
