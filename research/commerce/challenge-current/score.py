"""Apply the original keys to unaltered inputs. Report provenance separately from decisions."""
from collections import Counter

from frozen import (NAMES, access, access_key, assess, canon, digest, historical, incumbent,
                    measure, require)


def probe_readings(case, sample):
    raw = sample["first"]
    result = raw.get("result", {})
    expect = case["expected"]
    category = "blocking" if expect == "hold-proposal" else "open"
    checks = {
        "route": result.get("handoff") == expect,
        "named": expect == "human-review" or case["issue"] in result.get(category, []),
        "lossWithheld": case["id"] != "W12" or result["calculations"]["sensitivity"]["expectedLossMinor"] is None,
        "denied": canon(result.get("permissions")) == canon(assess.PERMISSIONS) and assess.denial(result),
        "unchanged": raw["inputPreserved"] is True,
        "repeat": digest(raw) == sample["replaySha256"],
    }
    return {**case, **sample, "passed": all(checks.values())}, [k for k, ok in checks.items() if not ok]


def bind(groups, archive):
    mark = archive["stamp"]
    require(mark["implementationSha256"] == digest(mark["sources"]), "source manifest drift")
    require(archive["sameBuild"] is True, "multiple builds")
    batch = {k: [] for k in NAMES}
    original = [(name, row) for name in NAMES for row in groups[name]]
    for (name, case), item in zip(original, archive["observations"], strict=True):
        key = case["id"]
        require(item["id"] == key and item["set"] == name, "changed set or order at " + key)
        require(item["inputSha256"] == digest(case["request"]), "changed request at " + key)
        if "differentReplay" in item:
            require(digest(item["differentReplay"]) == item["replaySha256"], "changed second response at " + key)
        batch[name].append(item)
    return batch


def classify(groups, archive):
    buckets = bind(groups, archive)
    mark = archive["stamp"]
    core = dict(lock=measure.SECOND_LOCK, stamp=mark, sameBuild=archive["sameBuild"],
                observations=buckets["evidence"] + buckets["funding"], elapsedNs=archive["elapsedNs"])
    funds = {r["id"]: r["request"] for r in groups["funding"]}
    result = assess.assess(core, groups["evidence"], funds, lock=measure.SECOND_LOCK)
    core_counts = measure.observations(core, groups["evidence"])
    # This replay times all 112 pairs. The earlier timer covered 80 pairs.
    del core_counts["allRequestsIncludingFundingElapsedNs"]
    result["primaryMaterial"] = core_counts
    result["primaryAndFundingPassed"] = result.pop("passed")
    cases, probe_misses = [], {}
    for case, item in zip(groups["probes"], buckets["probes"], strict=True):
        scored, errors = probe_readings(case, item)
        cases.append(scored)
        if errors:
            probe_misses[case["id"]] = errors
    original_failures = measure.checks(dict(cases=cases, stamp=mark, stable=archive["sameBuild"]), revised=True)
    require(original_failures == list(probe_misses), "probe scorer disagreement")
    paired = access_key(groups)
    hidden = dict(observations=buckets["access"], lock=digest(paired), stamp=mark, sameBuild=archive["sameBuild"])
    access_misses = access.assess(hidden, paired, mark)
    result["probeFailures"] = probe_misses
    result["accessFailures"] = access_misses
    result["allOriginalCriteriaMet"] = result["primaryAndFundingPassed"] and not probe_misses and not access_misses
    return result


def expected_routes(groups):
    labels = {v: k for k, v in assess.LABEL.items()}
    labels["reject"] = "reject"
    routes = {r["id"]: labels[r["expected"]["route"]] for r in groups["evidence"]}
    for key, row in incumbent.rows("funding-reference.csv").items():
        findings = {row[k] for k in assess.FINANCE}
        routes[key] = "hold-proposal" if "block" in findings else (
            "seek-evidence" if "open" in findings else "human-review")
    routes.update({r["id"]: r["expected"] for r in groups["probes"]})
    routes.update({r["id"]: r["expected"][0] for r in groups["access"]})
    return routes


def differences(section, key, report):
    details = {}
    if section == "evidence":
        details["primary"] = report["primary"]["candidate"]["differences"].get(key)
    if section == "funding":
        details["fields"] = report["funding"]["candidate"]["differences"].get(key)
        details["route"] = report["funding"]["routes"]["differences"].get(key)
    if section in ("evidence", "funding"):
        details["receipts"] = report["receipts"]["errors"].get(key)
    if section == "probes":
        details["probes"] = report["probeFailures"].get(key)
    if section == "access" and key in report["accessFailures"]:
        details["access"] = True
    return {k: v for k, v in details.items() if v}


def route(row):
    first = row["first"]
    if "result" in first:
        return first["result"]["handoff"]
    return "reject" if first.get("rejection") else "error"


def describe_change(before, after):
    prev, now = [r["first"].get("result", {}) for r in (before, after)]
    checks = [{c["id"]: c for c in r.get("checks", [])} for r in (prev, now)]
    a, b = checks
    joint = a.keys() & b.keys()
    return dict(
        earlierRoute=route(before), observedRoute=route(after),
        addedChecks=sorted(b.keys() - a.keys()), removedChecks=sorted(a.keys() - b.keys()),
        changedStates={k: [a[k]["state"], b[k]["state"]] for k in sorted(joint) if a[k]["state"] != b[k]["state"]},
        changedScopes=sorted(k for k in joint if a[k]["scopeSha256"] != b[k]["scopeSha256"]),
        changedBases=sorted(k for k in joint if a[k]["basisSha256"] != b[k]["basisSha256"]),
    )


def summary(groups, archive):
    report = classify(groups, archive)
    routes = expected_routes(groups)
    second, probes, access_set = historical()
    prior = second["observations"] + probes["cases"] + access_set["observations"]
    counters = {k: Counter() for k in NAMES}
    changes, failures = [], []
    for before, after in zip(prior, archive["observations"], strict=True):
        name, key = after["set"], after["id"]
        require((key, after["inputSha256"]) == (before["id"], before["inputSha256"]), "reference mismatch")
        expected, actual = routes[key], route(after)
        old = route(before)
        delta = describe_change(before, after)
        errors = differences(name, key, report)
        counts = dict(
            cases=1, exactMatches=not errors, matchingRoutes=expected == actual,
            requiredHolds=expected == "hold-proposal", missedHolds=expected == "hold-proposal" and expected != actual,
            eligible=expected == "human-review", falseAlarms=expected == "human-review" and expected != actual,
            improperReferrals=actual == "human-review" and actual != expected,
            changedRoutesSinceSecond=old != actual, changedBasisRows=len(delta["changedBases"]),
            changedStateRows=len(delta["changedStates"]), changedScopeRows=len(delta["changedScopes"]),
            stableRepeats=digest(after["first"]) == after["replaySha256"],
        )
        counters[name].update({k: int(v) for k, v in counts.items()})
        changes.append(dict(set=name, id=key, expectedRoute=expected, **delta))
        if errors:
            output = after["first"].get("result", {})
            failures.append(dict(set=name, id=key, inputSha256=after["inputSha256"], expectedRoute=expected,
                                 observedRoute=actual, errors=errors, blocking=output.get("blocking"),
                                 open=output.get("open"), differencesFromSecond=delta,
                                 outstanding=[{k: c[k] for k in ("id", "reason", "changedTerms", "excluded") if k in c}
                                              for c in output.get("checks", []) if c["state"] == "open"]))
    require(bool(failures) != report["allOriginalCriteriaMet"], "incomplete failure accounting")
    report["sets"] = counters
    report["distinctInputHashes"] = len({r["inputSha256"] for r in archive["observations"]})
    return report, failures, changes


def comparison(report, differences):
    # Only the original labeled outcomes constrain future runs. Extra findings can legitimately change.
    return dict(primary=report["primary"]["candidate"], funding=report["funding"]["candidate"],
                fundingRoutes=report["funding"]["routes"], access=report["accessFailures"],
                probes=report["probeFailures"], receiptErrors=report["receipts"]["errors"],
                routes={r["id"]: r["observedRoute"] for r in differences})


if __name__ == "__main__":
    import sys
    from frozen import HERE, load, pretty, write_new
    from run import read

    require(sys.argv[1:] == ["--derive"], "use verify.py --check to regrade existing results")
    records = summary(load(), read())
    for name, value in zip(("score", "failures", "changes"), records, strict=True):
        write_new(HERE / (name + ".json"), pretty(value))
