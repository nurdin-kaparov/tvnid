# TVNID Python SDK

Copyright 2026 Nurdin Kaparov. Licensed under Apache-2.0; see LICENSE.
This license covers this HTTP client only, not the proprietary TVNID engine.

## Installation

This package is prepared for distribution, **not published on PyPI**.
From a checked-out copy of the official public repository:

```sh
python -m pip install ./sdks/python
```

Or install a verified wheel from a release using its local filename.
Do not assume `pip install tvnid-client` refers to an official published package.

## Usage

```python
from tvnid_client import TVNIDClient, TVNIDError

client = TVNIDClient(timeout=10)
result = client.generate(count=1)
pair = result["ids"][0]
print(pair["numeric_id"], pair["visual_id"])
```

Other methods: `convert_to_visual(numeric_id)`, `convert_to_numeric(visual_id)`,
`validate(value)`, `inspect(value)`, `inspect_batch(numeric_ids)`,
`specification()`, and `health()`.

All identifier operations require the hosted API at https://tvnid.dev/.
No account, registration, API key, Authorization header, local engine, or
runtime dependency is needed. Python 3.10 or newer is required.
Numeric IDs and timestamp values remain decimal strings.

## Failures

`TVNIDError` exposes `status` and `retry_after`; transport failures have no HTTP status.
`TVNIDResponseError` indicates invalid successful responses. Invalid arguments
raise `ValueError` before making a request. Nothing is automatically retried.
For HTTP 429, respect `retry_after` before making another request.
POST limits are 60 requests/minute/client address, shared ceiling 600/minute/server process.
After a generation timeout or HTTP 503 the outcome is unknown: do not automatically
retry generation. Offline operation always fails rather than using a local fallback.
