"""Independent small-instance enumeration for the invented queue and economic thresholds."""
from copy import deepcopy
from datetime import date
from itertools import permutations, product
import json
from unittest import TestCase
from unittest.mock import patch

from research.commerce.incumbents import evidence, model


def capacity(channels, lag, staff):
    # All job permutations and all ways to assign each job to a reviewer, in June 2025.
    best = 0
    for order in permutations(range(len(channels))):
        for assignment in product(range(staff), repeat=len(order)):
            free = [0] * staff
            ready = 0
            for name, officer in zip(order, assignment, strict=True):
                date_available = {"D": 4, "C": 7}[channels[name]]
                free[officer] = max(date_available, free[officer]) + lag
                ready += free[officer] <= 8
            best = max(best, ready)
    return best


class IncumbentComparison(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.summary, cls.rows = model.calculate()
        cls.plans = cls.summary["schedules"]

    def test_coverage_count_upper_bound_and_fees(self):
        self.assertEqual(40, len(self.plans))
        for name, sched in self.plans.items():
            letters, lag, staff = name.split("-")
            self.assertEqual(capacity(letters, int(lag), int(staff)), len(sched["canRequestOn"]), name)
            self.assertEqual(15000*letters.count("C")+23000*letters.count("D"), sched["lookupMinor"])
            self.assertTrue(all(date.fromisoformat(v) <= date(2025, 6, 8) for v in sched["canRequestOn"].values()))

    def test_mirrored_reference_cannot_create_an_extra_job_or_fee(self):
        controls = model.inputs()["incumbents/assumptions.json"]
        x = self.summary["singleOrder"]
        self.assertEqual((4, 3), (self.summary["referenceCount"], self.summary["independentOrders"]))
        for name, sched in self.plans.items():
            letters, lag, staff = name.split("-")
            args = (letters, int(lag), int(staff), x)
            self.assertEqual(sched, model.schedule(["one","two","three"], *args))
            self.assertEqual(sched, model.schedule(controls["ordersInReferenceOrder"]*3, *args))
        with self.assertRaises(ValueError):
            model.schedule(controls["ordersInReferenceOrder"], "DDDD", 2, 1, x)

    def test_matched_access_and_alternative_staffing(self):
        self.assertEqual({"one":"2025-06-06","two":"2025-06-08"}, self.plans["DDC-2-1"]["canRequestOn"])
        self.assertEqual(self.plans["DDD-2-1"]["canRequestOn"], self.plans["DDC-2-1"]["canRequestOn"])
        # Identical coverage by the deadline does not imply identical completion dates.
        a, b = self.plans["DDD-2-2"]["canRequestOn"], self.plans["DDD-1-1"]["canRequestOn"]
        self.assertEqual(set(a), set(b))
        self.assertNotEqual(a, b)
        for name, amount in (("same-file", 0), ("extra-officer", 0), ("versus-two", -8000)):
            group = [r for r in self.rows if r["pair"] == name]
            self.assertEqual(24, len(group))
            self.assertEqual({amount}, {r["endpointNetMinor"] for r in group})
            self.assertEqual({amount}, {r["zeroGainMinor"] for r in group})

    def test_shared_demand_and_unknown_eligibility(self):
        def cell(key, capacity, mask):
            return next(r["endpointNetMinor"] for r in self.rows if
                        (r["pair"], r["capacity"], r["eligible"]) == (key, capacity, mask))
        self.assertEqual(-24000, cell("all-upgrades", 0, "111"))
        self.assertEqual(9_976_000, cell("all-upgrades", 1, "111"))
        self.assertEqual(19_976_000, cell("all-upgrades", 3, "111"))
        self.assertEqual(-16000, cell("versus-one", 1, "100"))
        self.assertEqual(9_984_000, cell("versus-one", 1, "010"))
        self.assertEqual(-24000, cell("one-day-queue", 1, "111"))
        self.assertEqual(0, cell("one-day-method", 1, "111"))
        self.assertEqual(10_000_000, cell("one-day-method", 1, "001"))
        self.assertEqual(-10_000_000, cell("slower-method", 1, "001"))

    def test_every_signed_net_and_break_even_from_changing_order_proceeds(self):
        self.assertEqual(192, len(self.rows))
        self.assertEqual(192,len({(r["pair"],r["capacity"],r["eligible"]) for r in self.rows}))
        for row in self.rows:
            pair = self.summary["comparisons"][row["pair"]]
            limit = row["thresholdPerChangeMinor"]
            for gain in (0, 1, 10_000_000, *(range(max(0,limit-1),limit+2) if limit is not None else [])):
                cash = []
                for key in ("baseline", "candidate"):
                    work = self.plans[pair[key]]
                    money = -work["lookupMinor"]
                    available = row["capacity"]
                    for order, yes in zip(("one","two","three"), row["eligible"], strict=True):
                        if available and yes == "1" and order in work["canRequestOn"]:
                            available -= 1
                            money += gain
                    cash.append(money)
                net = cash[1] - cash[0]
                if gain == 0:
                    self.assertEqual(net, row["zeroGainMinor"])
                if gain == 10_000_000:
                    self.assertEqual(net, row["endpointNetMinor"])
                    self.assertEqual(net if net>=0 else None, row["maximumFurtherPremiumMinor"])
                if limit is None:
                    self.assertEqual("always" if net >= 0 else "never", row["rule"])
                else:
                    self.assertEqual(net >= 0, gain >= limit if row["rule"] == "at-least" else gain <= limit)

    def test_future_information_and_authority_refused(self):
        settings = model.inputs()["incumbents/assumptions.json"]
        actual = model.option.summary("receipt", "2025-06-08", baseline="C")
        for path, value in [
            (("permissions","execute"), True),
            (("comparison","actualBenefitMinor"), 1),
            (("capital","verifiedAvoidableMinor"), 0),
            (("assumptions","amendmentRightEstablished"), True),
            (("conditions","D","firstSignalOn"), "2025-06-09"),
            (("conditions","A","firstSignalOn"), "2025-06-09"),
        ]:
            changed = deepcopy(actual)
            target = changed
            for field in path[:-1]:
                target = target[field]
            target[path[-1]] = value
            with patch.object(model.option, "summary", return_value=changed), self.assertRaises(ValueError):
                model.one_order(settings)
        self.assertIsNone(self.summary["actualBenefitMinor"])
        self.assertFalse(self.summary["operationalAuthority"])

    def test_newer_documentation_is_separate(self):
        sources = evidence.verify()
        self.assertEqual((22,31), (sources["sources"],sources["passages"]))
        self.assertEqual(14, len(sources["availableByJanuary30"]))
        self.assertEqual(["BILL"], sources["addedThroughApril9"])
        records = json.loads(evidence.SOURCES.read_bytes())["records"]
        self.assertTrue(all(x["knownBy"] > "2025-06-08" for x in records if x["id"] in {"ERP","PAN","POD","AZURE"}))
