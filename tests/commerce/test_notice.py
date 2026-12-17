"""Developer tests for the synthetic exception register. No outside messages or signatures."""
from copy import deepcopy
from unittest import TestCase

from research.commerce.notice import study
from wse.commerce import engine, library, notice as n
from wse.commerce.wire import canonical, decode, sha


def event(book, stage, index=-1):
    return next(r for r in book["entries"][index]["events"] if r["step"] == stage)


class NoticeAgreement(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = {(name, actor): n.demo(name, actor=actor) for name in n.CASES for actor in n.ACTORS}
        cls.initial = cls.results["complete", "distributor"]["key"]
        cls.followup = cls.results["corrected", "distributor"]["key"]

    def test_actual_merchant_and_acceptance_by_desk(self):
        expected = {"complete", "corrected", "hidden", "hidden-withdrawal"}
        both_held = {"delivered", "acknowledged", "late", "stale", "other-stop", "retained",
                     "reused", "merchant-hold"}
        baseline = library.case("export")
        for (name, actor), report in self.results.items():
            with self.subTest(name=name, actor=actor):
                held = name in both_held or (actor == "exporter" and name in {"sent", "no-grant"})
                target = study.REFER if name in expected else study.HOLD if held else study.SEEK
                self.assertEqual(report["handoff"], target)
                self.assertEqual(report["merchantDigest"], report["merchant"]["digest"])
                if name not in {"changed-user", "merchant-hold"}:
                    self.assertEqual(report["merchant"]["requestSha256"], sha(baseline))
                self.assertFalse(any(report["permissions"].values()))
                self.assertEqual(set(report["permissions"]), {"approve", "authorize", "execute", "publish"})
                self.assertEqual(report["digest"], sha({k: v for k, v in report.items() if k != "digest"}))
                self.assertEqual(report, decode(canonical(report)))
                self.assertEqual(report["challenge"] is None, target == study.REFER)
                self.assertTrue(all(t["en"] and t["zh"] for t in report["agreementSteps"]))
        refused = self.results["merchant-hold", "exporter"]
        self.assertIn("end-use", refused["merchant"]["blocking"])
        self.assertEqual(refused["challenge"]["id"], "merchant")
        self.assertEqual(refused["merchant"]["requestSha256"], sha(library.case("opposed")))
        self.assertEqual(n.demo("complete")["merchant"], engine.evaluate(baseline))

    def test_no_knowledge_by_transmission_or_access_after_loss(self):
        exp, dist = (self.results["sent", actor] for actor in n.ACTORS)
        self.assertEqual(exp["stops"], [self.initial])
        self.assertEqual(dist["stops"], [])
        self.assertEqual(exp["challenge"]["id"], "delivery")
        self.assertEqual(dist["challenge"]["id"], "delivery")
        self.assertIsNone(dist["receipt"])
        self.assertEqual(n.demo("sent", "2026-12-02", "distributor"),
                         n.demo("complete", "2026-12-02", "distributor"))
        delivered = self.results["delivered", "distributor"]
        self.assertEqual(delivered["challenge"]["id"], "acknowledgement")
        self.assertEqual(delivered["receipt"]["notice"], "stop")
        self.assertEqual(self.results["acknowledged", "distributor"]["challenge"]["id"], "verification")
        for name in ("revoked", "expired", "retained", "no-grant"):
            self.assertIsNone(self.results[name, "distributor"]["receipt"])
        self.assertEqual(self.results["retained", "distributor"]["stops"], [self.initial])
        self.assertTrue(n.demo("retained", "2026-12-11", "distributor")["receipt"])
        self.assertIsNone(n.demo("retained", "2026-12-12", "distributor")["receipt"])

    def test_credit_only_after_dated_closure(self):
        before = n.demo("corrected", "2026-12-14")
        self.assertEqual(before, n.demo("late", "2026-12-14"))
        self.assertEqual(before["handoff"], study.HOLD)
        self.assertEqual(before["challenge"]["id"], "closure")
        self.assertEqual(self.results["corrected", "exporter"]["handoff"], study.REFER)
        self.assertEqual(self.results["other-stop", "distributor"]["stops"], [self.followup])
        self.assertEqual(self.results["late", "distributor"]["stops"], [self.initial])
        self.assertEqual(n.demo("corrected", "2026-12-14"), before)
        self.assertEqual(n.demo("omitted", "2026-12-09")["handoff"], study.REFER)
        self.assertEqual(n.demo("omitted", "2026-12-10")["handoff"], study.SEEK)
        self.assertEqual(n.demo("withdrawn", "2026-12-12")["challenge"]["id"], "verification")

    def test_protected_receipt_is_small_and_challenge_specific(self):
        small = self.results["corrected", "distributor"]["receipt"]
        self.assertEqual(set(small), {"issuer", "recipient", "request", "action", "purpose", "received",
                                      "notice", "corrects"})
        self.assertEqual(small["corrects"], self.initial)
        self.assertLess(len(canonical(small)), 256)
        params = dict(on=n.DEADLINE, recipient="reseller", purpose=n.PURPOSE, request=self.followup, used=())
        self.assertTrue(n.check_receipt("corrected", small, **params))
        for edit in ({"request": self.initial}, {"recipient": "other"}, {"purpose": "publish"},
                     {"used": [self.followup]}, {"on": "2026-12-10"}):
            with self.assertRaises(ValueError):
                n.check_receipt("corrected", small, **(params | edit))
        for edit in ({"received": "2026-12-10"}, {"notice": "routine"}, {"approve": True}):
            with self.assertRaises(ValueError):
                n.check_receipt("corrected", small | edit, **params)
        old = n.demo("revoked", "2026-12-07")["receipt"]
        with self.assertRaises(ValueError):
            n.check_receipt("revoked", old, **(params | {"request": old["request"]}))

    def test_old_receipt_does_not_transfer_across_revisions_or_undelivered_files(self):
        first = self.results["complete", "distributor"]
        revised = self.results["merchant-hold", "distributor"]
        self.assertNotEqual(first["merchant"]["proposal"]["revision"],
                            revised["merchant"]["proposal"]["revision"])
        self.assertNotEqual(first["key"], revised["key"])
        params = dict(on=n.DEADLINE, recipient="reseller", purpose=n.PURPOSE, used=())
        for supplied in (first["key"], revised["key"]):
            with self.assertRaises(ValueError):
                n.check_receipt("merchant-hold", first["receipt"], request=supplied, **params)
        for name in ("sent", "impostor", "no-grant", "omitted", "revoked", "changed-user"):
            with self.assertRaises(ValueError):
                n.check_receipt(name, first["receipt"], request=first["key"], **params)
        self.assertTrue(n.check_receipt("merchant-hold", revised["receipt"],
                                        request=revised["key"], **params))
        self.assertEqual(revised["handoff"], study.HOLD)

    def test_pinned_input_and_clock(self):
        for value in ("2026-12-16", "2026-11-30", "2026-12-1", None):
            with self.assertRaises(ValueError):
                n.demo("corrected", on=value)
        for actor in ("observer", "reseller", None):
            with self.assertRaises(ValueError):
                n.demo("complete", actor=actor)
        with self.assertRaises(ValueError):
            n.demo("unknown")
        book = n.register("late")
        old = deepcopy(book)
        n.review("late", book)
        self.assertEqual(old, book)
        event(book, "closure").update(on=n.DEADLINE, known=n.DEADLINE)
        with self.assertRaises(ValueError):
            n.review("late", book)
        dupe = n.register("complete")
        dupe["entries"].append(deepcopy(dupe["entries"][0]))
        with self.assertRaises(ValueError):
            n.review("complete", dupe)
        with self.assertRaises(ValueError):
            n.review("corrected", n.register("complete"))

    def test_silence_identical_to_hidden_change(self):
        for actor in n.ACTORS:
            for name in ("hidden", "hidden-withdrawal"):
                self.assertEqual(self.results[name, actor], self.results["complete", actor])
                self.assertEqual(self.results[name, actor]["handoff"], study.REFER)


class ProjectionControls(TestCase):
    """Exercise deliberately changed synthetic inputs below the separate pin check.

    These tests cannot add an accepted register. A competent docket must see
    the same evidence and must also refuse these unsupported substitutions.
    """
    @classmethod
    def setUpClass(cls):
        cls.packet = library.case("export")

    def examine(self, altered, packet=None, *, held=False):
        n._validate(altered)
        for actor in n.ACTORS:
            facts = n._project(altered, packet or self.packet, n.DEADLINE, actor)
            complete, stops, _ = n._agreement(facts)
            expected = study.HOLD if held else study.SEEK
            self.assertEqual(study.docket(facts, study.REFER), expected)
            self.assertEqual(bool(stops), held)
            self.assertFalse(all(complete.values()) and not stops)

    def test_changed_action_quantity_party_or_terms(self):
        book = n.register("complete")
        for section, key, value in ((None, "action", "advance"), (None, "actionDate", "2026-12-14"),
                                    ("proposal", "quantity", 799), ("proposal", "use", "compute-rental"),
                                    ("proposal", "revision", 2), ("proposal", "shipment", "different"),
                                    ("terms", "cancellable", True), ("roles", "consignee", "other"),
                                    ("roles", "endUser", "second-user"), ("entity", "group", "other")):
            p = deepcopy(self.packet)
            holder = p
            if section == "roles":
                holder = p["proposal"]["roles"]
            elif section == "entity":
                holder = next(e for e in p["entities"] if e["id"] == "reseller")
            elif section:
                holder = p[section]
            holder[key] = value
            self.examine(book, p)
        # Changing terms cannot remove a known local stop.
        self.examine(n.register("acknowledged"), p, held=True)

    def test_cross_request_issuer_purpose_and_authority(self):
        original = n.register("complete")
        for step in n.STAGES:
            for field in ("request", "by", "scope", "action", "purpose", "to"):
                with self.subTest(step=step, field=field):
                    b = deepcopy(original)
                    event(b, step)[field] = "other"
                    self.examine(b)
            b = deepcopy(original)
            b["entries"][0]["events"].remove(event(b, step))
            self.examine(b)
        for step in ("acknowledgement", "verification", "disposition", "closure"):
            b = deepcopy(original)
            event(b, step)["by"] = n.AUTHORITY["delivery"]
            self.examine(b)

    def test_no_backdating_or_same_day_order(self):
        original = n.register("complete")
        for earlier, later in zip(n.CHAIN, n.CHAIN[1:]):
            b = deepcopy(original)
            event(b, earlier)["known"] = event(b, later)["on"]
            self.examine(b)
        for mutation in ({"on": "2026-12-03"}, {"through": "2026-12-14"},
                         {"withdrawn": "2026-12-15"}):
            b = deepcopy(original)
            event(b, "verification").update(mutation)
            self.examine(b)
        b = deepcopy(original)
        event(b, "grant").update(known="2026-12-04")
        self.examine(b)
        # Later receipt of an earlier opinion cannot constitute a fresh check.
        self.examine(n.register("stale"), held=True)

    def test_each_adverse_record_survives_until_its_own_resolution(self):
        original = n.register("corrected")
        for earlier in (original["entries"][-1]["request"], "unrelated", None):
            b = deepcopy(original)
            event(b, "dispatch")["corrects"] = earlier
            self.examine(b, held=True)
        for step in ("verification", "disposition", "closure"):
            b = deepcopy(original)
            event(b, step)["value"] = "stop"
            self.examine(b, held=True)
            b = deepcopy(original)
            b["entries"][0] = n._message(b["scope"], 1, 2, "stop")
            event(b, step, 0)["value"] = "stop"
            self.examine(b, held=True)
        b = deepcopy(original)
        event(b, "dispatch", 0)["withdrawn"] = "2026-12-12"
        self.examine(b, held=True)

    def test_unauthorized_stop_message_does_not_change_blind_view(self):
        book = n.register("no-grant")
        before = n._project(book, self.packet, n.DEADLINE, "distributor")
        event(book, "dispatch")["value"] = "clear"
        after = n._project(book, self.packet, n.DEADLINE, "distributor")
        self.assertEqual(before, after)
        self.assertEqual(before["entries"][0]["records"], {})
        self.assertFalse(before["entries"][0]["retained"])
