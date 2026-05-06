"""Main client for the Ziviola Extract API."""
from __future__ import annotations

import mimetypes
from pathlib import Path
from typing import Any, BinaryIO, Optional, Union

from ._core.auth import Auth
from ._core.transport import Transport
from ._core.usage import fetch_usage
from ._core.webhooks.client import WebhooksClient
from .job import ExtractJob, ExtractJobHandle
from .models import ExtractResult


class ZiviolaExtract:
    """
    Main entry point for the Ziviola Extract API.

    Example::

        ziviola = ZiviolaExtract()  # reads ZIVIOLA_EXTRACT_API_KEY
        result = ziviola.extract("document.pdf")
        print(result.to_text())
    """

    def __init__(
        self,
        *,
        api_key: Optional[str] = None,
        access_token: Optional[str] = None,
        base_url: str = "https://api.ziviola.com",
        timeout: float = 30.0,
        debug: bool = False,
    ) -> None:
        auth = Auth.from_options(api_key=api_key, access_token=access_token, env_var="ZIVIOLA_EXTRACT_API_KEY")
        self._transport = Transport(
            auth,
            base_url=base_url,
            timeout=timeout,
            user_agent="ziviola-extract-python/0.1.0",
            debug=debug,
        )
        self.webhooks = WebhooksClient(self._transport, "extract")

    def extract(
        self,
        source: Union[str, Path, BinaryIO],
        *,
        output_format: str = "markdown",
        **_: Any,
    ) -> ExtractResult:
        """Synchronously extract content from a document."""
        if isinstance(source, (str, Path)):
            path = Path(source)
            data = path.read_bytes()
            filename = path.name
            content_type = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
        else:
            data = source.read()
            filename = getattr(source, "name", "upload")
            content_type = "application/octet-stream"

        default_filename = "output.json" if output_format == "json" else "output.md"
        files: dict[str, Any] = {
            "file": (filename, data, content_type),
            "outputFormat": (None, output_format),
        }

        response = self._transport.request("POST", "/api/v1/extract/convert", files=files, raw=True)
        return ExtractResult(response, default_filename)

    def create_job(self, **options: Any) -> ExtractJob:
        """Create a new async extraction job."""
        resp = self._transport.request("POST", "/api/v1/extract/jobs", json_body=options or None)
        job_id = str(resp.get("id") or resp.get("jobId") or "")
        return ExtractJob(self._transport, job_id)

    def job(self, job_id: str) -> ExtractJobHandle:
        """Get a handle to an existing job."""
        return ExtractJobHandle(self._transport, job_id)

    def usage(self) -> dict:
        """Get current API usage."""
        return fetch_usage(self._transport)
