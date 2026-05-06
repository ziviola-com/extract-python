"""Authentication helpers."""
from __future__ import annotations

import os
from typing import Optional


class Auth:
    """Holds authentication credentials."""

    def __init__(
        self,
        *,
        api_key: Optional[str] = None,
        access_token: Optional[str] = None,
    ) -> None:
        if api_key is not None and access_token is not None:
            raise ValueError("Provide either api_key or access_token, not both.")
        if api_key is None and access_token is None:
            raise ValueError("Provide either api_key or access_token.")
        self._api_key = api_key
        self._access_token = access_token

    @classmethod
    def from_options(
        cls,
        *,
        api_key: Optional[str],
        access_token: Optional[str],
        env_var: str,
    ) -> "Auth":
        resolved_key = api_key or os.environ.get(env_var)
        return cls(
            api_key=resolved_key if resolved_key else None,
            access_token=access_token,
        )

    def get_headers(self) -> dict[str, str]:
        if self._api_key:
            return {"x-api-key": self._api_key}
        return {"Authorization": f"Bearer {self._access_token}"}
