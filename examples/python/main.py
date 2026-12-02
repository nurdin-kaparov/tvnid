# SPDX-FileCopyrightText: 2026 Nurdin Kaparov
# SPDX-License-Identifier: Apache-2.0

from client import TVNIDClient


def main() -> None:
    client = TVNIDClient()
    result = client.generate(count=1)
    pair = result["ids"][0]

    # Keep numeric_id as the exact decimal string returned by the API.
    print(f"Numeric ID: {pair['numeric_id']}")
    print(f"Visual ID:  {pair['visual_id']}")


if __name__ == "__main__":
    main()
