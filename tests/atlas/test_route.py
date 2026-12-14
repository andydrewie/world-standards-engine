"""End-to-end behavior of the local review interface on native packets."""
import http.client
import subprocess
import sys
import threading
import unittest
from copy import deepcopy
from unittest.mock import patch

from jsonschema import Draft202012Validator, FormatChecker
from research.route.example import sample
from wse import atlas, route
from wse.records import ROOT, canonical, decode_json, digest, load
from wse.service import EngineUnavailable


class RouteContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        schema = load(ROOT / "docs/decision-route-v1.json")
        Draft202012Validator.check_schema(schema)
        cls.contract = Draft202012Validator(schema, format_checker=FormatChecker())
        cls.request = sample()

    def assess(self, request):
        self.contract.validate(request)
        before = canonical(request)
        result = route.evaluate(request)
        self.contract.validate(result)
        self.assertEqual(before, canonical(request))
        self.assertEqual(result["requestSha256"], digest(before))
        self.assertEqual(result["packetSha256"], digest(canonical(request["packet"])))
        self.assertEqual(result["digest"], digest(canonical({k: v for k, v in result.items() if k != "digest"})))
        self.assertEqual(result["permissions"], dict(approve=False, execute=False, publish=False))
        return result

    def rejected(self, request, code=None):
        with self.assertRaises(route.RouteError) as exc:
            route.evaluate(request)
        if code:
            self.assertEqual(exc.exception.code, code)
        self.contract.validate(exc.exception.response())

    def test_same_finding_cannot_promote_an_older_cutoff(self):
        r = self.request
        self.assertEqual(r, load(ROOT / "cases/route/advance.json"))
        first = load(ROOT / "research/atlas/advance-reviewed.json")
        today = dict(version=route.REQUEST, packet=first, cutoff="2026-12-14")
        current = self.assess(today)
        old = self.assess(dict(today, packet=r["packet"]))
        self.assertEqual(current["status"], old["status"])
        self.assertEqual(current["handoff"], "human-review")
        self.assertEqual((old["handoff"], old["excludedLater"]), ("reassess", 2))
        self.assertEqual(current["native"]["visiblePacketSha256"], old["native"]["visiblePacketSha256"])
        self.assertNotEqual(current["packetSha256"], old["packetSha256"])
        self.assertTrue(old["historicalOnly"])
        middle = self.assess(dict(r, cutoff="2026-12-15", previous=today["cutoff"]))
        self.assertEqual((middle["status"], middle["handoff"], len(middle["open"])), ("investigate", "reassess", 7))
        last = self.assess(r)
        self.assertEqual((last["status"], last["handoff"]), ("hold", "hold-proposal"))
        self.assertEqual(last["blocking"], ["gross-limit"])
        self.assertEqual(len(last["open"]), 9)
        self.assertEqual(last["native"]["comparison"]["previousSha256"], middle["native"]["visiblePacketSha256"])
        # Engine executable hashes can differ on another build.
        saved = load(ROOT / "runs/route/advance.json")
        self.contract.validate(saved)
        self.assertEqual(saved["digest"], digest(canonical({k: v for k, v in saved.items() if k != "digest"})))
        for obj in (saved, last):
            obj.pop("digest")
            obj["native"].pop("execution")
        self.assertEqual(saved, last)

    def test_other_paths_and_packet_binding(self):
        for path, date, name, step in (
                ("runs/chain/change", "2027-01-13", "supply", "hold-proposal"),
                ("runs/decision/offer-v2", "2026-12-08", "decision", "seek-evidence"),
                ("cases/capacity/reservation", "2026-12-14", "capacity", "hold-proposal"),
                ("cases/capacity/reconsidered", "2026-12-17", "capacity", "human-review"),
                ("research/atlas/supplier", "2026-12-14", "sources", "reassess"),
                ("cases/diligence/acquisition", "2026-12-17", "acquisition", "reassess"),
                ("cases/diligence/bond", "2026-12-18", "bond", "seek-evidence")):
            with self.subTest(path=path):
                packet = load(ROOT / (path + ".json"))
                req = dict(version=route.REQUEST, packet=packet, cutoff=date, expectedWorkflow=name)
                actual = self.assess(req)
                self.assertEqual((actual["workflow"], actual["handoff"]), (name, step))
                if name == "acquisition":
                    self.assertEqual(actual["status"], "human-review")
                    self.assertEqual(actual["native"]["handoff"], "refer-to-committee")
                if name in ("supply", "decision"):
                    self.rejected(dict(req, cutoff="2026-12-19"), "cutoff")
                    self.rejected(dict(req, previous="2025-01-01"), "cutoff")
                    packet["checksum"] = "a" * 64
                    self.rejected(req)

    def test_same_rule_different_subject_and_date(self):
        # An answer can fit the historical data without being suitable for a new referral.
        for case, gaps in [("lot", ["coa", "buyer"]), ("purpose", ["controller"]),
                           ("pool", ["balance", "availability"])]:
            with self.subTest(case=case):
                full = load(ROOT / f"cases/match/{case}.json")
                def dated(day):
                    return dict(version=route.REQUEST, packet=full, cutoff=day,
                                expectedWorkflow="match", expectedPacketSha256=digest(canonical(full)))
                first = self.assess(dated("2026-12-14"))
                self.assertEqual((first["open"], first["handoff"]), (gaps, "reassess"))
                request = dated("2026-12-16")
                before = self.assess(request)
                self.assertEqual((before["status"], before["handoff"]), ("human-review", "reassess"))
                known = dict(full, records=[r for r in full["records"] if r["recorded"] <= request["cutoff"]])
                # A different slice requires its own trusted digest.
                self.rejected(dict(request, packet=known), "digest")
                replay = self.assess(dict(request, packet=known, expectedPacketSha256=digest(canonical(known))))
                self.assertEqual(replay["handoff"], "human-review")
                self.assertEqual(before["native"]["visiblePacketSha256"], replay["packetSha256"])
                withdrawn = self.assess(dated("2026-12-17"))
                self.assertEqual((withdrawn["status"], withdrawn["handoff"]), ("investigate", "reassess"))
                latest = self.assess(dated("2026-12-18"))
                self.assertEqual(latest["owner"], latest["native"]["owner"])
                self.assertEqual(latest["nextStep"], latest["native"]["nextStep"])
                self.assertEqual(latest["handoff"], "human-review")
                self.assertEqual(latest["native"]["case"], case)
                self.rejected(dict(request, previous="2026-12-14"), "cutoff")
                self.rejected(dict(request, expectedWorkflow="capacity"), "workflow")
                for overrides in (dict(subject={}), dict(case="other"), dict(permissions={}),
                                  dict(handoff="human-review"), dict(permissions={"execute": True})):
                    with patch("wse.scope_match.review", return_value=dict(before["native"], **overrides)):
                        self.rejected(request, "packet")

    def test_source_lookup_and_omitted_core_cannot_clear(self):
        items = atlas.catalog()
        context = load(ROOT / "research/atlas/supplier.json")["context"]
        for with_intent in (False, True):
            if with_intent:
                context["intent"] = load(ROOT / "research/atlas/intent.json")
            packet = atlas.start(context, ["aiag-core-tools"], items)
            req = dict(version=route.REQUEST, packet=packet, cutoff="2026-12-14")
            result = self.assess(req)
            self.assertEqual((result["status"], result["manualSources"]), ("investigate", ["aiag-core-tools"]))
        generic = atlas.start(context, ["wse-advance"], items)
        self.rejected(dict(req, packet=generic), "workflow")
        modified = deepcopy(self.request["packet"])
        modified["sources"] = []
        self.rejected(dict(req, packet=modified))

    def test_fail_closed(self):
        req = self.request
        for extras, code in [
                (dict(override=True), "request"), (dict(previous="2026-12-16"), "cutoff"),
                (dict(previous=""), "cutoff"), (dict(expectedPacketSha256="0" * 64), "digest"),
                (dict(expectedWorkflow="sources"), "workflow"), (dict(version="decision-route/1"), "request")]:
            self.rejected(dict(req, **extras), code)
        for packet in (load(ROOT / "runs/route/advance.json"), load(ROOT / "runs/chain/brief.json"),
                       dict(req["packet"], version="supply-review/1"), {}, {"schema": "unsupported"}):
            self.rejected(dict(version=route.REQUEST, packet=packet, cutoff=req["cutoff"]))
        with patch("wse.atlas.evaluate", side_effect=EngineUnavailable("confidential")):
            self.rejected(req, "engine")
        native = route.evaluate(req)
        for change in (dict(handoff="human-review"), dict(permissions={"execute": True}), dict(excludedLater=3)):
            self.assertFalse(self.contract.is_valid(dict(native, **change)))

    def test_reject_grants_in_prior_and_current_assessments(self):
        for current in (True, False):
            routed = load(ROOT / "runs/route/advance.json")
            native = routed["native"]
            row = native["advanceReview"] if current else native["comparison"]["previousAdvanceReview"]
            row["executionAuthorized"] = True
            self.assertFalse(self.contract.is_valid(routed))
            with patch("wse.atlas.assess", return_value=native):
                self.rejected(self.request, "packet")

    def test_first_step_after_a_new_payee(self):
        data = deepcopy(self.request["packet"])
        data["context"]["advances"].pop()
        r = self.assess(dict(version=route.REQUEST, packet=data, cutoff="2026-12-15"))
        self.assertEqual(r["handoff"], "seek-evidence")
        self.assertIn("known contact", r["nextStep"][0])
        self.assertIn("清償", r["nextStep"][1])

    def test_cli_and_stdin(self):
        for raw, code in [(canonical(self.request), None), (b'{"x":"secret","x":"secret"}', "input"),
                          (b'{"secret":1e999}', "input"), (b'{"secret":NaN}', "input"), (b'\xff', "input")]:
            p = subprocess.run([sys.executable, "-m", "wse.route", "-"], cwd=ROOT,
                               input=raw, capture_output=True, timeout=60)
            self.assertEqual(p.returncode, 2 if code else 0)
            self.assertEqual(p.stdout if code else p.stderr, b"")
            body = decode_json(p.stderr or p.stdout)
            self.contract.validate(body)
            self.assertEqual(body.get("error"), code)
            self.assertNotIn(b"secret", p.stderr)

    def test_same_origin_loopback_matches_python(self):
        from apps.scope.server import server
        with server(0) as api:
            worker = threading.Thread(target=api.serve_forever, daemon=True)
            worker.start()
            self.addCleanup(worker.join, 3)
            self.addCleanup(api.shutdown)
            def post(raw, origin=None):
                conn = http.client.HTTPConnection("127.0.0.1", api.server_port, timeout=60)
                conn.request("POST", "/api/route", raw, headers={
                    "Content-Type": "application/json", "Origin": origin or f"http://127.0.0.1:{api.server_port}"})
                reply = conn.getresponse()
                self.assertEqual(reply.headers["Cache-Control"], "no-store")
                data = reply.read()
                conn.close()
                return reply.status, decode_json(data) if data else None
            raw = canonical(self.request)
            self.assertEqual(post(raw), (200, self.assess(self.request)))
            self.assertEqual(post(raw, "https://example.com"), (403, None))
            for bad in [b'{"secret":0,"secret":1}', b'{"secret":42}', b'{}', b'{"cutoff":NaN}']:
                status, error = post(bad)
                self.assertEqual(status, 400)
                self.contract.validate(error)
                self.assertNotIn(b"secret", canonical(error))
            with patch("wse.atlas.evaluate", side_effect=EngineUnavailable("private")):
                status, error = post(raw)
                self.assertEqual((status, error["error"]), (503, "engine"))
