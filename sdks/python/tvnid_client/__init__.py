# SPDX-FileCopyrightText: 2026 Nurdin Kaparov
# SPDX-License-Identifier: Apache-2.0
"""API-only TVNID client. No offline identifier operations or automatic retries."""

import json
import math
import re
import socket
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

API_ORIGIN = "https://tvnid.dev"


class TVNIDError(RuntimeError):
    """HTTP or transport failure; generation outcomes may be unknown."""

    def __init__(self, message: str, status: int | None = None,
                 retry_after: str | None = None):
        super().__init__(message)
        self.status = status
        self.retry_after = retry_after


class TVNIDResponseError(TVNIDError):
    """The server returned an unexpected successful response."""


def _text(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{name} must be a nonempty string")
    return value


def _numeric(value: Any) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+", value):
        raise ValueError("numeric_id must be a decimal string")
    return value


def _pair(value: Any) -> bool:
    return (
        isinstance(value, dict)
        and isinstance(value.get("numeric_id"), str)
        and re.fullmatch(r"[0-9]+", value["numeric_id"]) is not None
        and isinstance(value.get("visual_id"), str)
        and re.fullmatch(r"[1-9a-hjkmnp-z]{12}", value["visual_id"]) is not None
    )


def _inspection(value: Any) -> bool:
    return (
        _pair(value)
        and isinstance(value.get("timestamp_ns"), str)
        and re.fullmatch(r"[0-9]+", value["timestamp_ns"]) is not None
        and isinstance(value.get("datetime_utc"), str)
        and value.get("valid") is True
        and type(value.get("format_version")) is int
    )


class TVNIDClient:
    """Uses the official hosted origin by default; custom origins support testing."""

    def __init__(self, origin: str = API_ORIGIN, timeout: float = 10.0):
        if not isinstance(origin, str) or not origin.startswith(("https://", "http://")):
            raise ValueError("origin must be an HTTP(S) origin")
        if not isinstance(timeout, (int, float)) or not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout must be positive and finite")
        self.origin = origin.rstrip("/")
        self.timeout = timeout

    def _request(self, path: str, body: dict | None = None) -> dict:
        request = Request(
            self.origin + path,
            data=None if body is None else json.dumps(body).encode(),
            headers={"Accept": "application/json", **(
                {} if body is None else {"Content-Type": "application/json"}
            )},
            method="GET" if body is None else "POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                raw = response.read()
        except HTTPError as error:
            try:
                payload = json.loads(error.read())
                message = payload.get("error") if isinstance(payload, dict) else None
            except (ValueError, UnicodeError):
                message = None
            raise TVNIDError(
                message if isinstance(message, str) else f"HTTP {error.code}",
                error.code, error.headers.get("Retry-After"),
            ) from error
        except (URLError, TimeoutError, socket.timeout, OSError) as error:
            raise TVNIDError("TVNID network failure or timeout; request not retried") from error
        try:
            result = json.loads(raw)
        except (ValueError, UnicodeError) as error:
            raise TVNIDResponseError("TVNID returned invalid JSON") from error
        if not isinstance(result, dict):
            raise TVNIDResponseError("TVNID returned a non-object response")
        return result

    def generate(self, count: int = 1) -> dict:
        if type(count) is not int or not 1 <= count <= 1000:
            raise ValueError("count must be an integer from 1 through 1000")
        result = self._request("/api/v1/generate", {"count": count})
        ids = result.get("ids")
        if (not isinstance(ids, list) or len(ids) != count
                or result.get("count") != count
                or not isinstance(result.get("api_version"), str)
                or type(result.get("format_version")) is not int
                or not all(_pair(pair) for pair in ids)):
            raise TVNIDResponseError("TVNID returned an invalid generation response")
        return result

    def convert_to_visual(self, numeric_id: str) -> dict:
        result = self._request("/api/v1/convert/to-visual", {"numeric_id": _numeric(numeric_id)})
        if not _pair(result):
            raise TVNIDResponseError("TVNID returned an invalid ID pair")
        return result

    def convert_to_numeric(self, visual_id: str) -> dict:
        result = self._request("/api/v1/convert/to-numeric", {"visual_id": _text(visual_id, "visual_id")})
        if not _pair(result):
            raise TVNIDResponseError("TVNID returned an invalid ID pair")
        return result

    def validate(self, value: str) -> dict:
        result = self._request("/api/v1/validate", {"value": _text(value, "value")})
        if type(result.get("valid")) is not bool or not isinstance(result.get("message"), str):
            raise TVNIDResponseError("TVNID returned an invalid validation response")
        return result

    def inspect(self, value: str) -> dict:
        result = self._request("/api/v1/inspect", {"value": _text(value, "value")})
        if not _inspection(result):
            raise TVNIDResponseError("TVNID returned an invalid inspection response")
        return result

    def inspect_batch(self, numeric_ids: list[str]) -> dict:
        if not isinstance(numeric_ids, list) or not 1 <= len(numeric_ids) <= 1000:
            raise ValueError("numeric_ids must contain 1 through 1000 decimal strings")
        result = self._request("/api/v1/inspect/batch", {
            "numeric_ids": [_numeric(value) for value in numeric_ids],
        })
        items = result.get("items")
        if (not isinstance(items, list) or len(items) != len(numeric_ids)
                or not all(_inspection(item) for item in items)):
            raise TVNIDResponseError("TVNID returned an invalid inspection batch")
        return result

    def specification(self) -> dict:
        return self._request("/api/v1/spec")

    def health(self) -> dict:
        result = self._request("/api/healthz")
        if result.get("status") != "ok":
            raise TVNIDResponseError("TVNID returned an unexpected health status")
        return result
