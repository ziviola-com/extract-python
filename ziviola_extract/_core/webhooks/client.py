"""Webhook CRUD + management client."""
from __future__ import annotations

from typing import Any

from ..transport import Transport


class WebhooksClient:
    def __init__(self, transport: Transport, product: str) -> None:
        self._transport = transport
        self._product = product

    def create(self, **options: Any) -> dict:
        return self._transport.request("POST", "/api/v1/auth/webhooks", json_body=options)

    def list(self) -> list:
        result = self._transport.request("GET", "/api/v1/auth/webhooks", params={"product": self._product})
        return result if isinstance(result, list) else result.get("webhooks", [])

    def get(self, key: str) -> dict:
        return self._transport.request("GET", f"/api/v1/auth/webhooks/{key}")

    def update(self, key: str, **options: Any) -> dict:
        return self._transport.request("PATCH", f"/api/v1/auth/webhooks/{key}", json_body=options)

    def delete(self, key: str) -> dict:
        return self._transport.request("DELETE", f"/api/v1/auth/webhooks/{key}")

    def rotate_secret(self, key: str) -> dict:
        return self._transport.request("POST", f"/api/v1/auth/webhooks/{key}/rotate-secret")

    def test(self, key: str, job_id: str) -> dict:
        return self._transport.request("POST", f"/api/v1/auth/webhooks/{key}/test", json_body={"jobId": job_id})
