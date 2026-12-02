import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import check_openapi


class OpenApiSnapshotCheckTests(unittest.TestCase):
    def test_current_snapshot_matches_live_public_contract(self):
        with patch.object(check_openapi, "load_live_contract", return_value=check_openapi.load_snapshot()):
            output = io.StringIO()
            with redirect_stdout(output):
                result = check_openapi.main()

        self.assertEqual(result, 0)
        self.assertIn("matches the live public contract", output.getvalue())

    def test_drift_is_reported_without_changing_the_snapshot(self):
        snapshot_path = Path(check_openapi.SNAPSHOT_PATH)
        before = snapshot_path.read_bytes()
        changed_contract = {"openapi": "3.1.0", "info": {"version": "changed"}}
        with (
            patch.object(check_openapi, "load_snapshot", return_value={"openapi": "3.1.0"}),
            patch.object(check_openapi, "load_live_contract", return_value=changed_contract),
        ):
            error_output = io.StringIO()
            with redirect_stderr(error_output):
                result = check_openapi.main()

        self.assertEqual(result, 1)
        self.assertIn("OpenAPI drift detected", error_output.getvalue())
        self.assertEqual(snapshot_path.read_bytes(), before)

    def test_malformed_snapshot_is_rejected(self):
        with patch.object(check_openapi, "load_snapshot", side_effect=json.JSONDecodeError("bad JSON", "{", 0)):
            error_output = io.StringIO()
            with redirect_stderr(error_output):
                result = check_openapi.main()

        self.assertEqual(result, 2)
        self.assertIn("Could not check", error_output.getvalue())


if __name__ == "__main__":
    unittest.main()
