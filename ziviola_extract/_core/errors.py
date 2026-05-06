"""Error hierarchy for the Ziviola SDK."""
from __future__ import annotations

from typing import Optional


class ZiviolaError(Exception):
    """Base exception for all Ziviola SDK errors."""


class ApiError(ZiviolaError):
    """HTTP API error with status code."""

    def __init__(self, message: str, status_code: int, error_code: Optional[str] = None) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.error_code = error_code


class AuthenticationError(ApiError):
    def __init__(self, message: str = "Authentication failed") -> None:
        super().__init__(message, 401, "authentication_error")


class ForbiddenError(ApiError):
    def __init__(self, message: str = "Forbidden") -> None:
        super().__init__(message, 403, "forbidden")


class NotFoundError(ApiError):
    def __init__(self, message: str = "Not found") -> None:
        super().__init__(message, 404, "not_found")


class ValidationError(ApiError):
    def __init__(self, message: str = "Validation failed", errors: Optional[dict] = None) -> None:
        super().__init__(message, 422, "validation_error")
        self.errors: dict = errors or {}


class RateLimitError(ApiError):
    def __init__(
        self,
        message: str = "Rate limit exceeded",
        *,
        limit: Optional[int] = None,
        remaining: Optional[int] = None,
        reset_at: Optional[int] = None,
    ) -> None:
        super().__init__(message, 429, "rate_limit_exceeded")
        self.limit = limit
        self.remaining = remaining
        self.reset_at = reset_at


class PayloadTooLargeError(ApiError):
    def __init__(self, message: str = "Payload too large") -> None:
        super().__init__(message, 413, "payload_too_large")


class InternalServerError(ApiError):
    def __init__(self, message: str = "Internal server error") -> None:
        super().__init__(message, 500, "internal_server_error")


class TimeoutError(ZiviolaError):
    """Request or job wait timed out."""


class ConnectionError(ZiviolaError):
    """Network-level connection failure."""


class JobFailedError(ZiviolaError):
    """A job reached the 'failed' terminal status."""

    def __init__(self, job_id: str, product: str, error_message: str) -> None:
        super().__init__(f"Job {job_id} failed: {error_message}")
        self.job_id = job_id
        self.product = product
        self.error_message = error_message


def build_api_error(status_code: int, message: str, data: dict) -> ApiError:
    errors = data.get("errors")
    rl_limit = data.get("rateLimit", {}).get("limit") if isinstance(data.get("rateLimit"), dict) else None
    rl_remaining = data.get("rateLimit", {}).get("remaining") if isinstance(data.get("rateLimit"), dict) else None
    rl_reset = data.get("rateLimit", {}).get("resetAt") if isinstance(data.get("rateLimit"), dict) else None

    if status_code == 401:
        return AuthenticationError(message)
    if status_code == 403:
        return ForbiddenError(message)
    if status_code == 404:
        return NotFoundError(message)
    if status_code == 413:
        return PayloadTooLargeError(message)
    if status_code in (400, 422):
        return ValidationError(message, errors or {})
    if status_code == 429:
        return RateLimitError(message, limit=rl_limit, remaining=rl_remaining, reset_at=rl_reset)
    if status_code >= 500:
        return InternalServerError(message)
    return ApiError(message, status_code)
