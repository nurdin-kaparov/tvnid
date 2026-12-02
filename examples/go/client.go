// SPDX-FileCopyrightText: 2026 Nurdin Kaparov
// SPDX-License-Identifier: Apache-2.0

package main

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strings"
	"time"
)

const APIBase = "https://tvnid.dev/api/v1"

type IDPair struct {
	NumericID string `json:"numeric_id"`
	VisualID  string `json:"visual_id"`
}

type GenerateResponse struct {
	IDs          []IDPair `json:"ids"`
	Count        int      `json:"count"`
	APIVersion   string   `json:"api_version"`
	FormatVersion int     `json:"format_version"`
}

type APIError struct {
	StatusCode int
	Message    string
	RetryAfter string
}

func (e *APIError) Error() string {
	return fmt.Sprintf("TVNID API returned HTTP %d: %s", e.StatusCode, e.Message)
}

type Client struct {
	baseURL    string
	httpClient *http.Client
}

func NewClient() *Client {
	return &Client{
		baseURL:    APIBase,
		httpClient: &http.Client{Timeout: 10 * time.Second},
	}
}

func (c *Client) post(ctx context.Context, path string, body any, result any) error {
	encoded, err := json.Marshal(body)
	if err != nil {
		return err
	}

	request, err := http.NewRequestWithContext(
		ctx,
		http.MethodPost,
		strings.TrimRight(c.baseURL, "/")+path,
		bytes.NewReader(encoded),
	)
	if err != nil {
		return err
	}
	request.Header.Set("Content-Type", "application/json")

	response, err := c.httpClient.Do(request)
	if err != nil {
		return err
	}
	defer response.Body.Close()

	if response.StatusCode < http.StatusOK || response.StatusCode >= http.StatusMultipleChoices {
		raw, _ := io.ReadAll(response.Body)
		var payload struct {
			Error string `json:"error"`
		}
		_ = json.Unmarshal(raw, &payload)
		if payload.Error == "" {
			payload.Error = string(raw)
		}
		return &APIError{
			StatusCode: response.StatusCode,
			Message:    payload.Error,
			RetryAfter: response.Header.Get("Retry-After"),
		}
	}

	return json.NewDecoder(response.Body).Decode(result)
}

func (c *Client) Generate(ctx context.Context, count int) (GenerateResponse, error) {
	var result GenerateResponse
	err := c.post(ctx, "/generate", map[string]int{"count": count}, &result)
	return result, err
}

func (c *Client) ConvertToVisual(ctx context.Context, numericID string) (IDPair, error) {
	var result IDPair
	err := c.post(ctx, "/convert/to-visual", map[string]string{"numeric_id": numericID}, &result)
	return result, err
}

func (c *Client) ConvertToNumeric(ctx context.Context, visualID string) (IDPair, error) {
	var result IDPair
	err := c.post(ctx, "/convert/to-numeric", map[string]string{"visual_id": visualID}, &result)
	return result, err
}
