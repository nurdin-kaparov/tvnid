// SPDX-FileCopyrightText: 2026 Nurdin Kaparov
// SPDX-License-Identifier: Apache-2.0
export interface IdPair {numeric_id: string; visual_id: string}
export interface GenerationResponse {
  ids: IdPair[]; count: number; api_version: string; format_version: number;
}
export interface Inspection extends IdPair {
  timestamp_ns: string; datetime_utc: string; format_version: number; valid: true;
}
export interface ValidationResponse {valid: boolean; message: string; format_version?: number}
export class TVNIDError extends Error {
  status: number | null;
  retryAfter: string | null;
}
export class TVNIDResponseError extends TVNIDError {}
export class TVNIDClient {
  constructor(options?: {origin?: string; timeout?: number});
  generate(count?: number): Promise<GenerationResponse>;
  convertToVisual(numeric_id: string): Promise<IdPair>;
  convertToNumeric(visual_id: string): Promise<IdPair>;
  validate(value: string): Promise<ValidationResponse>;
  inspect(value: string): Promise<Inspection>;
  inspectBatch(numeric_ids: string[]): Promise<{items: Inspection[]}>;
  specification(): Promise<Record<string, unknown>>;
  health(): Promise<{status: "ok"}>;
}
