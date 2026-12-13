"""Only application-owned bilingual recovery text can leave the loopback handler."""
from base64 import b64encode
from contextlib import closing
from http.client import HTTPConnection
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from wse.review_errors import BAD, message
from tests.scope.check_ui import workspace
from wse.records import ROOT, canonical, decode_json
from wse.scope_source import ERRORS


class LocalErrors(unittest.TestCase):
    def reject(self, root, path, payload):
        origin = root.rstrip("/")
        with closing(HTTPConnection(origin.removeprefix("http://"), timeout=10)) as client:
            client.request("POST", "/api/" + path, body=payload,
                           headers={"Content-Type": "application/json", "Origin": origin})
            response = client.getresponse()
            self.assertEqual(response.status, 400)
            return decode_json(response.read())

    def test_private_keys_never_reach_browser(self):
        with workspace() as root:
            for key in ("PRIVATE", "PRIVATE 財務"):
                raw = ('{"%s":0,"%s":1}' % (key, key)).encode()
                for path, field in [("chain", None), ("chain", "file"), ("open", "data"),
                                    ("decision-open", "data")]:
                    with self.subTest(key=key, path=path, field=field):
                        body = canonical({field: b64encode(raw).decode()}) if field else raw
                        self.assertEqual(self.reject(root, path, body), {"error": BAD})

    def test_cli_file_errors_do_not_echo_input(self):
        with TemporaryDirectory() as folder:
            packet = Path(folder) / "draft.json"
            packet.write_text('{"PRIVATE 財務":0,"PRIVATE 財務":1}', encoding="utf-8")
            for args in (["wse.scope", "reopen"], ["wse.chain"], ["wse.decision"],
                         ["wse.chain", "runs/chain/change.json", "--append"]):
                with self.subTest(args=args):
                    run = subprocess.run([sys.executable, "-m", *args, str(packet)],
                                         cwd=ROOT, capture_output=True, text=True)
                    self.assertNotIn("PRIVATE", run.stderr + run.stdout)
                    self.assertEqual(run.returncode, 2)
                    self.assertIn(" / ".join(BAD), run.stderr)

    def test_untyped_diagnostic_cannot_supply_translations(self):
        self.assertEqual(message(ValueError("PRIVATE 財務")), BAD)

    def test_application_guidance_survives(self):
        with workspace() as root:
            self.assertEqual(self.reject(root, "decision", b"{}"), {"error": [
                "Check the decision fields and dates.", "請核對決策欄位與日期。",
            ]})
            self.assertEqual(self.reject(root, "assess", b"{}"), {"error": [
                "Unexpected or incomplete record. Restore the original packet.",
                "紀錄不完整或格式不符。請復原原始檔。",
            ]})
            unsupported = canonical({"data": "eA==", "kind": "unsupported"})
            self.assertEqual(self.reject(root, "extract", unsupported), {"error": ERRORS["source-type"]})
            raw = b64encode('{"PRIVATE 財務":0,"PRIVATE 財務":1}'.encode()).decode()
            self.assertEqual(self.reject(root, "assertion", canonical({"data": raw})), {"error": [
                "Check the WSE Scope 1 XBRL profile and reported fact.",
                "請核對 WSE 範疇一 XBRL 格式與申報事實。",
            ]})
