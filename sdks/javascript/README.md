# TVNID JavaScript and TypeScript SDK

Copyright 2026 Nurdin Kaparov. Licensed under Apache-2.0; see LICENSE.
This license covers this HTTP client only, not the proprietary TVNID engine.

## Installation

This package is prepared for distribution, **not published on npm**.
From a checked-out copy of the official public repository:

```sh
npm install ./sdks/javascript
```

Or install a verified release tarball using its local filename.
Do not assume `npm install tvnid-client` refers to an official published package.
Requires Node.js 18+ or a modern browser with Fetch and AbortController.
JavaScript ESM and TypeScript declarations are included; no runtime dependencies.

## Usage

```js
import {TVNIDClient, TVNIDError} from "tvnid-client";

const client = new TVNIDClient({timeout: 10000});
const result = await client.generate(1);
console.log(result.ids[0].numeric_id, result.ids[0].visual_id);
```

Other methods: `convertToVisual(numeric_id)`, `convertToNumeric(visual_id)`,
`validate(value)`, `inspect(value)`, `inspectBatch(numeric_ids)`,
`specification()`, and `health()`.

All identifier operations require the hosted API at https://tvnid.dev/.
No account, registration, API key, or Authorization header is required.
Keep Numeric IDs and timestamp values as decimal strings, never JavaScript Number.

## Failures

`TVNIDError` exposes `status` and `retryAfter`; transport failures have no HTTP status.
`TVNIDResponseError` indicates invalid successful responses; invalid arguments
raise `TypeError`. Nothing is automatically retried. Respect `retryAfter` on 429.
POST limits are 60 requests/minute/client address, shared ceiling 600/minute/server process.
After a generation timeout or HTTP 503 the outcome is unknown: do not automatically
retry generation. Offline operation always fails rather than using a local fallback.
