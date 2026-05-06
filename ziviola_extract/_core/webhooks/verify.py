"""Webhook signature verification."""
from __future__ import annotations

import hashlib
import hmac
import time
from typing import Optional


def verify_webhook_signature(
    payload: str | bytes,
    signature: str,
    secret: str,
    tolerance: int = 300,
) -> bool:
    """
    Verify a Ziviola webhook signature.

    :param payload:    Raw request body (str or bytes).
    :param signature:  Value of the 'ziviola-signature' header, e.g. "t=<ts>,v1=<hex>".
    :param secret:     The webhook secret.
    :param tolerance:  Maximum age of the signature in seconds (default 300).
    :returns: True if valid, False otherwise.
    """
    parts: dict[str, str] = {}
    for part in signature.split(","):
        k, _, v = part.partition("=")
        parts[k] = v

    if "t" not in parts or "v1" not in parts:
        return False

    try:
        timestamp = int(parts["t"])
    except ValueError:
        return False

    if abs(time.time() - timestamp) > tolerance:
        return False

    body_bytes = payload.encode() if isinstance(payload, str) else payload
    signed_payload = f"{timestamp}.".encode() + body_bytes
    expected_hex = hmac.new(secret.encode(), signed_payload, hashlib.sha256).hexdigest()

    return hmac.compare_digest(expected_hex, parts["v1"])
