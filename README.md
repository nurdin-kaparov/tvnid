# TVNID API Integration

Documentation and small HTTP examples for integrating with the hosted TVNID API.

This repository contains API-only client libraries and request examples. Identifier generation, conversion, validation, and inspection are performed by the hosted service; this repository does not contain those implementations.

TVNID provides one identifier in two representations: an 8-byte Numeric ID
for exact storage and indexing, and a 12-character Visual ID for interfaces,
URLs, logs, documents, and application references.
Official production website: https://tvnid.dev/.

## Official API-only SDKs

Python and JavaScript/TypeScript packages are prepared for local installation
from this public repository. They are **not published to PyPI or npm**.
The existing Go example remains available as a thin HTTP integration example.

[Download the public repository with both SDK source packages](https://github.com/nurdin-kaparov/tvnid/archive/refs/heads/main.zip).
Extract it and run the following commands from its root:

```sh
python -m pip install ./sdks/python
npm install ./sdks/javascript
```

```python
from tvnid_client import TVNIDClient

pair = TVNIDClient().generate(count=1)["ids"][0]
print(pair["numeric_id"], pair["visual_id"])
```

```js
import {TVNIDClient} from "tvnid-client";

const pair = (await new TVNIDClient().generate(1)).ids[0];
console.log(pair.numeric_id, pair.visual_id);
```

- [Python SDK instructions](sdks/python/README.md)
- [JavaScript / TypeScript SDK instructions](sdks/javascript/README.md)
- [Distribution safeguards and package status](docs/DISTRIBUTION.md)
- [Technical specifications](https://tvnid.dev/docs/specifications)
- [API documentation](https://tvnid.dev/docs)
- [AI Agent Integration](https://tvnid.dev/agent-integration)
- [MCP remote server manifest](server.json)
- [MCP integration guide](docs/MCP.md)
- [Playground](https://tvnid.dev/playground)
- [Concise AI guide](https://tvnid.dev/llms.txt)
- [Interactive API reference](https://tvnid.dev/api/reference)

Both SDKs provide generation, conversion in both directions, validation,
inspection, batch inspection, specification retrieval, and health checks.
They require the hosted API; neither package can perform proprietary ID
operations offline. They handle timeouts and errors without automatic retries.
POST limits are 60 requests/minute/client address and a shared ceiling of
600/minute/server process. Respect `Retry-After` on HTTP 429.

### Open-Source Client, Proprietary Engine

This repository provides open-source client libraries and integration resources for the TVNID public API.

The client libraries communicate with the hosted TVNID service at https://tvnid.dev/. All core identifier generation, transformation, conversion, and validation operations are performed exclusively on the server.

The proprietary TVNID engine is not included in this repository or its downloadable packages.

The Apache License, Version 2.0, applies to the public client libraries and other materials explicitly released under that license. It does not extend to the separately maintained private TVNID engine or its proprietary implementation.

## Quick start

The public API currently requires no API key or authentication:

```sh
curl -sS -X POST "https://tvnid.dev/api/v1/generate" \
  -H "Content-Type: application/json" \
  -d '{"count": 1}'
```

The response includes a `numeric_id` decimal string and a `visual_id` string in each item under `ids`. Keep `numeric_id` as a string when passing it through JSON or JavaScript; converting it to a JavaScript `Number` can lose precision.

## Examples

- [Python](examples/python/README.md)
- [TypeScript](examples/typescript/README.md)
- [Go](examples/go/README.md)

Each example sends ordinary HTTP requests to `https://tvnid.dev/api/v1`. They do not implement or infer identifier-generation logic.
Each language example is a standalone folder with its own `LICENSE`, so a
folder-level download includes the Apache-2.0 terms.

## Documentation and contract

- [Integration guide](docs/INTEGRATION.md)
- [Full product and API reference](docs/llms-full.txt)
- [OpenAPI contract snapshot](openapi.json)
- [Live OpenAPI contract](https://tvnid.dev/openapi.json)
- [AI agent integration guide](https://tvnid.dev/agent-integration/)
- [Machine-readable service description](https://tvnid.dev/spec.json)
- [Remote MCP endpoint](https://tvnid.dev/mcp) — Streamable HTTP; use an MCP client, not a browser GET.

The snapshot check runs weekly and can also be started manually in GitHub Actions.
It only reads this snapshot and the live public contract; it never updates or
publishes repository files. Run it locally with:

```sh
python scripts/check_openapi.py
```

If it reports drift, review the live public contract and update `openapi.json`
in a separate, intentional change.

## Visual ID generation behavior

Every Visual ID newly returned by `POST /api/v1/generate` begins with a lowercase alphabetic character and contains at least one digit. This is a generation guarantee; conversion results remain governed by their supported input format and conversion response.

## Brand assets

Use the official [brand guidance](https://tvnid.dev/brands/USAGE.md) before using these assets:

- [Primary logo](https://tvnid.dev/brands/logo-lockup.svg)
- [White logo](https://tvnid.dev/brands/logo-lockup-white.svg)
- [Square app icon](https://tvnid.dev/brands/solid-id-icons/icon-512.png)
- [Circular app icon](https://tvnid.dev/brands/circular-id-icons/circle-512.png)

## Tests

Run SDK and language-specific checks from a public repository checkout:

```sh
PYTHONPATH=sdks/python python -m unittest discover -s tests -p test_sdk.py -v
node --test tests/sdk.test.mjs
(cd examples/python && python -m unittest)
(cd examples/typescript && npm install && npm run typecheck)
(cd examples/go && go test ./...)
```

## Portable source bundle

To build allowlisted source staging, a Python wheel and source distribution,
and a JavaScript/TypeScript npm tarball from a public repository checkout, run:

```sh
python scripts/build_public.py --output /path/to/empty-sdk-release-directory
```

Only paths explicitly listed in `public-files.json` are staged. Each package
includes the full Apache license. The builder checks each produced archive's
actual contents and records SHA-256 hashes. See the distribution guide for
the separate private-workspace invocation and license boundaries.

## License

The client examples in this directory are licensed under the Apache License,
Version 2.0. See [LICENSE](LICENSE). This license applies to these examples
only; it does not change the licensing of the TVNID Python library or other
repository contents.

Copyright 2026 Nurdin Kaparov. The newly authored public SDKs and integration
resources explicitly released here are also licensed under Apache-2.0.
This does not license the proprietary engine or the entire TVNID platform.
Brand assets remain subject to their separate usage terms, third-party notices
must be preserved, and previously granted rights are unaffected.
