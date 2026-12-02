# SPDX-FileCopyrightText: 2026 Nurdin Kaparov
# SPDX-License-Identifier: Apache-2.0
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch
from urllib.error import URLError

from tvnid_client import TVNIDClient, TVNIDError, TVNIDResponseError

PAIR = {"numeric_id": "28693394859722295", "visual_id": "e8bb8nv6fgsu"}
INSPECT = {**PAIR, "timestamp_ns": "1790000000000000000",
           "datetime_utc": "2026-09-21T00:00:00Z", "valid": True, "format_version": 1}


class Handler(BaseHTTPRequestHandler):
    calls = []
    status = 200
    malformed = False
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        Handler.calls.append((self.path, body, self.headers.get("Authorization")))
        values = {
            "/api/v1/generate": {"ids": [PAIR], "count": 1, "api_version": "v1", "format_version": 1},
            "/api/v1/convert/to-visual": PAIR, "/api/v1/convert/to-numeric": PAIR,
            "/api/v1/inspect": INSPECT, "/api/v1/inspect/batch": {"items": [INSPECT]},
            "/api/v1/validate": {"valid": True, "message": "Valid format does not prove issuance."},
        }
        self.respond(values[self.path])
    def do_GET(self):
        Handler.calls.append((self.path, None, self.headers.get("Authorization")))
        self.respond({"status": "ok"} if self.path == "/api/healthz" else {"api_version": "v1"})
    def respond(self, value):
        self.send_response(Handler.status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Retry-After", "3")
        self.end_headers()
        self.wfile.write(b"not JSON" if Handler.malformed else json.dumps(
            {"error": "Try later"} if Handler.status != 200 else value).encode())
    def log_message(self, *args):
        pass


class ClientTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.client = TVNIDClient(f"http://127.0.0.1:{cls.server.server_port}")
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()
    def setUp(self):
        Handler.calls = []
        Handler.status = 200
        Handler.malformed = False
    def test_all_operations(self):
        self.assertEqual(self.client.generate()["ids"][0], PAIR)
        self.assertEqual(self.client.convert_to_visual(PAIR["numeric_id"]), PAIR)
        self.assertEqual(self.client.convert_to_numeric(PAIR["visual_id"]), PAIR)
        self.assertTrue(self.client.validate(PAIR["visual_id"])["valid"])
        self.assertEqual(self.client.inspect(PAIR["numeric_id"]), INSPECT)
        self.assertEqual(self.client.inspect_batch([PAIR["numeric_id"]])["items"], [INSPECT])
        self.client.specification()
        self.assertEqual(self.client.health(), {"status": "ok"})
        self.assertEqual(len(Handler.calls), 8)
        self.assertTrue(all(auth is None for _, _, auth in Handler.calls))
    def test_rate_limit_and_service_failure_no_retry(self):
        for status in (429, 503):
            Handler.calls = []
            Handler.status = status
            with self.assertRaises(TVNIDError) as caught:
                self.client.generate()
            self.assertEqual(caught.exception.status, status)
            self.assertEqual(caught.exception.retry_after, "3")
            self.assertEqual(len(Handler.calls), 1)
    def test_malformed_success(self):
        Handler.malformed = True
        with self.assertRaises(TVNIDResponseError):
            self.client.generate()
    def test_invalid_inputs_do_not_call_api(self):
        for value in (0, 1001, 1.5, True):
            with self.assertRaises(ValueError):
                self.client.generate(value)
        with self.assertRaises(ValueError):
            self.client.convert_to_visual(28693394859722295)
        self.assertEqual(Handler.calls, [])
    def test_network_timeout_and_offline_operations_have_no_fallback(self):
        for failure in (URLError("offline"), TimeoutError("timeout")):
            for action in (lambda: self.client.generate(),
                           lambda: self.client.convert_to_visual(PAIR["numeric_id"]),
                           lambda: self.client.convert_to_numeric(PAIR["visual_id"]),
                           lambda: self.client.validate(PAIR["visual_id"]),
                           lambda: self.client.inspect(PAIR["visual_id"])):
                with patch("tvnid_client.urlopen", side_effect=failure) as send:
                    with self.assertRaises(TVNIDError):
                        action()
                    self.assertEqual(send.call_count, 1)
