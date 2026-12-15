"""Independent expected transitions for synthetic capacity and quality reviews."""

from copy import deepcopy
import subprocess
import sys
import unittest
from unittest.mock import patch

from wse import route, transfer_review as transfer
from wse.records import ROOT, canonical, decode_json, digest, load


CASES = ROOT / "research/treasury/transfer"


def sample(name):
    return load(CASES / f"{name}.json")


def pinned(packet, cutoff, workflow="match"):
    return dict(version=route.REQUEST, packet=packet, cutoff=cutoff, expectedWorkflow=workflow,
                expectedPacketSha256=digest(canonical(packet)))


def cli(first, second, *options):
    return subprocess.run([sys.executable, "-B", "-m", "wse.transfer_review",
                           CASES / f"{first}.json", CASES / f"{second}.json", *options],
                          capture_output=True, cwd=ROOT, timeout=60)


class TransferReview(unittest.TestCase):
    def compare(self, previous, current, expected):
        start = canonical([previous, current])
        report = transfer.compare(previous, current)
        self.assertEqual(canonical([previous, current]), start)
        self.assertEqual((report["previous"]["handoff"], report["current"]["handoff"]), expected)
        for name, request in [("previous", previous), ("current", current)]:
            self.assertEqual(report[name], route.evaluate(request))
            self.assertEqual(report[name]["permissions"], dict(approve=False, execute=False, publish=False))
        self.assertEqual(report["digest"], digest(canonical({k: v for k, v in report.items() if k != "digest"})))
        return report

    def test_synthetic_versions_preserve_every_observation_through_each_cutoff(self):
        for name, source in [("capacity", "capacity/reconsidered"), ("lot", "match/lot")]:
            full = load(ROOT / f"cases/{source}.json")
            for day in (15, 16, 17):
                date = f"2026-12-{day}"
                packet = dict(full, records=[r for r in full["records"] if r["recorded"] <= date])
                if name == "capacity":
                    packet["terms"] = [t for t in full["terms"] if t["recordedOn"] <= date]
                self.assertEqual(sample(f"{name}-{day}"), pinned(packet, date, source.split("/")[0]))

    def test_reservation_moves_from_cash_shortfall_to_missing_reviews_then_referral(self):
        before, revised, supported = [sample(f"capacity-{d}") for d in (15, 16, 17)]
        change = self.compare(before, revised, ("hold-proposal", "seek-evidence"))
        self.assertEqual(change["changes"], dict(
            blocking=dict(added=[], noLongerListed=["cash-reserve"]),
            open=dict(added=["mandate", "restrictions"], noLongerListed=[])))
        self.assertEqual(change["previous"]["native"]["alternatives"][0]["shortfall"], 4)
        self.assertEqual(change["current"]["native"]["alternatives"][0]["balance"], 20)
        self.assertEqual(change["current"]["native"]["evidence"]["reserve-mandate"]["fit"], "wrong-scope")
        latest = self.compare(revised, supported, ("seek-evidence", "human-review"))
        self.assertEqual(latest["changes"]["open"]["noLongerListed"], ["mandate", "restrictions"])
        self.assertEqual(latest["current"]["owner"][0], "Board and finance")

    def test_refusal_consent_withdrawal_with_both_original_replies(self):
        no, yes, withdrawn = [sample(f"lot-{d}") for d in (15, 16, 17)]
        response = self.compare(no, yes, ("hold-proposal", "human-review"))
        self.assertEqual(response["changes"]["blocking"]["noLongerListed"], ["buyer"])
        self.assertEqual(response["current"]["owner"][0], "Fab manager")
        reversal = self.compare(yes, withdrawn, ("human-review", "seek-evidence"))
        self.assertEqual(reversal["changes"]["open"]["added"], ["buyer"])
        self.assertEqual(reversal["current"]["owner"][0], "Account lead")
        buyer, = [r for r in reversal["current"]["native"]["findings"] if r["ruleId"] == "buyer"]
        self.assertEqual(buyer["reason"], "withdrawn")
        # A blocker can disappear because it moved to the open list.
        direct = self.compare(no, withdrawn, ("hold-proposal", "seek-evidence"))
        self.assertEqual(direct["changes"], dict(blocking=dict(added=[], noLongerListed=["buyer"]),
                                                 open=dict(added=["buyer"], noLongerListed=[])))

    def test_later_record_or_past_action_overrides_a_favorable_finding(self):
        full = load(ROOT / "cases/match/lot.json")
        earlier = pinned(full, "2026-12-15")
        for date, excluded in [("2026-12-16", 2), ("2026-12-22", 0)]:
            result = self.compare(earlier, pinned(full, date), ("reassess", "reassess"))
            current = result["current"]
            self.assertEqual((current["status"], current["excludedLater"]), ("human-review", excluded))
            self.assertTrue(current["historicalOnly"])
            self.assertEqual(current["owner"][0], "Decision owner")

    def test_an_inapplicable_clause_does_not_resolve_consent(self):
        packet = load(ROOT / "cases/match/purpose.json")
        clause, = [r for r in packet["records"] if r["key"] == "clause"]
        initial = [r for r in packet["records"] if r["recorded"] == "2026-12-14" and r != clause]
        later = initial + [dict(clause, state="no", recorded="2026-12-15")]
        result = self.compare(pinned(dict(packet, records=initial), "2026-12-14"),
                              pinned(dict(packet, records=later), "2026-12-15"),
                              ("seek-evidence", "seek-evidence"))
        self.assertEqual(result["changes"]["open"]["noLongerListed"], ["clause"])
        self.assertEqual(result["current"]["open"], ["controller"])
        clause, = [f for f in result["current"]["native"]["findings"] if f["ruleId"] == "clause"]
        self.assertEqual(clause["evaluation"], "not-applicable")

    def test_pool_keeps_two_distinct_adverse_reasons_and_a_freshness_warning(self):
        full = load(ROOT / "cases/match/pool.json")
        result = self.compare(pinned(full, "2026-12-14"), pinned(full, "2026-12-15"),
                              ("reassess", "reassess"))
        self.assertEqual(result["changes"]["blocking"]["added"], ["balance", "availability"])
        self.assertEqual(result["changes"]["open"]["noLongerListed"], ["balance", "availability"])
        self.assertEqual(result["current"]["native"]["funds"]["shortfall"], 2_000_000)

    def test_reject_scope_changes_even_with_a_fresh_packet_pin(self):
        for name, path, value in [
                ("capacity", ("requestedAction",), "pilot"),
                ("capacity", ("context", "proposalId"), "SIM-OTHER"),
                ("capacity", ("context", "mandate", "purpose"), "Retain cash"),
                ("capacity", ("context", "mandate", "decisionOwner"), "Other board"),
                ("lot", ("subject", "entity"), "OTHER-FAB"),
                ("lot", ("subject", "buyer"), "OTHER-BUYER"),
                ("lot", ("subject", "lot"), "L-43")]:
            with self.subTest(path=path):
                old, new = sample(name + "-15"), sample(name + "-16")
                node = new["packet"]
                for part in path[:-1]:
                    node = node[part]
                node[path[-1]] = value
                with self.assertRaises(transfer.TransferError) as error:
                    transfer.compare(old, pinned(new["packet"], new["cutoff"], new["expectedWorkflow"]))
                self.assertEqual(error.exception.code, "scope")
        for other in [sample("capacity-16"), pinned(load(ROOT / "cases/match/purpose.json"), "2026-12-16")]:
            with self.assertRaises(transfer.TransferError):
                transfer.compare(sample("lot-15"), other)

    def test_reject_rewritten_missing_or_backdated_history(self):
        old = sample("lot-16")
        for change in ("edit", "drop", "backdate"):
            packet = sample("lot-17")["packet"]
            if change == "edit":
                packet["records"][0]["ref"] = "DIFFERENT"
            elif change == "drop":
                packet["records"].pop(1)
            else:
                packet["records"][-1]["recorded"] = old["cutoff"]
            with self.assertRaises(transfer.TransferError) as error:
                transfer.compare(old, pinned(packet, "2026-12-17"))
            self.assertEqual(error.exception.code, "history")
        with self.assertRaises(transfer.TransferError):
            transfer.compare(sample("lot-17"), old)

    def test_require_pinned_requests_and_exact_fresh_replies(self):
        old, new = sample("lot-15"), sample("lot-16")
        saved = route.evaluate(old)
        for bad in (saved, {"packet": saved}, {k: v for k, v in new.items() if k != "expectedPacketSha256"}):
            with self.assertRaises(transfer.TransferError):
                transfer.compare(old, bad)
        stale = dict(new, packet=old["packet"])
        with self.assertRaises(route.RouteError) as error:
            transfer.compare(old, stale)
        self.assertEqual(error.exception.code, "digest")
        reply = route.evaluate(new)
        grant = deepcopy(reply)
        grant["native"]["permissions"]["approve"] = True
        del grant["digest"]
        grant["digest"] = digest(canonical(grant))
        for bad in (saved, grant, dict(reply, digest="f" * 64)):
            with patch.object(route, "evaluate", side_effect=[saved, bad]), self.assertRaises(transfer.TransferError):
                transfer.compare(old, new)

    def test_local_cli_replay_and_stale_or_bad_inputs_print_no_partial_decision(self):
        report = transfer.compare(sample("lot-16"), sample("lot-17"))
        result = cli("lot-16", "lot-17", "--json", "--check", report["digest"])
        self.assertEqual((result.returncode, result.stderr), (0, b""))
        self.assertEqual(decode_json(result.stdout.decode()), report)
        view = cli("lot-16", "lot-17")
        for token in ("2026-12-16", "2026-12-17", "SIM-BUYER-CONSENT", "SIM-BUYER-WITHDRAWAL",
                      "withdrawn", "Account lead", "seek-evidence", "approve=false", "no longer listed"):
            self.assertIn(token, view.stdout.decode())
        for bad, reason in [(cli("lot-15", "lot-16", "--check", report["digest"]), "receipt"),
                            (cli("lot-15", "capacity-16"), "scope"),
                            (cli("lot-15", "PRIVATE-REFERENCE"), "input")]:
            self.assertEqual((bad.returncode, bad.stdout), (2, b""))
            self.assertEqual(decode_json(bad.stderr.decode())["error"], reason)
            self.assertNotIn(b"PRIVATE-REFERENCE", bad.stderr)


if __name__ == "__main__":
    unittest.main()
