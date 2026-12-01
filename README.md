# TVNID API Integration

Documentation and small HTTP examples for integrating with the hosted TVNID API.

This repository contains client-side request examples only. Identifier generation, conversion, validation, and inspection are performed by the hosted service; this repository does not contain those implementations.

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

## Documentation and contract

- [Integration guide](docs/INTEGRATION.md)
- [Full product and API reference](docs/llms-full.txt)
- [OpenAPI contract snapshot](openapi.json)
- [Live OpenAPI contract](https://tvnid.dev/openapi.json)
- [AI agent integration guide](https://tvnid.dev/agent-integration/)
- [Machine-readable service description](https://tvnid.dev/spec.json)

## Visual ID generation behavior

Every Visual ID newly returned by `POST /api/v1/generate` begins with a lowercase alphabetic character and contains at least one digit. This is a generation guarantee; conversion results remain governed by their supported input format and conversion response.

## Brand assets

Use the official [brand guidance](https://tvnid.dev/brands/USAGE.md) before using these assets:

- [Primary logo](https://tvnid.dev/brands/logo-lockup.svg)
- [White logo](https://tvnid.dev/brands/logo-lockup-white.svg)
- [Square app icon](https://tvnid.dev/brands/solid-id-icons/icon-512.png)
- [Circular app icon](https://tvnid.dev/brands/circular-id-icons/circle-512.png)

## Tests

Run the language-specific checks from the repository root:

```sh
(cd examples/python && python -m unittest)
(cd examples/typescript && npm install && npm run typecheck)
(cd examples/go && go test ./...)
```
