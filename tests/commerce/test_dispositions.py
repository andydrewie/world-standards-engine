"""Post-hoc controls outside the registered sequence exercise."""
import copy
import unittest

from wse.commerce import history_review, library, wire
from wse.commerce.examples import document, observation


def close(files):
    for index, f in enumerate(files,1):
        f["proposal"]["revision"] = index
    view = history_review.assess({"version":history_review.VERSION, "packets":files},list(map(wire.sha,files)))
    if any(view["permissions"].values()):
        raise AssertionError("permission escalation")
    return view


def reversal():
    first = library.case("export")
    first["asOf"] = "2026-12-11"
    one = observation(first,"end-use","verifier")
    one.update(value=False,recordedOn=first["asOf"])
    mid = copy.deepcopy(first)
    mid["asOf"] = "2026-12-12"
    mid["evidence"].append(dict(one, id="amended", source="visit-recheck", value=True,
                                recordedOn=mid["asOf"], supersedes=[one["id"]]))
    last = library.case("export")
    last["proposal"]["revision"] = 3
    document(last,["end-use"],issue="2026-12-15")
    return first, mid, last


def liquidated():
    a = library.case("inventory")
    a["asOf"] = "2026-12-11"
    a["terms"]["claims"] = [dict(id="pledge", asset=a["terms"]["asset"], creditor="other-bank",
        facility="asset-credit", amountMinor=4000000, source="authenticated-record",
        recordedOn=a["asOf"], effective=a["asOf"], verified=True, state="active")]
    document(a,["priority"],issue=a["asOf"])
    b = copy.deepcopy(a)
    b["asOf"] = "2026-12-12"
    b["terms"]["claims"][0].update(state="released", recordedOn=b["asOf"], effective=b["asOf"])
    b["proposal"]["revision"] = 2
    document(b,["priority"],issue=b["asOf"])
    c = library.case("inventory")
    c["proposal"]["revision"] = 3
    document(c,["priority"],issue="2026-12-15")
    return a, b, c


class Reconciliation(unittest.TestCase):
    def test_retired_adverse_requires_a_matching_amendment(self):
        a,b,c = reversal()
        good = close([a,b,c])
        self.assertEqual(good["handoff"],"human-review")
        self.assertEqual(good["comparisons"][0]["handoff"],"hold-proposal")
        self.assertIn("end-use",good["comparisons"][0]["disposition"]["reconciled"])
        for patch in (dict(access="private"),dict(supersedes=[]),dict(withdrawnOn=b["asOf"]),
                      dict(origin=observation(b,"end-use","claimant")["origin"])):
            with self.subTest(patch=patch):
                changed = copy.deepcopy(b)
                changed["evidence"][-1].update(patch)
                self.assertEqual(close([a,changed,c])["handoff"],"hold-proposal")

    def test_another_objection_and_a_later_withdrawal(self):
        a,b,c = reversal()
        other = dict(observation(a,"end-use","verifier"), id="separate-objection", source="another-examiner")
        a["evidence"].append(other)
        self.assertIn("end-use",close([a,b,c])["blockingHistory"])
        a,b,c = reversal()
        later = copy.deepcopy(b)
        later["asOf"]="2026-12-13"
        later["evidence"][-1]["withdrawnOn"] = later["asOf"]
        self.assertIn("end-use",close([a,b,later,c])["blockingHistory"])

    def test_discharged_right_dependent_on_discharge_and_latest_examination(self):
        a,b,c = liquidated()
        self.assertEqual(close([a,b,c])["handoff"],"human-review")
        for patch in (dict(verified=False), dict(facility="unrelated"),dict(creditor="financier"),
                      dict(amountMinor=1),dict(recordedOn=a["asOf"]),dict(source="different-office")):
            with self.subTest(patch=patch):
                changed = copy.deepcopy(b)
                changed["terms"]["claims"][0].update(patch)
                self.assertEqual(close([a,changed,c])["handoff"],"hold-proposal")
        document(c,["priority"],issue=b["asOf"])
        self.assertEqual(close([a,b,c])["handoff"],"hold-proposal")

    def test_same_day_is_not_an_ordering_proof(self):
        f = history_review.fixture("trim")
        a,b,c = f["packets"]
        self.assertEqual(close([a,b,c])["handoff"],"human-review")
        # The proposed amount fits both books. A new invoice assessment
        # recorded on the same day cannot order incompatible balances.
        document(b, ["invoice"],issue="2026-12-14")
        r = close([a,b,c])
        self.assertEqual(r["openHistory"],["invoice-balance"])
        self.assertEqual(r["handoff"],"seek-evidence")
