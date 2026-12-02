// SPDX-FileCopyrightText: 2026 Nurdin Kaparov
// SPDX-License-Identifier: Apache-2.0
import {test} from "node:test";
import assert from "node:assert/strict";
// Set SDK_PATH to the installed tarball package for artifact-level tests.
const {TVNIDClient, TVNIDError, TVNIDResponseError} = await import(
  process.env.SDK_PATH ?? "../sdks/javascript/index.js"
);
const pair = {numeric_id: "28693394859722295", visual_id: "e8bb8nv6fgsu"};
const inspection = {...pair, timestamp_ns: "1790000000000000000",
  datetime_utc: "2026-09-21T00:00:00Z", valid: true, format_version: 1};

test("all eight operations use HTTP without authentication and keep exact strings", async () => {
  const original = globalThis.fetch;
  const calls = [];
  globalThis.fetch = async (url, options) => {
    calls.push([url, options]);
    const path = new URL(url).pathname;
    const body = {
      "/api/v1/generate": {ids: [pair], count: 1, api_version: "v1", format_version: 1},
      "/api/v1/convert/to-visual": pair, "/api/v1/convert/to-numeric": pair,
      "/api/v1/validate": {valid: true, message: "Valid format does not prove issuance."},
      "/api/v1/inspect": inspection, "/api/v1/inspect/batch": {items: [inspection]},
      "/api/v1/spec": {api_version: "v1"}, "/api/healthz": {status: "ok"},
    }[path];
    return new Response(JSON.stringify(body));
  };
  try {
    const client = new TVNIDClient();
    assert.deepEqual((await client.generate()).ids[0], pair);
    assert.deepEqual(await client.convertToVisual(pair.numeric_id), pair);
    assert.deepEqual(await client.convertToNumeric(pair.visual_id), pair);
    assert.equal((await client.validate(pair.visual_id)).valid, true);
    assert.deepEqual(await client.inspect(pair.visual_id), inspection);
    assert.deepEqual((await client.inspectBatch([pair.numeric_id])).items, [inspection]);
    await client.specification();
    await client.health();
    assert.equal(calls.length, 8);
    assert.ok(calls.every(([url, options]) =>
      url.startsWith("https://tvnid.dev/") && !("Authorization" in options.headers)));
    assert.deepEqual(JSON.parse(calls[1][1].body), {numeric_id: pair.numeric_id});
  } finally { globalThis.fetch = original; }
});

test("HTTP errors preserve Retry-After and generation is never retried", async () => {
  const original = globalThis.fetch;
  try {
    for (const status of [400, 429, 503]) {
      let calls = 0;
      globalThis.fetch = async () => {
        calls++;
        return new Response('{"error":"Try later"}', {status, headers: {"Retry-After": "3"}});
      };
      await assert.rejects(new TVNIDClient().generate(),
        error => error instanceof TVNIDError && error.status === status && error.retryAfter === "3");
      assert.equal(calls, 1);
    }
  } finally { globalThis.fetch = original; }
});

test("bad JSON, wrong shapes, precision loss, and invalid input fail explicitly", async () => {
  const original = globalThis.fetch;
  try {
    for (const raw of ["not-json", "[]", '{"ids":[{"numeric_id":28693394859722295,"visual_id":"e8bb8nv6fgsu"}]}']) {
      globalThis.fetch = async () => new Response(raw);
      await assert.rejects(new TVNIDClient().generate(), TVNIDResponseError);
    }
    for (const count of [0, 1001, 1.5, true]) {
      await assert.rejects(new TVNIDClient().generate(count), TypeError);
    }
  } finally { globalThis.fetch = original; }
});

test("offline calls and timeouts never fall back locally", async () => {
  const original = globalThis.fetch;
  try {
    for (const action of [
      c => c.generate(), c => c.convertToVisual(pair.numeric_id),
      c => c.convertToNumeric(pair.visual_id), c => c.validate(pair.visual_id),
      c => c.inspect(pair.visual_id), c => c.inspectBatch([pair.numeric_id]),
    ]) {
      let calls = 0;
      globalThis.fetch = async () => {calls++; throw new Error("offline");};
      await assert.rejects(action(new TVNIDClient()), TVNIDError);
      assert.equal(calls, 1);
    }
    globalThis.fetch = async (_, {signal}) => new Promise((_, reject) =>
      signal.addEventListener("abort", () => reject(new Error("timeout")), {once: true}));
    await assert.rejects(new TVNIDClient({timeout: 5}).generate(), TVNIDError);
  } finally { globalThis.fetch = original; }
});
