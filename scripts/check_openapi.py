#!/usr/bin/env python3
"""Compare the checked-in public OpenAPI snapshot with the live public contract."""

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


LIVE_OPENAPI_URL = "https://tvnid.dev/openapi.json"
SNAPSHOT_PATH = Path(__file__).resolve().parent.parent / "openapi.json"


def load_snapshot(path: Path = SNAPSHOT_PATH) -> Any:
    with path.open(encoding="utf-8") as snapshot_file:
        return json.load(snapshot_file)


def load_live_contract() -> Any:
    request = urllib.request.Request(
        LIVE_OPENAPI_URL,
        headers={"Accept": "application/json"},
        method="GET",
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def main() -> int:
    try:
        snapshot = load_snapshot()
        live_contract = load_live_contract()
    except (
        OSError,
        TimeoutError,
        UnicodeError,
        json.JSONDecodeError,
        urllib.error.URLError,
    ) as error:
        print(f"Could not check the public OpenAPI contract: {error}", file=sys.stderr)
        return 2

    if snapshot == live_contract:
        print("The checked-in OpenAPI snapshot matches the live public contract.")
        return 0

    print(
        "OpenAPI drift detected: github-api-integration/openapi.json differs from "
        f"{LIVE_OPENAPI_URL}.\n"
        "Review the public contract and update the snapshot manually if appropriate.",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
