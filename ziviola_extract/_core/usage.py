"""Usage normalization."""
from __future__ import annotations

from typing import Optional

from .transport import Transport


def fetch_usage(transport: Transport) -> dict:
    data = transport.request("GET", "/api/v1/auth/usage")
    used = int(data.get("count", data.get("used", 0)))
    limit = data.get("limit")
    limit_int = int(limit) if limit is not None else None
    remaining = (limit_int - used) if limit_int is not None else None
    return {"used": used, "limit": limit_int, "remaining": remaining}
