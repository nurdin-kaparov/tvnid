// SPDX-FileCopyrightText: 2026 Nurdin Kaparov
// SPDX-License-Identifier: Apache-2.0

package main

import (
	"context"
	"fmt"
	"log"
	"time"
)

func main() {
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()

	result, err := NewClient().Generate(ctx, 1)
	if err != nil {
		log.Fatal(err)
	}
	if len(result.IDs) == 0 {
		log.Fatal("the API returned no identifier pair")
	}

	pair := result.IDs[0]
	// NumericID is kept as a string to preserve its exact decimal value.
	fmt.Printf("Numeric ID: %s\n", pair.NumericID)
	fmt.Printf("Visual ID:  %s\n", pair.VisualID)
}
