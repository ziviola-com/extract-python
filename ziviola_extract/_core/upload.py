"""Presigned upload choreography."""
from __future__ import annotations

from typing import Optional

import httpx

from .errors import ZiviolaError
from .transport import Transport


def presigned_upload(
    transport: Transport,
    job_endpoint: str,
    input_payload: dict,
    file_bytes: bytes,
    content_type: str,
    response_field: str = "inputId",
) -> str:
    """POST to get a presigned URL, then PUT the file bytes. Returns inputId."""
    input_response = transport.request("POST", job_endpoint, json_body=input_payload)

    input_id = str(
        input_response.get(response_field)
        or input_response.get("id")
        or input_response.get("inputId")
        or ""
    )
    upload_url = str(input_response.get("uploadUrl", ""))
    required_headers = dict(input_response.get("requiredHeaders") or {})

    if not upload_url:
        raise ZiviolaError("No uploadUrl in presigned upload response.")

    _put_file(upload_url, file_bytes, content_type, required_headers)
    return input_id


def _put_file(
    url: str,
    data: bytes,
    content_type: str,
    extra_headers: dict,
    timeout: float = 120.0,
    retry: bool = True,
) -> None:
    headers = {**extra_headers, "Content-Type": content_type}
    try:
        resp = httpx.put(url, content=data, headers=headers, timeout=timeout)
        resp.raise_for_status()
    except Exception:
        if not retry:
            raise
        resp = httpx.put(url, content=data, headers=headers, timeout=timeout)
        resp.raise_for_status()
