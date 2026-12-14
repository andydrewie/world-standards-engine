"""Check the headless boundary with the same native inputs used by the readers."""
import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from research.decision.experiment.run import drafts
from wse.brief_cli import main
from wse.records import ROOT, canonical, decode_json, digest, load
from wse.service import EngineUnavailable

ORDER = str(ROOT / "runs/chain/change.json")
BUYER = str(ROOT / "runs/decision/offer.json")


class BriefCommandTests(unittest.TestCase):
    def invoke(self, *args, stdin=b"", expected=0):
        output, errors = io.StringIO(), io.StringIO()
        with (patch("sys.stdin", io.TextIOWrapper(io.BytesIO(stdin))),
              redirect_stdout(output), redirect_stderr(errors)):
            try:
                main(args)
            except SystemExit as error:
                self.assertEqual(error.code, expected)
            else:
                self.assertEqual(expected, 0)
        if expected:
            self.assertEqual(output.getvalue(), "")
            self.assertNotIn("PRIVATE", errors.getvalue())
            failure = decode_json(errors.getvalue())
            self.assertEqual(failure["version"], "brief-error/1")
            return failure["error"]
        self.assertEqual(errors.getvalue(), "")
        return output.getvalue() if "text" in args else decode_json(output.getvalue())

    def test_projected_views_point_to_the_same_agent_digest(self):
        result = subprocess.run([sys.executable, "-m", "wse.brief", "supply", ORDER], cwd=ROOT,
                                capture_output=True, check=True)
        self.assertFalse(result.stderr)
        self.assertEqual(len(result.stdout.splitlines()), 1)
        report = decode_json(result.stdout)
        self.assertEqual(report, load(ROOT / "runs/chain/brief.json"))
        interface = self.invoke("--describe")
        self.assertEqual(report["version"], interface["version"])
        self.assertEqual(interface, load(ROOT / "docs/decision-brief-v1.json"))
        self.assertEqual(report["answer"], "no")
        self.assertEqual(report["assessment"], load(ORDER)["steps"][-1]["digest"])
        self.assertEqual(report["tasks"][0]["id"], "consent")
        for lang, action in (("en", "Open tasks · 1"), ("zh-Hant", "待辦工作 · 1")):
            text = self.invoke("supply", ORDER, "--view", "executive", "--format", "text", "--lang", lang)
            self.assertIn(action, text)
        self.assertEqual(len(report["evidence"]), 16)
        sha = report.pop("digest")
        self.assertEqual(sha, digest(canonical(report)))
        projections = {view: self.invoke("supply", ORDER, "--view", view) for view in ("executive", "team", "audit")}
        for view, projected in projections.items():
            self.assertEqual((projected["projection"], projected["briefDigest"]), (view, sha))
            self.assertNotIn("digest", projected)
            self.assertEqual("tasks" in projected, view != "executive")
            self.assertEqual("evidence" in projected, view == "audit")
            self.assertEqual("record" in projected, view == "audit")
        audit = projections["audit"]
        native = audit["record"]
        self.assertEqual(native["history"][-1]["digest"], report["assessment"])
        self.assertNotIn(native["ledger"][0]["ref"].encode(), canonical(report))
        native["history"][-1]["status"] = "ready-within-assessed-scope"
        self.assertEqual(self.invoke("supply", "-", stdin=canonical(native))["digest"], sha)
        self.assertEqual(self.invoke("supply", "-", stdin=canonical(audit), expected=2), "input")
        for substitute in (None, load(ROOT / "runs/chain/intake.json")):
            malformed = canonical(dict(native, packet=substitute))
            self.assertEqual(self.invoke("supply", "-", stdin=malformed, expected=2), "input")

    def test_supply_append_and_text_in_both_languages(self):
        packet = load(ORDER)
        step = dict(packet["steps"][-1]["input"], cutoff="2027-01-14")
        step["add"] = [dict(step["add"][0], state="yes", recorded=step["cutoff"], ref="PRIVATE approval")]
        report = self.invoke("supply", ORDER, "--append", "-", stdin=canonical(step))
        self.assertEqual(report["previous"], packet["steps"][-1]["digest"])
        self.assertEqual(report["answer"], "yes")
        self.assertEqual(report["changes"]["closed"], ["consent"])
        self.assertNotIn(b"PRIVATE", canonical(report))
        for i, lang in enumerate(("en", "zh-Hant")):
            text = self.invoke("supply", ORDER, "--append", "-", "--format", "text",
                               "--view", "executive", "--lang", lang, stdin=canonical(step))
            for key in ("headline", "reason", "consequence", "owner", "nextStep", "fallback", "watch"):
                self.assertIn(report[key][i], text)
            self.assertIn(report["digest"], text)
            self.assertNotIn("PRIVATE", text)

    def test_executive_route_uses_names_and_units_instead_of_transport_arrays(self):
        from research.chain.scenarios import change
        air = change("air")
        order = str(ROOT / "runs/chain/order.json")
        for lang, line in (("en", "Route · Ocean 7 → Air 4"), ("zh-Hant", "路線 · Ocean 7 → Air 4")):
            text = self.invoke("supply", order, "--append", "-", "--view", "executive",
                               "--lang", lang, "--format", "text", stdin=canonical(air))
            self.assertIn(line, text)
            self.assertIn("24 → 4", text)
            self.assertNotIn("['Ocean", text)
            self.assertNotIn("chemistry, equipment", text)

    def test_native_drafts_and_withdrawn_buyer_packet(self):
        for _, draft in drafts():
            with self.subTest(profile=draft["profile"]):
                report = self.invoke("decision", "-", stdin=canonical(draft))
                self.assertEqual(report["workflow"], "decision." + draft["profile"])
                self.assertEqual(report["answer"], "open")
                self.assertEqual(len(report["tasks"]), 3)
                self.assertIsNone(report["economics"]["money"]["total"])
        buyer = self.invoke("decision", BUYER, "--view", "audit")
        self.assertEqual(buyer["answer"], "open")
        self.assertEqual([(t["id"], t["fit"]) for t in buyer["tasks"]], [("power", "withdrawn")])
        self.assertEqual(buyer["record"]["results"][-1]["digest"], buyer["assessment"])
        self.assertEqual(buyer["record"]["packet"], load(BUYER))

    def test_errors_are_structured_and_never_echo_private_input(self):
        corrupt = dict(load(ORDER), checksum="PRIVATE")
        for args, data, code in [
            (("supply", "--view", "PRIVATE"), b"", "usage"),
            (("decision", BUYER, "--append", "PRIVATE"), b"", "usage"),
            (("supply", "-", "--append", "-"), b"", "usage"),
            (("supply", "PRIVATE/missing.json"), b"", "read"),
            (("supply", "-"), b'{"PRIVATE":0,"PRIVATE":1}', "json"),
            (("supply", "-"), '{"PRIVATE 財務":0,"PRIVATE 財務":1}'.encode(), "json"),
            (("supply", "-"), b'{"PRIVATE":NaN}', "json"),
            (("supply", "-"), canonical(corrupt), "input"),
            (("supply", ORDER, "--append", "-"), b"null", "input"),
            (("supply", BUYER), b"", "input"),
            (("decision", ORDER), b"", "input"),
            (("supply", str(ROOT / "runs/chain/actions.json")), b"", "input"),
        ]:
            with self.subTest(args=args, code=code):
                self.assertEqual(self.invoke(*args, stdin=data, expected=2), code)
        with patch("wse.brief.replay", side_effect=EngineUnavailable("PRIVATE diagnostics")):
            self.assertEqual(self.invoke("supply", ORDER, expected=1), "engine")
