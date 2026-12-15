"""Synthetic buyer-party/1 policy. No external verification or payment."""

import json
import unittest
from copy import deepcopy

from wse import treasury_party as party
from wse.records import ROOT, load


ATLAS = ROOT / "research/atlas"
INITIAL = load(ATLAS / "advance-reviewed.json")["context"]["advances"][0]
AFFILIATE = load(ATLAS / "advance-affiliate.json")
INCREASE = load(ATLAS / "advance-increase.json")
FIRST, SWITCH, RAISE, FOLLOWUP, DUE = (f"2026-12-{n}" for n in range(14, 19))
FINDINGS = ("ownership", "restrictions", "account", "contract", "provider")


class PartyEvidence(unittest.TestCase):
    def setUp(self):
        self.data = party.example(AFFILIATE)

    def rows(self, data=None, snapshot=AFFILIATE, when=SWITCH, due=DUE):
        rows = party.findings(snapshot, self.data if data is None else data, when, due)
        return {row["id"].removeprefix("party-"): row for row in rows}

    def expect(self, **changes):
        self.assertEqual({k: r["state"] for k, r in self.rows().items()},
                         {k: changes.get(k, "supported") for k in FINDINGS})

    def test_presets_are_fictional_separate_repeatable_and_read_only(self):
        for snapshot, firms, reviews in ((INITIAL, 4, 18), (AFFILIATE, 5, 20), (INCREASE, 5, 20)):
            data = party.example(snapshot)
            original = deepcopy((snapshot, data))
            when = snapshot["recordedOn"]
            rows = self.rows(data, snapshot, when)
            self.assertEqual(tuple(rows), FINDINGS)
            self.assertEqual(len(rows["ownership"]["refs"]), firms)
            self.assertEqual(len(rows["restrictions"]["refs"]), reviews)
            for n, (k, row) in enumerate(rows.items(), 1):
                self.assertEqual(set(row), {"id", "state", "clause", "title", "owner", "nextStep", "reason", "refs"})
                self.assertEqual(row["id"], "party-" + k)
                self.assertEqual(row["clause"], f"buyer-party/1 P{n}")
                self.assertEqual(row["state"], "supported")
                self.assertTrue(row["refs"])
                for k in ("title", "owner", "nextStep", "reason"):
                    self.assertEqual(len(row[k]), 2)
                    self.assertRegex(row[k][1], r"[一-鿿]")
            self.assertEqual(self.rows(json.loads(json.dumps(data)), snapshot, when), rows)
            self.assertEqual((snapshot, data), original)
            for records in data.values():
                if type(records) is list:
                    records.reverse()
            self.assertEqual(self.rows(data, snapshot, when), rows)

    def test_no_inferred_support_from_new_terms_or_reversion(self):
        old = party.example(INITIAL)
        self.assertEqual([r["state"] for r in self.rows(old).values()], ["open"] * 5)
        for snapshot in (dict(INITIAL, recordedOn=RAISE), INCREASE,
                         dict(AFFILIATE, exposure={**AFFILIATE["exposure"], "advanceMinor": 2_499_999})):
            rows = self.rows(old if snapshot["supplierId"] == snapshot["beneficiaryId"] else self.data,
                             snapshot, RAISE)
            self.assertEqual([r["state"] for r in rows.values()],
                             ["supported", "supported", "open", "open", "supported"])
        with self.assertRaises(ValueError):
            party.example(dict(INITIAL, accountToken="changed"))
        with self.assertRaises(ValueError):
            party.example(AFFILIATE, reviewed_on=FIRST)
        with self.assertRaises(ValueError):
            party.example(AFFILIATE, reviewed_on="2026-12-19")

    def test_followup_never_changes_the_prior_view(self):
        self.data["accounts"][0]["withdrawnOn"] = RAISE
        previous = self.rows()
        later = party.example(AFFILIATE, reviewed_on=FOLLOWUP)
        self.data["accounts"].extend(later["accounts"])
        self.assertEqual(previous, self.rows())
        self.assertEqual(self.rows(when=RAISE)["account"]["state"], "open")
        self.assertIn("withdrawn", self.rows(when=RAISE)["account"]["reason"][0])
        current = self.rows(when=FOLLOWUP)["account"]
        self.assertEqual(current["state"], "supported")
        self.assertIn(later["accounts"][0]["ref"], current["refs"])
        self.assertNotIn(self.data["accounts"][0]["ref"], current["refs"])

    def test_date_boundaries_and_future_data(self):
        row = self.data["accounts"][0]
        row["validThrough"] = DUE
        self.expect()
        self.assertEqual(self.rows(when="2026-12-19")["account"]["state"], "open")
        row["validThrough"] = FOLLOWUP
        self.expect(account="open")
        row.update(validFrom=RAISE, validThrough=DUE)
        self.expect(account="open")
        self.assertEqual(self.rows(when=RAISE)["account"]["state"], "supported")
        for when, due in ((FIRST, DUE), (SWITCH, "2027-01-01")):
            self.assertTrue(all(r["state"] == "open" and not r["refs"]
                                for r in self.rows(when=when, due=due).values()))
        late = party.example(AFFILIATE, reviewed_on=FOLLOWUP)
        self.assertTrue(all(r["state"] == "open" and not r["refs"] for r in self.rows(late).values()))

    def test_every_party_and_owner_in_every_market_is_material(self):
        subjects = {"buyer-42", "vendor-17", "affiliate-39", "provider-03", "guarantor-08",
                    "owner-01", "owner-17", "owner-18", "owner-03", "owner-08"}
        reviews = self.data["restrictions"]
        self.assertEqual({(r["subjectId"], r["marketId"]) for r in reviews},
                         {(s, m) for s in subjects for m in ("market-a", "market-b")})
        for i, row in enumerate(reviews):
            with self.subTest(i=i):
                missing = dict(self.data, restrictions=reviews[:i] + reviews[i + 1:])
                self.assertEqual(self.rows(missing)["restrictions"]["state"], "open")
                row["status"] = "restricted"
                result = self.rows()["restrictions"]
                self.assertEqual(result["state"], "block")
                self.assertIn(row["subjectId"], result["reason"][0])
                self.assertIn(row["marketId"], result["reason"][0])
                row["status"] = "clear"
        self.data["ownership"][0]["ownerIds"] = []
        self.expect(ownership="open", restrictions="open")
        reviews[0]["status"] = "restricted"
        self.expect(ownership="open", restrictions="block")

    def test_unknown_rosters_and_other_domains(self):
        for edit in (dict(ownershipRef="owners-v2"), dict(providerId="other"),
                     dict(exposure=dict(AFFILIATE["exposure"], guaranteeRef="other"))):
            rows = self.rows(snapshot=dict(AFFILIATE, **edit))
            self.assertEqual([rows[k]["state"] for k in ("ownership", "restrictions")], ["open", "open"])
        other = self.rows(snapshot=dict(AFFILIATE, marketsRef="trade-route-2"))
        self.assertEqual([r["state"] for r in other.values()], ["supported"] + ["open"] * 4)
        row = self.data["ownership"][0]
        row.update(status="rejected")
        self.expect(ownership="block")
        row.update(status="traced", validThrough=FOLLOWUP)
        self.expect(ownership="open")

    def test_new_owner_and_partial_file_cannot_hide_a_restriction(self):
        self.data["ownership"][0]["ownerIds"].append("owner-99")
        self.expect(ownership="open", restrictions="open")
        extra = dict(self.data["restrictions"][0], ref="additional-review", subjectId="owner-99",
                     status="restricted")
        self.data["restrictions"].append(extra)
        self.expect(ownership="open", restrictions="block")
        self.assertIn("additional-review", self.rows()["restrictions"]["refs"])
        extra["withdrawnOn"] = SWITCH
        self.expect(ownership="open", restrictions="open")
        revised = self.rows(snapshot=dict(AFFILIATE, beneficiaryId="private-input"))
        self.assertNotIn("private-input", json.dumps(revised))

    def test_adverse_reports_survive_contradiction_until_resolved(self):
        for group, key, negative, finding in (
            ("ownership", "status", "rejected", "ownership"),
            ("restrictions", "status", "restricted", "restrictions"),
            ("accounts", "status", "denied", "account"),
            ("contracts", "discharge", "none", "contract"),
            ("mandates", "status", "revoked", "contract"),
            ("providers", "status", "denied", "provider"),
        ):
            with self.subTest(group=group):
                data = deepcopy(self.data)
                dispute = {**data[group][0], "ref": "competing", key: "conflict", "recordedOn": RAISE}
                data[group].append(dispute)
                self.assertEqual(self.rows(data), self.rows())
                self.assertEqual(self.rows(data, when=RAISE)[finding]["state"], "open")
                dispute[key] = negative
                result = self.rows(data, when=RAISE)[finding]
                self.assertEqual(result["state"], "block")
                self.assertIn("disagree", result["reason"][0])
                self.assertIn("competing", result["refs"])
                dispute["withdrawnOn"] = FOLLOWUP
                self.assertEqual(self.rows(data, when=FOLLOWUP)[finding]["state"], "supported")
                self.assertEqual(self.rows(data, when=RAISE)[finding], result)

    def test_callback_requires_the_exact_payment_a_prior_contact_and_an_independent_reviewer(self):
        for key in ("supplierId", "providerId", "beneficiaryId", "contractRef", "instructionRef",
                    "accountToken", "marketsRef", "advanceMinor", "currency", "snapshotOn"):
            data = deepcopy(self.data)
            data["accounts"][0]["terms"][key] = {
                "advanceMinor": 2_499_999, "currency": "TWD", "snapshotOn": FIRST}.get(key, "other")
            self.assertEqual(self.rows(data)["account"]["state"], "open")
        for key, value, state in (("channel", "request", "block"), ("verifierId", "maker-02", "block"),
                                  ("holderId", "vendor-17", "block"), ("contactId", "other", "open"),
                                  ("holderId", None, "open"), ("requesterId", None, "open"),
                                  ("verifierId", None, "open"), ("channel", "unknown", "open")):
            data = deepcopy(self.data)
            data["accounts"][0][key] = value
            self.assertEqual(self.rows(data)["account"]["state"], state)
        self.data["contacts"][0]["recordedOn"] = SWITCH
        self.expect(account="open")
        self.data["contacts"][0].update(recordedOn=FIRST, status="revoked")
        self.expect(account="block")
        self.data["contacts"].clear()
        self.expect(account="open")

    def test_contact_independence_and_competing_requesters(self):
        account = self.data["accounts"][0]
        for role in ("requesterId", "verifierId"):
            copy = deepcopy(self.data)
            copy["accounts"][0][role] = account["contactId"]
            self.assertEqual(self.rows(copy)["account"]["state"], "block")
        followup = dict(account, ref="second-call", verifierId="checker-05")
        self.data["accounts"].append(followup)
        self.expect()
        followup["requesterId"] = "maker-06"
        self.expect(account="open")
        followup["status"] = "denied"
        self.expect(account="block")

    def test_seller_and_agent_collection_are_different_questions(self):
        direct = party.example(INITIAL)
        self.assertFalse(direct["mandates"])
        self.assertEqual(self.rows(direct, INITIAL)["contract"]["state"], "supported")
        for key, value, state in (("signerId", "other", "block"), ("signerId", None, "open"),
                                  ("limitMinor", 2_499_999, "block"), ("limitMinor", 2_500_000, "supported"),
                                  ("limitMinor", None, "open"), ("validThrough", FOLLOWUP, "open")):
            data = deepcopy(self.data)
            data["mandates"][0][key] = value
            self.assertEqual(self.rows(data)["contract"]["state"], state)
        self.data["mandates"].clear()
        self.expect(contract="open")
        for key, value in (("collection", "direct"), ("secondDemand", "retained"),
                           ("discharge", "none"), ("collection", "forbidden")):
            data = deepcopy(self.data)
            data["contracts"][0][key] = value
            self.assertEqual(self.rows(data)["contract"]["state"], "block")

    def test_provider_scope_and_two_independent_exception_ceilings(self):
        for key, wrong in (("providerId", "other"), ("marketId", "market-b"),
                           ("currency", "TWD"), ("service", "deposit")):
            data = deepcopy(self.data)
            data["providers"][0][key] = wrong
            self.assertEqual(self.rows(data)["provider"]["state"], "open")
        record = self.data["providers"][0]
        record["status"] = "exception"
        self.expect(provider="open")
        waiver = dict(ref="waiver", recordedOn=SWITCH, validFrom=SWITCH, validThrough=DUE,
                      withdrawnOn=None, providerRef=record["ref"], marketId="market-a",
                      terms=deepcopy(self.data["accounts"][0]["terms"]), status="granted",
                      limitMinor=2_500_000)
        self.data["exceptions"].append(waiver)
        self.expect()
        for key, value, state in (("marketId", "market-b", "open"), ("limitMinor", 2_499_999, "block"),
                                  ("limitMinor", None, "open"), ("providerRef", "other", "open"),
                                  ("validThrough", FOLLOWUP, "open"), ("withdrawnOn", SWITCH, "open"),
                                  ("status", "denied", "block"), ("status", "unknown", "open")):
            data = deepcopy(self.data)
            data["exceptions"][0][key] = value
            self.assertEqual(self.rows(data)["provider"]["state"], state)
        higher = dict(AFFILIATE, exposure=dict(AFFILIATE["exposure"], advanceMinor=2_500_001))
        waiver["terms"]["advanceMinor"] = waiver["limitMinor"] = 2_500_001
        self.assertEqual(self.rows(snapshot=higher)["provider"]["state"], "block")
        record["status"] = "denied"
        self.expect(provider="block")

    def test_edit_controls_are_live_and_bound_to_existing_records(self):
        controls = party.controls(self.data)
        self.assertEqual([r["path"] for r in controls], [r["path"] for r in party.controls(party.example(INITIAL))])
        self.assertIn(len(controls), range(4, 8))
        for entry in controls:
            group, index, key = entry["path"]
            current = self.data[group][index][key]
            self.assertIn(current, [opt[0] for opt in entry["options"]])
            for value, en, zh in entry["options"]:
                self.assertTrue(en and zh)
                data = deepcopy(self.data)
                data[group][index][key] = value
                states = {r["state"] for r in self.rows(data).values()}
                self.assertEqual(states == {"supported"}, value == current)
        self.data["accounts"].clear()
        self.assertFalse(any(c["path"][0] == "accounts" for c in party.controls(self.data)))
        self.expect(account="open")

    def test_strict_closed_input_rejects_ambiguous_amounts_duplicates_dates_and_free_text(self):
        for key, invalid in (("recordedOn", FIRST), ("recordedOn", "2026-02-29"),
                             ("withdrawnOn", FIRST), ("validThrough", FIRST), ("ref", "private-input!"),
                             ("status", []), ("status", None), ("channel", "private-input"),
                             ("contactId", "unknown"), ("requesterId", True), ("verifierId", "")):
            data = deepcopy(self.data)
            data["accounts"][0][key] = invalid
            with self.assertRaises(ValueError) as caught:
                self.rows(data)
            self.assertNotIn("private-input", str(caught.exception))
        for bad in (False, -1, 1.5, "1", 2**53):
            data = deepcopy(self.data)
            data["mandates"][0]["limitMinor"] = bad
            with self.assertRaises(ValueError):
                self.rows(data)
        for bad in ({}, [], {"extra": True, **self.data}, dict(self.data, policy="other"),
                    dict(self.data, accounts=self.data["accounts"] * 2),
                    dict(self.data, providers=None), dict(self.data, ownership=[None])):
            with self.assertRaises(ValueError):
                self.rows(bad)
        for kwargs in (dict(when=None), dict(due="2026-12-32"), dict(snapshot=None)):
            with self.assertRaises(ValueError):
                self.rows(**kwargs)
