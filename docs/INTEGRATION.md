# TVNID API Integration Guide

## SDK-based and direct HTTP integration

Use direct HTTP requests from any language, or install the official
[Python SDK](../sdks/python/README.md) or
[JavaScript/TypeScript SDK](../sdks/javascript/README.md) from this repository.
The packages are not yet published to PyPI or npm. SDKs only serialize requests,
send them to the hosted API, parse responses, and report errors. They contain no
private engine, local fallback, or offline identifier operations.

## Remote MCP integration

For agent runtimes with native MCP support, connect to the Streamable HTTP
endpoint at `https://tvnid.dev/mcp`. The tools call the same hosted service as
the REST API. The server does not require an account, API key, or Authorization
header. Registry publisher authentication is separate and is only used by the
maintainer when publishing the directory listing.

See [MCP integration details](MCP.md) for tool names, response handling, limits,
and retry guidance. Clients without MCP support can use the REST API or one of
the API-only SDKs below.

## 1. Service access

The hosted API base is `https://tvnid.dev/api/v1`. Public requests currently require no account, API key, or `Authorization` header. Send JSON request bodies with `Content-Type: application/json`.

The API field name is `visual_id`; use “Visual ID” in user-facing labels.

## 2. Generate identifier pairs

Send `POST /generate` with an integer `count` from 1 through 1000:

```json
{"count": 2}
```

The response has an `ids` array with one matched pair per requested identifier:

```json
{
  "ids": [
    {
      "numeric_id": "<decimal string>",
      "visual_id": "<12-character Visual ID>"
    }
  ],
  "count": 1,
  "api_version": "v1",
  "format_version": 1
}
```

Newly generated Visual IDs begin with a lowercase alphabetic character and contain at least one digit. This guarantee applies to output from the generation endpoint.

## 3. Convert, validate, and inspect

All operations below use `POST` with a JSON body:

| Operation | Path | Example body |
| --- | --- | --- |
| Generate | `/generate` | `{"count": 1}` |
| Numeric ID to Visual ID | `/convert/to-visual` | `{"numeric_id": "28693394859722295"}` |
| Visual ID to Numeric ID | `/convert/to-numeric` | `{"visual_id": "e8bb8nv6fgsu"}` |
| Validate format | `/validate` | `{"value": "e8bb8nv6fgsu"}` |
| Inspect one ID | `/inspect` | `{"value": "28693394859722295"}` |
| Inspect Numeric IDs in a batch | `/inspect/batch` | `{"numeric_ids": ["28693394859722295"]}` |

Conversion returns the pair of representations. The example pair above is a documented conversion example, not evidence that it was issued to an application record. The generation-only character guarantee does not alter conversion results.

Validation checks format and supported range; it does not prove that an ID was generated or assigned to a record. Inspection returns both representations and public timestamp fields. Use a separate application event timestamp when the exact time of a business action matters.

## 4. Store the response

- Store `numeric_id` as its exact decimal string in JSON. In JavaScript, do not convert it to `Number`; keep it as a string, or use `BigInt` for exact integer operations.
- In a relational database, use an exact integer type such as `BIGINT` where supported, or store the complete decimal string.
- Store `visual_id` as text with room for 12 characters.
- If both representations are useful, store them together on the application record. A separate mapping table is not needed solely to relate them.
- A Visual ID is a reference, not an authentication credential. Apply the application's own access-control rules when looking up records.

## 5. Errors, limits, and retries

POST operations are limited to 60 requests per minute per client address, with a shared ceiling of 600 per minute per server process. A rate-limited response includes `Retry-After`; wait at least that long before sending another request.

Errors use an HTTP status and a JSON object with an `error` message. Correct `400` requests instead of resending them unchanged. Reduce the body after `413`. Use bounded retries for conversion and validation after `503`.

Generation has no idempotency guarantee. If a generation request times out, returns `503`, or its response is lost, the outcome is unknown. Do not automatically repeat it: a new request may return different identifiers. A `429` rejection occurs before the operation is accepted; wait for `Retry-After` before making a new request.

## 6. Discovery endpoints

- `GET https://tvnid.dev/openapi.json` — OpenAPI contract
- `GET https://tvnid.dev/spec.json` — machine-readable service description
- `GET https://tvnid.dev/api/healthz` — service health
- `GET https://tvnid.dev/llms.txt` — concise AI guide
- `GET https://tvnid.dev/llms-full.txt` — full product and API reference
- `GET https://tvnid.dev/agent-integration/` — AI agent integration guide

## 7. Logo URLs

Refer to the official [brand guidance](https://tvnid.dev/brands/USAGE.md) for usage terms and details.

- Primary logo for light backgrounds: <https://tvnid.dev/brands/logo-lockup.svg>
- White logo for dark backgrounds: <https://tvnid.dev/brands/logo-lockup-white.svg>
- Square app icon: <https://tvnid.dev/brands/solid-id-icons/icon-512.png>
- Circular app icon: <https://tvnid.dev/brands/circular-id-icons/circle-512.png>

## 8. Example pair

The following pair is used for conversion and storage examples:

```json
{
  "numeric_id": "28693394859722295",
  "visual_id": "e8bb8nv6fgsu"
}
```

Treat the pair as an example only. API responses are authoritative for each request.
