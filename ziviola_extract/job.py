"""Async extract job builder and handle."""
from __future__ import annotations

import mimetypes
from pathlib import Path
from typing import Any, Callable, Optional, Union

from ._core.polling import poll
from ._core.transport import Transport
from ._core.upload import presigned_upload


class ExtractJob:
    """Builder for an async extraction job."""

    def __init__(self, transport: Transport, job_id: str) -> None:
        self._transport = transport
        self.job_id = job_id
        self._pending: list[Callable[[], None]] = []

    def attach_file(self, source: Union[str, Path], **options: Any) -> "ExtractJob":
        def _upload() -> None:
            path = Path(source)
            data = path.read_bytes()
            filename = options.get("filename") or path.name
            content_type = options.get("content_type") or mimetypes.guess_type(str(path))[0] or "application/octet-stream"
            presigned_upload(
                self._transport,
                f"/api/v1/extract/jobs/{self.job_id}/inputs",
                {"source": "upload", "contentType": content_type, "filename": filename},
                data,
                content_type,
                response_field="id",
            )

        self._pending.append(_upload)
        return self

    def start(self) -> "ExtractJobHandle":
        for fn in self._pending:
            fn()
        self._transport.request("POST", f"/api/v1/extract/jobs/{self.job_id}/start")
        return ExtractJobHandle(self._transport, self.job_id)


class ExtractJobHandle:
    """Handle for an in-progress or completed extraction job."""

    def __init__(self, transport: Transport, job_id: str) -> None:
        self._transport = transport
        self.job_id = job_id

    def status(self) -> dict:
        return self._transport.request("GET", f"/api/v1/extract/jobs/{self.job_id}")

    def results(self) -> dict:
        return self._transport.request("GET", f"/api/v1/extract/jobs/{self.job_id}/results")

    def wait(
        self,
        *,
        timeout_ms: Optional[int] = None,
        poll_interval_ms: int = 1000,
        on_progress: Optional[Callable[[dict], None]] = None,
    ) -> dict:
        return poll(
            fetch_status=self.status,
            is_terminal=lambda s: s.get("status") in ("completed", "failed", "cancelled"),
            poll_interval_ms=poll_interval_ms,
            timeout_ms=timeout_ms,
            on_progress=on_progress,
            job_id=self.job_id,
            product="extract",
        )

    def cancel(self) -> dict:
        return self._transport.request("POST", f"/api/v1/extract/jobs/{self.job_id}/cancel")

    def delete(self) -> dict:
        return self._transport.request("DELETE", f"/api/v1/extract/jobs/{self.job_id}")
