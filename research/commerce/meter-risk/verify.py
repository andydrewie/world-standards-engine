"""Offline regression and independent arithmetic checks. Run with python -B verify.py."""
from dataclasses import replace
from decimal import Decimal
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
import json

import assess as experiment
from assess import challenge, limits, need


def prior():
    # Load the fixed conventional decimal rule only after checking the local file.
    experiment.read("study.py")
    spec = spec_from_file_location("reference_environment", experiment.SOURCE / "study.py")
    reference = module_from_spec(spec)
    spec.loader.exec_module(reference)
    return reference


def same_data(packets, result):
    reference = prior()
    records = [reference.parse_case(r) for r in reference.records("sites.csv")]
    base = json.loads(experiment.read("results.json"))["constructed_sites"]
    need(len(records) == len({r["id"] for r in records}) == 16, "case count")
    checks = boundaries = 0
    for channel, packet in packets.items():
        old = base[channel]
        new = result["fixedTruth"]["100"][channel]
        need(old["combined"]["exceptions"] == new["challenged"], "baseline flags")
        need(old["additional_to_counts"] == new["energyOnly"], "count overlap")
        need(old["illustrative_increment_to_count_check"]["usd"] == new["laborUSD"], "cost")
        for r in records:
            x = packet[r["id"]]
            altered = dict(r, truth_active=-1, actual_w=-1, actual_aux=-1, actual_other=-1, design=None)
            need(x == experiment.admitted(altered, channel), "truth reached decision")
            info = reference.case_inputs(r, channel)
            need(x.status == info["status"] and x.count == info["count"], "access")
            if x.status != "admitted":
                need(x.meter is x.watts is x.aux is x.other is None, "meter leakage")
            # Full basis-point grid. Re-evaluate the pinned spreadsheet rule in decimal kWh.
            for bp in range(8000, 11001):
                if x.watts is not None:
                    info["minimum"] = Decimal(x.watts * bp) / Decimal(10000)
                need(challenge(x, Fraction(bp, 10000)) == reference.conventional(info),
                     "decimal comparison " + r["id"])
                checks += 1
            if limits(x) is None:
                continue
            # Exact equalities and points on either side, including non-grid ties.
            cutoff = Fraction(*limits(x))
            step = Fraction(1, 1_000_000)
            need(not challenge(x, cutoff - step) and not challenge(x, cutoff)
                 and challenge(x, cutoff + step), "strict exclusion " + r["id"])
            boundaries += 1
    return checks, boundaries


def probes(packets, result):
    c, d = packets["C"], packets["D"]
    need(experiment.upgrades(packets) == ["E03", "E05", "E09", "E16"], "changed channels")
    need(experiment.focused(c) == {"E03", "E09", "E16"}, "focused coverage")
    need(not challenge(replace(d["E05"], other=4440))
         and challenge(replace(d["E05"], other=4441)), "other-load tie")
    need(not challenge(c["E09"]) and challenge(d["E09"]), "independence")
    need(not challenge(replace(d["E16"], aux=2250))
         and challenge(replace(d["E16"], aux=2249)), "supply tie")
    need(not challenge(d["E15"], Fraction(4001, 4000))
         and challenge(d["E15"], Fraction(100026, 100000)), "first mistaken challenge")
    need(not challenge(replace(d["E02"], watts=None)), "unwarranted floor")
    safe = result["safeFloorByMaximumOverstatementPct"]
    need(safe["5"]["D"]["correct"] == 6 and safe["6"]["D"]["correct"] == 5, "safe floor")
    need(not challenge(d["E16"], 1 / (1 + Fraction(9, 151))), "exact risk limit")
    twin = result["circularity"]
    for w in twin["worlds"]:
        need(w["devices"] * 50 + w["actualOtherKWh"] == 44000, "world balance")
    need(twin["improperChallengeIfAccepted"] and not twin["improperChallengeFromClaim"]
         and not twin["challengeWithoutIndependentDeduction"], "circularity control")
    need([w["warrantedFloorPossible"] for w in twin["worlds"]] == [True, False], "world difference")


def economics(result):
    outcomes = result["fixedTruth"]
    expected = {"100": (3, 0, 6, 0, 740, 10), "101": (4, 1, 7, 2, 880, -130),
                "105": (4, 4, 7, 5, 880, -130)}
    for pct, (tp_c, fp_c, tp_d, fp_d, cost, net) in expected.items():
        row = outcomes[pct]
        need((row["C"]["correct"], len(row["C"]["false"]), row["D"]["correct"],
              len(row["D"]["false"])) == (tp_c, fp_c, tp_d, fp_d), pct)
        delta = row["DminusC"]
        need(delta["costWithDelayUSD"] == cost
             and delta["netUSDByUsefulDecisionCountStartingAtZero"][-1] == net, "net " + pct)
    for row in [*outcomes.values(), *result["safeFloorByMaximumOverstatementPct"].values()]:
        for ch, comparison, requests in (("D", "DminusC", 16), ("focused", "focusedMinusC", 3)):
            state, delta = row[ch], row[comparison]
            new = set(state["challenged"]) - set(row["C"]["challenged"])
            need(state["bothCountAndMeter"] == ["E07"] and "E07" not in new, "duplicate finding")
            need(sorted(new) == delta["new"] and len(new) == delta["caseDays"], "delay overlap")
            need(delta["laborUSD"] == 20 * requests + 90 * len(new), "incremental labor")
            need(delta["costWithDelayUSD"] == 20 * requests + 140 * len(new), "delay cost")
            k = len(delta["surviveRecheck"])
            price = delta["minimumWholeCentsEachForGainIfAllDistinct"]
            if k:
                need(k * (price - 1) <= 100 * delta["costWithDelayUSD"] < k * price,
                     "strict break-even")
            else:
                need(price is None, "no marginal benefit")
    for scale, trials in result["partialAccess"].items():
        need(len(trials) == len({tuple(t["received"]) for t in trials}) == 16, "scenario coverage")
        for t in trials:
            gains = set(t["received"]) - {"E03"}
            exceptions = set(t["received"]) if scale == "101" else gains
            need(gains == set(t["validated"]) and exceptions == set(t["new"]), "receipt accounting")
            need(t["bestCaseNetUSD"] == 250 * len(gains) - 320 - 140 * len(exceptions), "scenario net")


if __name__ == "__main__":
    observed = experiment.report()
    need(experiment.encode(observed) == (experiment.HERE / "results.json").read_text(encoding="utf-8"),
         "saved sensitivity output differs")
    panels, _, _ = experiment.data()
    n, ties = same_data(panels, observed)
    probes(panels, observed)
    economics(observed)
    scenarios = sum(map(len, observed["partialAccess"].values()))
    failed = observed["fixedTruth"]["101"]
    best = failed["DminusC"]["netUSDByUsefulDecisionCountStartingAtZero"][-1]
    print(f"{len(panels['C'])} constructed sites, {n:,} decimal comparisons, {ties} strict thresholds, "
          f"{scenarios} receipt scenarios.")
    print(f"With 1% overstatement C has {len(failed['C']['false'])} false challenge "
          f"and D has {len(failed['D']['false'])}. Incremental best case is USD {best}.")
