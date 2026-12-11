"""The Python and HTTP ingress must preserve invalid JSON as an error."""

from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

from apps.explorer.server import ExplorerHandler
from wse.records import decode_json, load


class JsonIngressTests(TestCase):
    def test_repository_file_rejects_duplicate_nested_facts(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            path.write_text('{"facts":{"evidence":"conflict","evidence":"yes"}}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate JSON member 'evidence'"):
                load(path)

    def test_literal_and_overflow_nonfinite_numbers_fail_closed(self):
        for literal in ("NaN", "Infinity", "-Infinity", "1e400"):
            with self.subTest(literal=literal):
                with self.assertRaisesRegex(ValueError, "Non-finite JSON number"):
                    decode_json('{"amount":' + literal + "}")

    def test_http_rejects_escaped_duplicate_before_assessment(self):
        handler = self.handler(
            b'{"scenarioId":"selected","overrides":{"includeBom":false,"include\\u0042om":true}}'
        )
        with patch("apps.explorer.server.run_scenario") as evaluate:
            ExplorerHandler.do_POST(handler)
            evaluate.assert_not_called()
        handler.json.assert_called_once_with(400, {"error": "Duplicate JSON member 'includeBom'"})

    def test_http_valid_unicode_input_preserved(self):
        handler = self.handler('{"scenarioId":"決策","overrides":{"includeBom":false}}'.encode("utf-8"))
        result = {"status": "review-required"}
        with patch("apps.explorer.server.run_scenario", return_value=result) as evaluate:
            ExplorerHandler.do_POST(handler)
            evaluate.assert_called_once_with("決策", {"includeBom": False})
        handler.json.assert_called_once_with(200, result)

    @staticmethod
    def handler(payload):
        return SimpleNamespace(
            path="/api/assess", headers={"Content-Length": str(len(payload))},
            rfile=BytesIO(payload), json=Mock(),
        )
