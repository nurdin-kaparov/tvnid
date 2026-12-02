# SPDX-FileCopyrightText: 2026 Nurdin Kaparov
# SPDX-License-Identifier: Apache-2.0

import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from client import TVNIDClient


class FakeAPIHandler(BaseHTTPRequestHandler):
    request_path = None
    request_body = None
    authorization_header = None

    def do_POST(self) -> None:
        type(self).request_path = self.path
        length = int(self.headers.get("Content-Length", "0"))
        type(self).request_body = json.loads(self.rfile.read(length))
        type(self).authorization_header = self.headers.get("Authorization")
        response = {
            "ids": [
                {
                    "numeric_id": "28693394859722295",
                    "visual_id": "e8bb8nv6fgsu",
                }
            ],
            "count": 1,
            "api_version": "v1",
            "format_version": 1,
        }
        encoded = json.dumps(response).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format: str, *args: object) -> None:
        return


class TVNIDClientTests(unittest.TestCase):
    def test_generate_posts_json_and_preserves_numeric_string(self) -> None:
        server = HTTPServer(("127.0.0.1", 0), FakeAPIHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()

        try:
            client = TVNIDClient(f"http://127.0.0.1:{server.server_port}/api/v1")
            result = client.generate()

            self.assertEqual(FakeAPIHandler.request_path, "/api/v1/generate")
            self.assertEqual(FakeAPIHandler.request_body, {"count": 1})
            self.assertIsNone(FakeAPIHandler.authorization_header)
            self.assertEqual(result["ids"][0]["numeric_id"], "28693394859722295")
            self.assertIsInstance(result["ids"][0]["numeric_id"], str)
        finally:
            server.shutdown()
            thread.join()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
