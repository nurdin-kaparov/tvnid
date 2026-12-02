// SPDX-FileCopyrightText: 2026 Nurdin Kaparov
// SPDX-License-Identifier: Apache-2.0

export const API_BASE = "https://tvnid.dev/api/v1";

export type IdPair = {
  numeric_id: string;
  visual_id: string;
};

export type GenerationResponse = {
  ids: IdPair[];
  count: number;
  api_version: string;
  format_version: number;
};

export class TVNIDError extends Error {
  constructor(
    message: string,
    public readonly status: number,
    public readonly retryAfter: string | null,
  ) {
    super(message);
    this.name = "TVNIDError";
  }
}

export class TVNIDClient {
  constructor(private readonly baseUrl = API_BASE) {}

  private async post<T>(path: string, body: unknown): Promise<T> {
    const response = await fetch(`${this.baseUrl.replace(/\/$/, "")}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const text = await response.text();
    let payload: unknown = {};
    try {
      payload = text ? JSON.parse(text) : {};
    } catch {
      payload = { message: text };
    }

    if (!response.ok) {
      const message =
        typeof payload === "object" &&
        payload !== null &&
        "error" in payload &&
        typeof payload.error === "string"
          ? payload.error
          : `TVNID request failed with HTTP ${response.status}`;
      throw new TVNIDError(
        message,
        response.status,
        response.headers.get("Retry-After"),
      );
    }
    return payload as T;
  }

  generate(count = 1): Promise<GenerationResponse> {
    return this.post<GenerationResponse>("/generate", { count });
  }

  convertToVisual(numeric_id: string): Promise<IdPair> {
    return this.post<IdPair>("/convert/to-visual", { numeric_id });
  }

  convertToNumeric(visual_id: string): Promise<IdPair> {
    return this.post<IdPair>("/convert/to-numeric", { visual_id });
  }
}
