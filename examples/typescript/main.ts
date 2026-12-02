// SPDX-FileCopyrightText: 2026 Nurdin Kaparov
// SPDX-License-Identifier: Apache-2.0

import { TVNIDClient } from "./client.js";

const client = new TVNIDClient();
const result = await client.generate(1);
const pair = result.ids[0];

if (!pair) {
  throw new Error("The API returned no identifier pair.");
}

// numeric_id remains a decimal string; do not convert it to Number.
console.log(`Numeric ID: ${pair.numeric_id}`);
console.log(`Visual ID:  ${pair.visual_id}`);
