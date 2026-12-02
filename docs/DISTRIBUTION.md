# Public SDK distribution

## Scope and license

Copyright 2026 Nurdin Kaparov.

Apache-2.0 applies to the public SDKs and integration resources explicitly
included in this repository. It does not license the separately maintained
proprietary engine, website, service infrastructure, or brand assets. Brand
assets retain their official usage terms. Existing third-party licenses and
previously granted rights are unaffected.

The private engine remains: Copyright 2026 Nurdin Kaparov. All Rights Reserved.
That designation does not revoke any previous open-source license grants.

## Build from the private workspace

The private workspace is not a public repository mirror. `public-files.json`
maps each approved public destination to a public-source file. No recursive
workspace copy, private engine import, bundled dependency, or fallback engine
is permitted.

```sh
python github-api-integration/scripts/build_public.py \
  --output "$PWD/generated-artifacts/sdk-release"
```

The builder copies the complete Apache license into each staged package,
builds a Python wheel and source distribution plus an npm tarball, then
checks the actual archive members against exact expected file sets.
Links, traversal paths, unexpected files, and nonempty staging destinations
are rejected. Check `artifact-audit.json` for file inventories and SHA-256 hashes.

For a checkout of the public repository, run `python scripts/build_public.py`
with an empty output directory outside that checkout.

## Installation status

The proposed distribution name is `tvnid-client` on PyPI and npm, and Python's
import name is `tvnid_client`. Registry lookup returned HTTP 404 for both names
on 2026-12-01. Availability is not a reservation or authorization.

These packages have not been published to PyPI or npm. Install only reviewed
local artifacts or SDK source from the official public repository until a
published version has been verified. Publishing requires an owner-authorized
registry account or namespace and a fresh availability check.

## Verification

Test the installed wheel/source distribution and extracted npm tarball, not
just source files. Verify all eight HTTP operations, decimal-string precision,
failure behavior, malformed responses, rate-limit headers, and no retry or
offline fallback. Hosted health, conversion, validation, and inspection checks
need no credentials. Generation issues real identifiers; run it intentionally.

## Historical exposure

The available public GitHub history reviewed on 2026-12-01 comprised two commits,
one branch, no tags, no releases, and no workflow download artifacts. Those
commits contained request-only HTTP examples and public documentation, not
the private engine. The reviewed repository had no forks reported by GitHub.

This does not establish that engine code was never published elsewhere,
downloaded, cached, or licensed previously. A legacy `tvnid` package or former
repository needs separate provenance verification before any claim about its
ownership or historical exposure. Never delete repositories or rewrite history
without owner approval.
