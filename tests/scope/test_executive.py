"""Challenge the supply brief against the cases frozen in research/executive/acceptance.md."""
import unittest

from research.chain.scenarios import CASE, baseline, cases, change, event
from wse import chain
from wse.brief import supply
from wse.records import canonical, load


class SupplyBriefTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.phone = cases()
        cls.base = cls.phone["base"]["packet"]

    def check_original(self, name, report):
        row = load(chain.RESEARCH.parent / "executive" / "baseline.json")[name]
        view = report["brief"]
        for key in ("assessment", "status", "requiredStatus"):
            self.assertEqual(view[key], row[key], (name, key))
        for key in ("total", "supported"):
            self.assertEqual(view["support"][key], row[key], (name, key))
        self.assertCountEqual([t["id"] for t in view["tasks"]], row["tasks"])

    def test_nine_phone_results_against_independent_prechange_replay(self):
        self.assertEqual(len(self.phone), 9)
        for name, report in self.phone.items():
            with self.subTest(scenario=name):
                self.check_original(name, report)

    def check_brief(self, review, answer, required=None):
        current = review["history"][-1]
        brief = supply(review)
        self.assertEqual(brief["answer"], answer)
        route = {"yes":"human-review", "no":"hold-proposal", "open":"seek-evidence"}
        self.assertEqual(brief["handoff"], "reassess" if current["excluded"] else route[answer])
        self.assertEqual(set(brief["proposalDelta"]), set(current["changes"]))
        self.assertEqual(brief["requiredAnswer"], required or answer)
        self.assertEqual(brief["assessment"], current["digest"])
        self.assertEqual(brief["previous"], current["previousDigest"])
        self.assertIs(brief["historicalOnly"], bool(current["excluded"]))
        self.assertEqual(brief["excludedCount"], len(current["excluded"]))
        self.assertIs(brief["permissions"]["execute"], False)
        self.assertIs(brief["permissions"]["publish"], False)
        for field in ("headline", "reason", "owner", "nextStep", "fallback", "watch", "consequence"):
            english, chinese = brief[field]
            self.assertTrue(english.strip(), field)
            self.assertRegex(chinese, r"[\u4e00-\u9fff]", field)

        requests = {r["id"]: r for r in current["requests"]}
        self.assertCountEqual([t["id"] for t in brief["tasks"]], requests.keys())
        self.assertEqual(len({t["taskId"] for t in brief["tasks"]}), len(requests))
        if requests:
            self.assertIn(brief["primary"], requests)
        else:
            self.assertIsNone(brief["primary"])
        for task in brief["tasks"]:
            request = requests[task["id"]]
            self.assertTrue(task["taskId"])
            for key in ("state", "fit", "owner", "ask"):
                self.assertEqual(task[key], request[key])
            for key in ("sources", "affects", "refs"):
                self.assertCountEqual(task[key], request[key])
            required_task = any(current["promises"][p]["required"] for p in request["affects"])
            self.assertIs(task["required"], required_task)
        return brief

    def check_support(self, support, reviewed, calculated, total):
        self.assertEqual(support["reviewed"], reviewed)
        self.assertEqual(support["calculated"], calculated)
        self.assertEqual(support["supported"], reviewed + calculated)
        self.assertEqual(support["total"], total)

    def test_consent_changes_the_answer_at_equal_support(self):
        tested = self.check_brief(self.phone["tested"], "open")
        refused = self.check_brief(self.phone["refused"], "no")
        written = self.check_brief(self.phone["written"], "yes")
        for brief in (tested, refused):
            self.check_support(brief["support"], 14, 1, 16)
            self.assertEqual(brief["primary"], "consent")
            self.assertEqual(brief["changes"]["retained"], ["consent"])
        self.assertEqual(tested["tasks"][0]["fit"], "wrong-scope")
        self.assertEqual(refused["tasks"][0]["state"], "no")
        self.assertEqual(tested["tasks"][0]["taskId"], refused["tasks"][0]["taskId"])
        for language in (0, 1):
            self.assertNotEqual(tested["reason"][language], refused["reason"][language])
        self.check_support(written["support"], 15, 1, 16)
        self.assertEqual(written["changes"]["closed"], ["consent"])
        self.assertEqual(written["previous"], tested["assessment"])

    def test_later_adverse_record_takes_priority_over_the_product_change(self):
        # Consent for A2 cannot dispose of a later defect in a different commitment.
        date = "2027-01-16"
        for check, promise in (("origin", "material"), ("power", "footprint"), ("pack", "fiber")):
            with self.subTest(check=check):
                step = dict(change("glue"), cutoff=date, add=[event(check, "no", date)])
                after = chain.review(self.phone["written"]["packet"], step)
                brief = self.check_brief(after, "no")
                self.assertEqual(brief["primary"], check)
                self.assertEqual(brief["fallback"], after["actions"]["commitments"][promise]["alternative"])
                self.assertEqual(brief["changes"]["opened"], [check])
                for i in (0, 1):
                    self.assertIn(chain.CHECKS[check]["name"][i], brief["watch"][i])

    def check_lot_hold(self, review, brief, key="material"):
        # Executives, reviewers and the compact team export must all see the hold.
        commitment = brief["commitments"][key]["alternative"]
        self.assertEqual(commitment, review["actions"]["commitments"][key]["alternative"])
        for en, zh in (brief["fallback"], commitment):
            self.assertIn("Hold the affected material", en)
            self.assertIn("暫緩使用受影響的材料", zh)
            self.assertNotIn("Retain the qualified processor", en)
            self.assertNotIn("維持原認可加工廠", zh)

    def test_processor_switch_cannot_clear_a_lot_problem(self):
        date = "2027-01-16"
        for check in ("origin", "processor"):
            for state, answer in (("no", "no"), ("withdrawn", "open")):
                with self.subTest(check=check, state=state):
                    step = dict(change("source"), cutoff=date, add=[event(check, state, date)])
                    after = chain.review(self.base, step)
                    brief = self.check_brief(after, answer)
                    self.assertEqual(set(brief["proposalDelta"]), {"processor"})
                    self.assertEqual(brief["primary"], check)
                    if check == "origin" and state == "no":
                        # Frozen native result before the guidance correction, main 7be10d0.
                        self.assertEqual(brief["assessment"],
                                         "089673fc421b9e5838b1cc6fcb4658b3b9f57a6aec7c13bcc7f9d5d2cdf32525")
                    self.check_lot_hold(after, brief)
                    self.assertIn("custody", brief["fallback"][0])
                    self.assertIn("保管", brief["fallback"][1])
                    if check == "origin":
                        self.assertIn("origin", brief["fallback"][0])
                        self.assertIn("來源", brief["fallback"][1])

    def test_lot_hold_follows_selected_scope_and_cutoff(self):
        # The estimate can require origin even when material is outside review.
        case = dict(CASE, commitments=["delivery"])
        start = chain.start(case, baseline())
        date = "2027-01-16"
        step = dict(baseline(), mode="custom", extra=["footprint"], cutoff=date,
                    add=[event("origin", "no", date)])
        expanded = chain.review(start["packet"], step)
        brief = self.check_brief(expanded, "no", required="yes")
        self.assertIn("material", brief["outside"])
        self.assertFalse(brief["tasks"][0]["required"])
        self.check_lot_hold(expanded, brief, "footprint")
        earlier = chain.review(expanded["packet"], dict(step, cutoff="2027-01-15", add=[]))
        old = self.check_brief(earlier, "yes")
        self.assertTrue(old["historicalOnly"])
        self.assertEqual(old["changes"]["closed"], [])
        self.assertNotIn("Hold the affected material", old["fallback"][0])
        restored = chain.review(earlier["packet"], dict(step, add=[]))
        self.check_lot_hold(restored, self.check_brief(restored, "no", required="yes"), "footprint")
        narrowed = chain.review(restored["packet"], dict(baseline(), cutoff=date, add=[]))
        present = self.check_brief(narrowed, "yes")
        self.assertEqual(present["changes"]["removed"], ["origin"])
        self.assertNotIn("Hold the affected material", present["fallback"][0])

    def test_missing_lot_records_hold_only_the_affected_checks(self):
        for check, en, zh in (("origin", "origin", "來源"), ("processor", "custody", "保管鏈")):
            with self.subTest(check=check):
                step = baseline()
                step["add"] = [record for record in step["add"] if record["check"] != check]
                review = chain.start(CASE, step)
                brief = self.check_brief(review, "open")
                self.assertEqual([(t["id"], t["fit"]) for t in brief["tasks"]], [(check, "missing")])
                self.check_lot_hold(review, brief)
                self.assertIn(en, brief["fallback"][0])
                self.assertIn(zh, brief["fallback"][1])

    def test_concurrent_adverse_findings_preserve_the_lot_hold(self):
        date = "2027-01-16"
        added = [event(check, "no", date) for check in ("terms", "origin", "processor")]
        after = chain.review(self.base, dict(change("source"), cutoff=date, add=added))
        brief = self.check_brief(after, "no")
        self.assertEqual(brief["primary"], "terms")
        self.assertEqual({t["id"] for t in brief["tasks"] if t["state"] == "no"},
                         {"terms", "origin", "processor"})
        self.check_lot_hold(after, brief)

    def test_consent_cannot_clear_a_second_open_condition(self):
        date = "2027-01-16"
        step = dict(change("glue"), cutoff=date, add=[event("origin", "withdrawn", date)])
        after = chain.review(self.phone["refused"]["packet"], step)
        brief = self.check_brief(after, "no")
        self.assertEqual(brief["primary"], "consent")
        self.assertCountEqual([r["id"] for r in brief["tasks"]], ["origin", "consent"])
        self.check_lot_hold(after, brief)
        self.assertNotIn("in production", brief["fallback"][0])
        self.assertNotIn("繼續使用", brief["fallback"][1])
        for i in (0, 1):
            self.assertIn(chain.CHECKS["consent"]["name"][i], brief["watch"][i])
            self.assertIn(chain.CHECKS["origin"]["name"][i], brief["watch"][i])

    def test_extra_checks_cannot_overwrite_the_required_result(self):
        base = self.check_brief(self.phone["base"], "yes")
        self.check_support(base["support"], 11, 1, 12)
        self.assertCountEqual(base["outside"], ["chemistry", "equipment", "returns"])
        for added, answer in (([], "open"), ([event("collection", "no")], "no")):
            with self.subTest(answer=answer):
                expanded = chain.review(self.base, dict(baseline(), mode="all", add=added))
                brief = self.check_brief(expanded, answer, required="yes")
                self.check_support(brief["requiredSupport"], 11, 1, 12)
                self.check_support(brief["support"], 15, 1, 18)
                self.assertCountEqual(brief["changes"]["opened"], ["tool", "collection"])
                self.assertFalse(any(t["required"] for t in brief["tasks"]))
                if added:
                    self.assertEqual(brief["primary"], "collection")
                narrowed = chain.review(expanded["packet"], dict(baseline(), add=[]))
                back = self.check_brief(narrowed, "yes")
                self.assertCountEqual(back["changes"]["removed"], ["tool", "collection"])
                self.assertEqual(back["changes"]["closed"], [])

    def test_shared_unknown_and_later_adverse_record(self):
        terms = event("terms", "unknown", "2027-01-11")
        step = dict(baseline(), cutoff=terms["recorded"], add=[terms])
        pending = chain.review(self.base, step)
        brief = self.check_brief(pending, "open")
        self.check_support(brief["support"], 10, 1, 12)
        self.assertEqual(brief["primary"], "terms")
        self.assertCountEqual(brief["tasks"][0]["affects"], ["fiber", "material", "delivery", "footprint"])
        adverse = event("origin", "no", "2027-01-12", "Restricted report A83")
        followup = dict(step, cutoff=adverse["recorded"], add=[adverse])
        failed = self.check_brief(chain.review(pending["packet"], followup), "no")
        self.assertEqual(failed["primary"], "origin")
        self.assertEqual(failed["owner"], chain.CHECKS["origin"]["owner"])
        self.assertEqual(failed["changes"]["retained"], ["terms"])
        self.assertEqual(failed["changes"]["opened"], ["origin"])
        self.assertNotIn(adverse["ref"].encode(), canonical(failed))

    def test_conflict_withdrawal_and_wrong_scope_remain_distinguishable(self):
        date = "2027-01-11"
        pair = [event("processor", state, date, "Private " + state) for state in ("no", "yes")]
        conflict = chain.review(self.base, dict(baseline(), cutoff=date, add=pair))
        disputed = self.check_brief(conflict, "open")
        withdrawn = self.check_brief(self.phone["withdraw"], "open")
        substituted = self.check_brief(self.phone["source"], "open")
        for brief, fit, refs in ((disputed, "conflict", 2), (withdrawn, "withdrawn", 1),
                                 (substituted, "wrong-scope", 1)):
            task = next(t for t in brief["tasks"] if t["id"] == "processor")
            self.assertEqual(task["fit"], fit)
            self.assertEqual(len(task["refs"]), refs)
            self.assertCountEqual(task["affects"], ["material", "footprint"])
        for brief in (disputed, withdrawn):
            self.check_support(brief["support"], 10, 1, 12)
            self.assertEqual(brief["primary"], "processor")
        self.assertNotEqual(disputed["reason"], withdrawn["reason"])

    def test_rewinding_the_cutoff_warns_even_when_all_checks_pass(self):
        withdrawal = self.phone["withdraw"]
        past = chain.review(withdrawal["packet"], dict(baseline(), add=[]))
        historical = self.check_brief(past, "yes")
        self.assertTrue(historical["historicalOnly"])
        self.assertEqual(historical["excludedCount"], 1)
        warning = [h + " " + r for h, r in zip(historical["headline"], historical["reason"])]
        self.assertRegex(warning[0].lower(), "histor|earlier|later|excluded|past")
        self.assertRegex(warning[1], "歷史|過去|當時|較早|後續|較晚|排除|未納入")
        replay = chain.review(past["packet"], dict(baseline(), cutoff="2027-01-11", add=[]))
        current = self.check_brief(replay, "open")
        self.assertFalse(current["historicalOnly"])
        self.assertEqual(current["primary"], "processor")

    def test_count_checks_once_and_leave_missing_calculations_open(self):
        step = baseline()
        step["add"].append(event("terms", ref="Second opinion on the same terms"))
        step["freight"]["proposal"]["legs"][0]["intensity"] = None
        brief = self.check_brief(chain.start(CASE, step), "open")
        self.check_support(brief["support"], 11, 0, 12)
        self.assertEqual(brief["primary"], "figures")
        self.assertEqual(brief["tasks"][0]["refs"], [])

    def test_independent_lamp_order_omits_inactive_work_and_retains_digests(self):
        folder = chain.RESEARCH / "transfer"
        observed = load(folder / "observed.json")
        empty = chain.submit(load(folder / "intake.json"))
        base = chain.review(empty["packet"], load(folder / "support-step.json"))
        reports = {"empty": empty, "baseline": base}
        for name in ("air", "processor"):
            reports[name] = chain.review(base["packet"], load(folder / (name + "-step.json")))
        for name, reviewed, total in (("empty", 0, 6), ("baseline", 6, 6), ("air", 4, 6), ("processor", 4, 10)):
            with self.subTest(name=name):
                self.check_original(dict(empty="empty", baseline="lamp").get(name, "lamp_" + name), reports[name])
                brief = self.check_brief(reports[name], "yes" if name == "baseline" else "open")
                self.check_support(brief["support"], reviewed, 0, total)
                self.assertEqual(brief["assessment"], observed[name]["digest"])
                self.assertCountEqual([t["id"] for t in brief["tasks"]], observed[name]["requests"])
                self.assertIn("footprint", brief["outside"])
        freight = reports["air"]["brief"]
        self.assertIn("19 fewer modeled transit days", freight["consequence"][0])
        self.assertIn("預估運輸天數減少 19 天", freight["consequence"][1])
        self.assertEqual(freight["taskCount"], 2)
        processor = reports["processor"]["brief"]
        self.assertEqual(processor["taskCount"], 6)
        self.assertNotIn("feed", processor["proposalDelta"])
        self.assertIn("qualified processor", processor["fallback"][0])
        self.assertNotIn("new lot", processor["fallback"][0])
        self.assertEqual(reports["processor"]["actions"]["commitments"]["material"]["alternative"],
                         processor["fallback"])
        self.assertEqual(len(observed["air"]["changed"]), 5)
        lamp = {t["id"]: t["taskId"] for t in supply(reports["air"])["tasks"]}
        phone = {t["id"]: t["taskId"] for t in supply(self.phone["air"])["tasks"]}
        self.assertEqual(set(lamp), {"lane", "arrival"})
        for check in lamp:
            self.assertNotEqual(lamp[check], phone[check])
