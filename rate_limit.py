# rate_limit.py - a fifteen-line rate limiter.
import time
from fastapi import HTTPException

WINDOW_SECONDS = 60
MAX_REQUESTS = 5
_counters: dict[str, list[float]] = {}


def check_rate_limit(username: str) -> None:
    """Allow at most MAX_REQUESTS per user per minute. Raise 429 if exceeded."""
    now = time.time()
    recent = [t for t in _counters.get(username, []) if now - t < WINDOW_SECONDS]
    if len(recent) >= MAX_REQUESTS:
        raise HTTPException(status_code=429, detail="Slow down. You have exceeded the rate limit.")
    recent.append(now)
    _counters[username] = recent
