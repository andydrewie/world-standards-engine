"""Synthetic adversarial controls across custody, production records and plant sources."""
from copy import deepcopy
from itertools import permutations, product
from unittest import TestCase

from wse.commerce import compare, components, evaluate, operations, schema
from wse.commerce.library import case
from wse.commerce.wire import canonical


def packet(variant="aligned", *, plant=False):
    p = case("inventory")
    p["components"] = components.sample(variant)
    if plant:
        p["operations"] = operations.example()
    return p


def component(report, part="STACK"):
    return next(c for c in report["checks"] if c["id"] == "component-" + part.lower())


def stack(p):
    return p["components"]["lots"][1]


def change_date(p, day):
    p["components"]["producedOn"] = day
    for lot in p["components"]["lots"]:
        for role in ("count", "declaration"):
            lot[role]["recordedOn"] = "2026-11-15"


def net(lot, amount):
    for role in ("declaration", "count"):
        row = lot[role]
        row["received"] = amount + row["rejected"] + row["priorAllocation"]


def split(p, tag, separate=False):
    row = deepcopy(stack(p))
    row["id"] += tag
    for role in ("count", "declaration", "certificate"):
        record = row[role]
        record["id"] += tag
        if role != "certificate":
            record["scope"]["inputLot"] = row["id"]
            if separate:
                record["source"] += tag
                record["roots"] = [name + tag for name in record["roots"]]
    p["components"]["lots"].append(row)
    return row


def materials(p):
    return next(r for r in p["operations"]["records"] if r["family"] == "materials")


class JointProduction(TestCase):
    def test_only_matching_finished_serials_bound_production(self):
        p = packet()
        change_date(p, "2026-11-14")
        result = schema.report(evaluate(p))
        self.assertEqual(result["handoff"], "hold-proposal")
        self.assertEqual(set(result["blocking"]), {"component-die", "component-stack"})
        for part in ("DIE", "STACK"):
            finding = component(result, part)
            self.assertEqual(finding["state"], "conflict")
            self.assertEqual(finding["issues"], ["production-after-commission",
                                                 "production-after-dispatch", "production-after-receive"])
            self.assertTrue({"E-1", "E-2", "E-3"}.issubset(finding["refs"]))
            self.assertEqual(result["components"]["balances"][part]["shortage"], 0)
        self.assertEqual(next(c["state"] for c in result["checks"] if c["id"] == "custody-chain"),
                         "supported")
        # A late document can describe an earlier event.
        change_date(p, "2026-11-11")
        p["custody"]["events"][0]["recordedOn"] = "2026-11-18"
        self.assertIn("production-after-commission", component(evaluate(p))["issues"])
        change_date(p, "2026-11-10")
        same_day = component(evaluate(p))
        self.assertEqual((same_day["state"], same_day["issues"]), ("open", ["same-day-production"]))
        change_date(p, "2026-11-09")
        self.assertEqual(component(evaluate(p))["state"], "supported")

    def test_hidden_or_different_serials_never_supply_a_custody_date(self):
        p = packet()
        change_date(p, "2026-11-14")
        events = p["custody"]["events"]
        p["custody"]["events"] = []
        control = components.evaluate(p)
        for mutation in (dict(access="private"), dict(recordedOn="2026-12-16"), dict(product="AC-9"),
                         dict(lot="OTHER"), dict(quantity=1), dict(serialFirst=1, serialLast=800),
                         dict(recordedOn="2026-11-01")):
            with self.subTest(mutation=mutation):
                p["custody"]["events"] = [dict(e, **mutation) for e in events]
                self.assertEqual(components.evaluate(p), control)
        p["custody"]["events"] = [dict(events[0], site="FAB-2")]
        self.assertEqual(components.evaluate(p), control)
        p["custody"]["events"] = events
        p["custody"]["serialLast"] -= 1
        self.assertEqual(components.evaluate(p), control)

    def test_rewriting_either_half_of_a_date_conflict_requires_review(self):
        old = packet()
        change_date(old, "2026-11-14")
        earlier_build = deepcopy(old)
        earlier_build["components"]["producedOn"] = "2026-10-31"
        later_chain = deepcopy(old)
        for event, day in zip(later_chain["custody"]["events"], ("16", "17", "19"), strict=True):
            event["observedOn"] = event["recordedOn"] = "2026-11-" + day
        for revision in (earlier_build, later_chain):
            change = compare(old, revision)
            self.assertEqual(component(change["current"])["state"], "supported")
            self.assertTrue({"component-die", "component-stack"}.issubset(change["unresolvedHistory"]))
            self.assertEqual(change["handoff"], "hold-proposal")

    def test_alias_cannot_close_shortage_even_with_a_new_declaration(self):
        p = packet("short")
        alias = split(p, "-alias")
        for source in ("doc-DECL-STACK", "another-declaration"):
            alias["declaration"]["source"] = source
            r = schema.report(evaluate(p))
            b = r["components"]["balances"]["STACK"]
            self.assertEqual((component(r)["state"], b["independentlyCounted"], b["possibleMaximum"],
                              b["shortage"], b["shortageAtLeast"]), ("block", 1599, 1599, 1, 1))
            self.assertEqual(b["issues"], ["duplicate-allocation"])
            self.assertTrue(all(c["overlapGroup"] == ["source-STACK", "source-STACK-alias"]
                                for c in r["components"]["claims"] if c["part"] == "STACK"))
        p = packet()
        split(p, "-alias")
        self.assertEqual(component(evaluate(p))["state"], "open")

    def test_separate_split_same_issuers_and_certificate_can_add(self):
        p = packet()
        net(stack(p), 800)
        split(p, "-two", separate=True)
        r = schema.report(evaluate(p))
        self.assertEqual(component(r)["state"], "supported")
        self.assertEqual(r["components"]["balances"]["STACK"]["independentlyCounted"], 1600)
        # Shared provenance without line identifiers cannot establish two disjoint lots.
        other = p["components"]["lots"][-1]
        other["count"]["roots"].append("warehouse-count")
        r = evaluate(p)
        b = r["components"]["balances"]["STACK"]
        self.assertEqual((component(r)["state"], b["independentlyCounted"], b["possibleMaximum"],
                          b["shortage"], b["shortageAtLeast"]), ("open", 800, 1600, None, 0))
        net(other, 799)
        r = evaluate(p)
        b = r["components"]["balances"]["STACK"]
        self.assertEqual((component(r)["state"], b["shortage"], b["shortageAtLeast"]), ("block", None, 1))

    def test_bridging_sources_do_not_depend_on_lot_order(self):
        p = packet()
        net(stack(p), 550)
        bridge = split(p, "-B", separate=True)
        tail = split(p, "-C", separate=True)
        net(tail, 600)
        bridge["count"]["roots"].extend(["warehouse-count", "warehouse-count-C"])
        baseline = None
        for order in permutations(p["components"]["lots"][1:]):
            p["components"]["lots"][1:] = order
            checks, data = components.evaluate(p)
            b = data["balances"]["STACK"]
            self.assertEqual((checks[1]["state"], b["independentlyCounted"], b["possibleMaximum"]),
                             ("open", 600, 1700))
            result = checks, data["claims"], b
            if baseline is None:
                baseline = result
            self.assertEqual(result, baseline)

    def test_quantity_bounds_against_512_exact_unit_unions(self):
        # Three physical units, three claims, every pattern of actual overlap.
        subsets = [{str(i) for i in range(3) if mask & (1 << i)} for mask in range(8)]
        for lots in product(subsets, repeat=3):
            claims = []
            for i, units in enumerate(lots):
                name = f"line-{i}"
                claims.append((dict(inputLot=name, reportedAvailable=len(units)),
                               dict(source=name, received=len(units), rejected=0, priorAllocation=0),
                               {name, *units}))
            # An exact alias adds a document only. All real overlaps are declared.
            clone = deepcopy(claims[0])
            clone[0]["inputLot"] += "-copy"
            issues = []
            lower, upper = components._bounds([*claims, clone], issues)
            actual = len(set().union(*lots))
            self.assertLessEqual(lower, actual)
            self.assertGreaterEqual(upper, actual)
            self.assertEqual(upper, sum(map(len, lots)))
            self.assertIn("duplicate-allocation", issues)

    def test_disqualification_or_missing_certificate_cannot_hide_shortage(self):
        for cert, state in ((dict(qualified=False), "conflict"), (dict(qualified=None), "block"),
                            (dict(site="other-site"), "block"), (None, "block"),
                            (dict(roots=["COUNT-STACK"]), "block")):
            p = packet("short")
            if cert is None:
                stack(p)["certificate"] = None
            else:
                stack(p)["certificate"].update(cert)
            r = evaluate(p)
            self.assertEqual(component(r)["state"], state)
            self.assertEqual(r["components"]["balances"]["STACK"]["shortage"], 1)
            self.assertIn("at least 1", component(r)["explanation"])
        p = packet()
        stack(p)["certificate"]["roots"] = ["COUNT-STACK"]
        self.assertEqual(component(evaluate(p))["issues"], ["self-certification"])

    def test_circular_lot_conflicts_even_for_advance_without_custody(self):
        p = case("advance")
        p["components"] = components.sample()
        stack(p)["id"] = p["proposal"]["lot"]
        for key in ("count", "declaration"):
            stack(p)[key]["scope"]["inputLot"] = stack(p)["id"]
        r = evaluate(p)
        self.assertEqual((component(r)["state"], component(r)["reason"]), ("conflict", "circular-lot"))
        self.assertEqual(r["components"]["balances"]["STACK"]["independentlyCounted"], 0)
        self.assertIsNone(r["components"]["balances"]["STACK"]["shortage"])

    def test_directed_component_dependencies_and_disagreement(self):
        p = packet()
        stack(p)["count"]["roots"] = ["DECL-DIE"]
        r = evaluate(p)
        self.assertEqual(component(r)["issues"], ["common-source"])
        self.assertEqual(component(r, "DIE")["state"], "supported")
        self.assertIn("DECL-DIE", component(r)["refs"])
        stack(p)["count"]["received"] -= 1
        self.assertEqual(component(evaluate(p))["reason"], "inconsistent-quantity")
        p = packet()
        stack(p)["count"]["roots"] = ["COUNT-DIE"]
        p["components"]["lots"][0]["count"]["roots"] = ["COUNT-STACK"]
        r = evaluate(p)
        for key in ("DIE", "STACK"):
            self.assertIn("circular-source", component(r, key)["issues"])
            self.assertEqual(component(r, key)["state"], "open")

    def test_operating_period_is_a_question_without_a_quantity_override(self):
        p = packet(plant=True)
        r = schema.report(evaluate(p))
        self.assertEqual(component(r)["state"], "supported")
        self.assertEqual(r["operations"]["status"], "supported")
        change_date(p, "2026-11-01")
        r = evaluate(p)
        self.assertEqual(component(r)["issues"], ["different-production-period"])
        self.assertEqual((component(r)["state"], r["handoff"]), ("open", "seek-evidence"))
        p["operations"]["records"] = []  # The October assertion remains in the header.
        self.assertEqual(component(evaluate(p))["state"], "open")
        p["operations"]["subject"]["site"] = "FAB-2"
        self.assertEqual(component(evaluate(p))["state"], "supported")
        p = packet("short", plant=True)
        change_date(p, "2026-11-01")
        r = evaluate(p)
        self.assertEqual(component(r)["state"], "block")
        self.assertEqual(r["components"]["balances"]["STACK"]["shortage"], 1)

    def test_linked_operation_names_cannot_supply_both_sides_of_a_count(self):
        for name in ("OBS-MATERIALS", "OP-OBS-MATERIALS", "SOURCE-MATERIALS"):
            p = packet(plant=True)
            stack(p)["count"]["roots"] = [name]
            stack(p)["declaration"]["roots"] = ["RAW-MATERIALS"]
            r = schema.report(evaluate(p))
            b = r["components"]["balances"]["STACK"]
            self.assertEqual((component(r)["state"], b["issues"]), ("open", ["common-source"]))
            self.assertEqual(b["sharedOperations"], ["OBS-MATERIALS"])
            self.assertTrue({"OBS-MATERIALS", "OP-OBS-MATERIALS"}.issubset(component(r)["refs"]))
            self.assertEqual(component(r, "DIE")["state"], "supported")
            self.assertEqual(r["operations"]["status"], "supported")
            self.assertIsNone(b["shortage"])
        stack(p)["count"]["roots"] = ["OTHER"]
        stack(p)["count"]["source"] = "SOURCE-MATERIALS"
        self.assertEqual(component(evaluate(p))["state"], "open")

    def test_shared_derivative_does_not_imply_common_parent(self):
        p = packet(plant=True)
        material = materials(p)
        material["roots"] = ["RAW-STOCKTAKE", "RAW-BOOKS"]
        material["review"]["covers"] = operations.statement_id(material)
        stack(p)["count"]["roots"] = ["STOCKTAKE"]
        stack(p)["declaration"]["roots"] = ["BOOKS"]
        r = evaluate(p)
        self.assertEqual(component(r)["state"], "supported")
        self.assertEqual(r["components"]["balances"]["STACK"]["sharedOperations"], ["OBS-MATERIALS"])
        # One side changes from direct books to the consolidation that reused both inputs.
        stack(p)["declaration"]["roots"] = ["OBS-MATERIALS"]
        self.assertEqual(component(evaluate(p))["issues"], ["common-source"])
        # A count cannot be its own upstream source through an operations record either.
        material["roots"] = ["RAW-DECL-STACK"]
        material["review"]["covers"] = operations.statement_id(material)
        self.assertIn("circular-source", component(evaluate(p))["issues"])

    def test_only_admitted_operating_rows_connect_origins(self):
        p = packet(plant=True)
        stack(p)["count"]["roots"] = ["SOURCE-MATERIALS"]
        stack(p)["declaration"]["roots"] = ["RAW-MATERIALS"]
        earlier = component(evaluate(p))
        self.assertEqual(earlier["state"], "open")
        materials(p)["withdrawn"] = "2026-12-20"
        materials(p)["review"]["withdrawn"] = "2026-12-19"
        self.assertEqual(component(evaluate(p)), earlier)
        omitted = deepcopy(p)
        omitted["operations"]["records"].remove(materials(omitted))
        baseline = component(evaluate(omitted))
        self.assertEqual(baseline["state"], "supported")
        for mutation in ("access", "unknown", "review-later", "stale", "withdrawn"):
            q = deepcopy(p)
            row = materials(q)
            if mutation == "access":
                row["access"] = "withheld"
            elif mutation == "unknown":
                row["known"] = "2026-12-16"
            elif mutation == "review-later":
                row["review"]["known"] = "2026-12-16"
            elif mutation == "stale":
                row["values"]["opening"][0] -= 1
            else:
                row["withdrawn"] = "2026-12-12"
            self.assertEqual(component(evaluate(q)), baseline, mutation)

    def test_hidden_component_rows_do_not_create_new_lineage(self):
        p = packet()
        stack(p)["count"]["roots"] = ["DECL-DIE"]
        die = p["components"]["lots"][0]
        die["declaration"]["access"] = "private"
        r = evaluate(p)
        self.assertEqual(component(r)["state"], "supported")
        self.assertEqual(component(r, "DIE")["state"], "open")
        self.assertIsNone(r["components"]["balances"]["DIE"]["shortage"])
        self.assertNotIn("DECL-DIE", component(r)["refs"])
        self.assertNotIn(b"doc-DECL-DIE", canonical(r["components"]))
        before = components.evaluate(p)
        die["declaration"]["source"] = "withheld"
        die["declaration"]["issuer"] = "another"
        self.assertEqual(components.evaluate(p), before)
        die["declaration"]["access"] = "review"
        die["declaration"]["recordedOn"] = "2026-12-16"
        self.assertEqual(components.evaluate(p), before)

    def test_optional_omission_and_partial_packs(self):
        old = packet("short")
        stack(old)["certificate"]["qualified"] = False
        p = deepcopy(old)
        p["components"] = None
        self.assertEqual(components.evaluate(p), ([], None))
        self.assertIsNone(evaluate(p)["components"])
        change = compare(old, p)
        self.assertEqual(change["removed"], ["component-die", "component-stack"])
        self.assertIn("component-stack", change["unresolvedHistory"])
        self.assertEqual(change["handoff"], "hold-proposal")
        p["components"] = components.sample()
        # A fresh, satisfactory copy carrying the old observation IDs is not a correction.
        change = compare(old, p)
        self.assertEqual(component(change["current"])["state"], "supported")
        self.assertIn("component-stack", change["unresolvedHistory"])
        self.assertEqual(change["handoff"], "hold-proposal")
        p["components"]["lots"] = []
        r = evaluate(p)
        for key in ("DIE", "STACK"):
            self.assertEqual(component(r, key)["state"], "open")
            self.assertIsNone(r["components"]["balances"][key]["shortage"])
        p = packet("short")
        stack(p)["count"] = None
        r = evaluate(p)
        self.assertEqual(component(r)["issues"], ["missing-count"])
        self.assertIsNone(r["components"]["balances"]["STACK"]["possibleMaximum"])
