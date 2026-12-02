# SPDX-License-Identifier: Apache-2.0
"""Small HTTP client example for the hosted TVNID API."""

# SPDX-FileCopyrightText: 2026 Nurdin Kaparov
# SPDX-License-Identifier: Apache-2.0

import json
from typing import Any
from urllib.error import HTTPError
from urllib.request import Request, urlopen


API_BASE = "https://tvnid.dev/api/v1"


class TVNIDError(RuntimeError):
    def __init__(self, status_code: int, message: str, retry_after: str | None = None):
        super().__init__(message)
        self.status_code = status_code
        self.retry_after = retry_after


class TVNIDClient:
    def __init__(self, base_url: str = API_BASE, timeout: float = 10.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _post(self, path: str, body: dict[str, Any]) -> dict[str, Any]:
        request = Request(
            f"{self.base_url}{path}",
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            raw_body = error.read().decode("utf-8", errors="replace")
            try:
                payload = json.loads(raw_body)
            except json.JSONDecodeError:
                payload = {}
            message = payload.get("error", raw_body or f"HTTP {error.code}")
            retry_after = error.headers.get("Retry-After")
            raise TVNIDError(error.code, str(message), retry_after) from error

    def generate(self, count: int = 1) -> dict[str, Any]:
        return self._post("/generate", {"count": count})

    def convert_to_visual(self, numeric_id: str) -> dict[str, Any]:
        return self._post("/convert/to-visual", {"numeric_id": numeric_id})

    def convert_to_numeric(self, visual_id: str) -> dict[str, Any]:
        return self._post("/convert/to-numeric", {"visual_id": visual_id})

    def validate(self, value: str) -> dict[str, Any]:
        return self._post("/validate", {"value": value})

    def inspect(self, value: str) -> dict[str, Any]:
        return self._post("/inspect", {"value": value})
