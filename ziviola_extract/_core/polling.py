"""Adaptive polling scheduler."""
from __future__ import annotations

import time
from typing import Any, Callable, Optional

from .errors import JobFailedError, TimeoutError


def poll(
    fetch_status: Callable[[], dict],
    is_terminal: Callable[[dict], bool],
    *,
    poll_interval_ms: int = 1000,
    timeout_ms: Optional[int] = None,
    on_progress: Optional[Callable[[dict], None]] = None,
    job_id: str = "",
    product: str = "",
) -> dict:
    """Poll until terminal status or timeout."""
    started_at = _now_ms()
    poll_count = 0

    while True:
        status = fetch_status()
        poll_count += 1

        if on_progress is not None:
            on_progress(status)

        if is_terminal(status):
            if status.get("status") == "failed":
                error_message = status.get("errorMessage") or status.get("error") or "Job failed"
                raise JobFailedError(job_id, product, str(error_message))
            return status

        if timeout_ms is not None and (_now_ms() - started_at) >= timeout_ms:
            raise TimeoutError(f"Job {job_id} timed out after {timeout_ms} ms")

        delay = _compute_delay(poll_count, poll_interval_ms)
        time.sleep(delay / 1000)


def _now_ms() -> int:
    return int(time.time() * 1000)


def _compute_delay(poll_count: int, base_ms: int) -> int:
    if poll_count <= 5:
        delay = base_ms
    elif poll_count <= 15:
        delay = int(base_ms * 1.5)
    else:
        delay = base_ms * 2
    return min(delay, 5000)
