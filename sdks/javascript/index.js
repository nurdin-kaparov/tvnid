// SPDX-FileCopyrightText: 2026 Nurdin Kaparov
// SPDX-License-Identifier: Apache-2.0
// API-only HTTP client. No offline operations and no automatic retries.

export class TVNIDError extends Error {
  constructor(message, status = null, retryAfter = null, options = {}) {
    super(message, options);
    this.name = "TVNIDError";
    this.status = status;
    this.retryAfter = retryAfter;
  }
}
export class TVNIDResponseError extends TVNIDError {}

const text = (value, name) => {
  if (typeof value !== "string" || !value) throw new TypeError(`${name} must be a nonempty string`);
  return value;
};
const numeric = (value) => {
  if (typeof value !== "string" || !/^[0-9]+$/.test(value))
    throw new TypeError("numeric_id must be a decimal string");
  return value;
};
const object = (value) => value !== null && typeof value === "object" && !Array.isArray(value);
const pair = (value) => object(value) &&
  typeof value.numeric_id === "string" && /^[0-9]+$/.test(value.numeric_id) &&
  typeof value.visual_id === "string" && /^[1-9a-hjkmnp-z]{12}$/.test(value.visual_id);
const inspection = (value) => pair(value) &&
  typeof value.timestamp_ns === "string" && /^[0-9]+$/.test(value.timestamp_ns) &&
  typeof value.datetime_utc === "string" && value.valid === true &&
  Number.isInteger(value.format_version);
const checked = (value, predicate, label) => {
  if (!predicate(value)) throw new TVNIDResponseError(`TVNID returned an invalid ${label}`);
  return value;
};

export class TVNIDClient {
  constructor({origin = "https://tvnid.dev", timeout = 10000} = {}) {
    const parsed = new URL(origin);
    if (!["https:", "http:"].includes(parsed.protocol)) throw new TypeError("origin must use HTTP(S)");
    if (!Number.isFinite(timeout) || timeout <= 0) throw new TypeError("timeout must be positive and finite");
    this.origin = origin.replace(/\/+$/, "");
    this.timeout = timeout;
  }

  async request(path, body) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), this.timeout);
    try {
      let response, raw;
      try {
        response = await fetch(this.origin + path, {
          method: body === undefined ? "GET" : "POST",
          headers: {"Accept": "application/json", ...(body === undefined ? {} : {"Content-Type": "application/json"})},
          body: body === undefined ? undefined : JSON.stringify(body),
          signal: controller.signal,
        });
        raw = await response.text();
      } catch (cause) {
        throw new TVNIDError("TVNID network failure or timeout; request not retried", null, null, {cause});
      }
      let payload;
      try { payload = JSON.parse(raw); }
      catch {
        if (response.ok) throw new TVNIDResponseError("TVNID returned invalid JSON");
      }
      if (!response.ok) throw new TVNIDError(
        typeof payload?.error === "string" ? payload.error : `HTTP ${response.status}`,
        response.status, response.headers.get("Retry-After"),
      );
      return checked(payload, object, "JSON object");
    } finally { clearTimeout(timer); }
  }

  async generate(count = 1) {
    if (!Number.isInteger(count) || count < 1 || count > 1000)
      throw new TypeError("count must be an integer from 1 through 1000");
    return checked(await this.request("/api/v1/generate", {count}),
      value => Array.isArray(value.ids) && value.ids.length === count &&
        value.count === count && typeof value.api_version === "string" &&
        Number.isInteger(value.format_version) && value.ids.every(pair),
      "generation response");
  }
  async convertToVisual(numeric_id) {
    return checked(await this.request("/api/v1/convert/to-visual", {numeric_id: numeric(numeric_id)}), pair, "ID pair");
  }
  async convertToNumeric(visual_id) {
    return checked(await this.request("/api/v1/convert/to-numeric", {visual_id: text(visual_id, "visual_id")}), pair, "ID pair");
  }
  async validate(value) {
    return checked(await this.request("/api/v1/validate", {value: text(value, "value")}),
      result => typeof result.valid === "boolean" && typeof result.message === "string", "validation response");
  }
  async inspect(value) {
    return checked(await this.request("/api/v1/inspect", {value: text(value, "value")}), inspection, "inspection response");
  }
  async inspectBatch(numeric_ids) {
    if (!Array.isArray(numeric_ids) || numeric_ids.length < 1 || numeric_ids.length > 1000)
      throw new TypeError("numeric_ids must contain 1 through 1000 decimal strings");
    return checked(await this.request("/api/v1/inspect/batch", {numeric_ids: numeric_ids.map(numeric)}),
      result => Array.isArray(result.items) && result.items.length === numeric_ids.length &&
        result.items.every(inspection), "inspection batch");
  }
  specification() { return this.request("/api/v1/spec"); }
  async health() {
    return checked(await this.request("/api/healthz"), value => value.status === "ok", "health response");
  }
}
