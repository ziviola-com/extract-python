"""Retry with exponential back-off."""
from __future__ import annotations

import random
import time
from typing import Callable, TypeVar

from .errors import ApiError, ConnectionError

T = TypeVar("T")


def with_retry(fn: Callable[[], T], max_retries: int = 2) -> T:
    """Run fn with exponential back-off retry on transient errors."""
    attempt = 0
    while True:
        try:
            return fn()
        except Exception as exc:
            if attempt >= max_retries or not _is_retryable(exc):
                raise
            delay_ms = _compute_delay(attempt)
            time.sleep(delay_ms / 1000)
            attempt += 1


def _is_retryable(exc: Exception) -> bool:
    if isinstance(exc, ConnectionError):
        return True
    if isinstance(exc, ApiError):
        status = exc.status_code
        return status == 429 or (500 <= status <= 599 and status != 501)
    return False


def _compute_delay(attempt: int) -> float:
    """Returns delay in milliseconds."""
    base = 500
    factor = 2
    max_delay = 10000
    delay = base * (factor ** attempt)
    jitter = delay * 0.2 * random.random()
    return min(delay + jitter, max_delay)
