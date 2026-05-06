"""HTTP transport using httpx."""
from __future__ import annotations

import json
from typing import Any, Optional

import httpx

from .auth import Auth
from .errors import (
    ApiError,
    ConnectionError,
    TimeoutError,
    build_api_error,
)


class Transport:
    def __init__(
        self,
        auth: Auth,
        *,
        base_url: str = "https://api.ziviola.com",
        timeout: float = 30.0,
        user_agent: str = "ziviola-sdk-python/0.1.0",
        debug: bool = False,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._auth = auth
        self._timeout = timeout
        self._debug = debug
        self._headers = {
            "User-Agent": user_agent,
            "Accept": "application/json",
            **auth.get_headers(),
        }

    def request(
        self,
        method: str,
        path: str,
        *,
        json_body: Optional[dict] = None,
        files: Optional[dict] = None,
        data: Optional[dict] = None,
        params: Optional[dict] = None,
        raw: bool = False,
        timeout: Optional[float] = None,
    ) -> Any:
        url = f"{self._base_url}/{path.lstrip('/')}"
        req_timeout = timeout if timeout is not None else self._timeout

        try:
            response = httpx.request(
                method,
                url,
                headers=self._headers,
                json=json_body,
                files=files,
                data=data,
                params=params,
                timeout=req_timeout,
                follow_redirects=True,
            )
        except httpx.TimeoutException as exc:
            raise TimeoutError(f"Request timed out: {exc}") from exc
        except httpx.TransportError as exc:
            raise ConnectionError(f"Connection failed: {exc}") from exc

        if raw:
            return response

        if not response.is_success:
            self._raise_api_error(response)

        text = response.text
        if not text:
            return {}
        return response.json()

    def _raise_api_error(self, response: httpx.Response) -> None:
        status = response.status_code
        try:
            data = response.json()
        except Exception:
            data = {}
        message = (
            data.get("error", {}).get("message")
            or data.get("message")
            or response.reason_phrase
            or str(status)
        )
        raise build_api_error(status, str(message), data)
