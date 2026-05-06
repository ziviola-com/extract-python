"""ExtractResult — holds the extracted content from a document."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, TypeVar

import httpx

T = TypeVar("T")


class ExtractResult:
    def __init__(self, response: httpx.Response, filename: str = "output.md") -> None:
        self._data = response.content
        self.content_length: int = len(self._data)
        self.content_type: str = response.headers.get("content-type", "text/markdown")

        cd = response.headers.get("content-disposition", "")
        if cd:
            import re
            m = re.search(r'filename="?([^";\s]+)"?', cd)
            self.filename: str = m.group(1) if m else filename
        else:
            self.filename = filename

    def to_text(self) -> str:
        return self._data.decode("utf-8")

    def to_json(self) -> Any:
        return json.loads(self._data)

    def to_bytes(self) -> bytes:
        return self._data

    def to_file(self, path: str | Path) -> None:
        Path(path).write_bytes(self._data)
