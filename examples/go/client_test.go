// SPDX-FileCopyrightText: 2026 Nurdin Kaparov
// SPDX-License-Identifier: Apache-2.0

package main

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"testing"
)

func TestGenerateUsesHTTPAndPreservesNumericString(t *testing.T) {
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPost || r.URL.Path != "/api/v1/generate" {
			t.Errorf("unexpected request: %s %s", r.Method, r.URL.Path)
		}
		if r.Header.Get("Authorization") != "" {
			t.Error("the public API example should not send an Authorization header")
		}

		var requestBody map[string]int
		if err := json.NewDecoder(r.Body).Decode(&requestBody); err != nil {
			t.Errorf("decode request: %v", err)
		}
		if requestBody["count"] != 1 {
			t.Errorf("count = %d, want 1", requestBody["count"])
		}

		w.Header().Set("Content-Type", "application/json")
		_, _ = w.Write([]byte(`{"ids":[{"numeric_id":"28693394859722295","visual_id":"e8bb8nv6fgsu"}],"count":1,"api_version":"v1","format_version":1}`))
	}))
	defer server.Close()

	client := &Client{baseURL: server.URL + "/api/v1", httpClient: server.Client()}
	result, err := client.Generate(context.Background(), 1)
	if err != nil {
		t.Fatalf("Generate() error = %v", err)
	}
	if got, want := result.IDs[0].NumericID, "28693394859722295"; got != want {
		t.Fatalf("NumericID = %q, want %q", got, want)
	}
}
