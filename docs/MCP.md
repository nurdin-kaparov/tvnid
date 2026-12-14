# TVNID MCP Integration

TVNID provides a remote Model Context Protocol (MCP) server for agent
environments that support Streamable HTTP.

## Connection

- Endpoint: `https://tvnid.dev/mcp`
- Transport: Streamable HTTP
- Authentication: none for API clients
- Registry listing identity: `io.github.nurdin-kaparov/tvnid`

Use the agent runtime's remote MCP server setup and provide the endpoint above.
The server is also described by [`server.json`](../server.json). An MCP Registry
publisher login is only needed by the repository maintainer to publish or
update the directory listing; it is not needed by clients connecting to TVNID.

## Tools

| Tool | Purpose | Input |
| --- | --- | --- |
| `generate_tvnids` | Generate paired Numeric and Visual IDs | `count`, integer from 1 to 1,000 |
| `convert_numeric_to_visual` | Convert a Numeric ID to a Visual ID | `numeric_id`, exact decimal string |
| `convert_visual_to_numeric` | Convert a Visual ID to a Numeric ID | `visual_id` |
| `validate_tvnid` | Check format and supported range; not issuance | `value` |
| `inspect_tvnid` | Request timestamp information for one identifier | `value` |
| `inspect_numeric_ids_batch` | Inspect Numeric IDs in request order | `numeric_ids` |

Input and output schemas follow the existing public API contract. Generation
returns the same object as `POST /api/v1/generate`, including an `ids` array,
`count`, `api_version`, and `format_version`. Conversion, validation, and
inspection return the corresponding API response object. Numeric IDs remain
decimal strings; clients must not convert them to JavaScript `Number`.

## Response handling

Successful MCP tool results include the API response in `structuredContent`
and as JSON text in the text content block. This preserves the response fields
and exact Numeric ID strings for clients that consume either representation.

An operation failure sets `isError: true`. The text content contains a JSON
error object. For rate limits or generation service unavailability, the object
includes `retry_after` as a string because MCP tool results do not expose the
HTTP `Retry-After` header directly.

The API allows 60 POST operations per minute per client address and a shared
ceiling of 600 per minute per server process. Respect `retry_after`. Do not
automatically repeat a generation call after a timeout, an unknown result, or
a service error; a new call may allocate a different batch.

## Implementation boundary

The MCP server exposes the hosted TVNID API operations. It does not contain
identifier-generation or conversion algorithms, and it does not disclose their
implementation. Agents should call the hosted service rather than recreate
those operations locally.
