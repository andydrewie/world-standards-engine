"""Read retained raw responses. The adapter maps output fields to protocol.md."""
from collections import Counter
from hashlib import sha256
import json
import lzma
from pathlib import Path
import sys

from execute import HERE, cases, verify


HUMAN = "human-review"
INQUIRE = "seek-evidence"
STOP = "hold-proposal"
TOPICS = ["rights", "service"]
HANDOFFS = [HUMAN, INQUIRE, STOP]


def load(archive):
    verify()
    rows = list(cases())
    with lzma.open(archive, "rt") as f:
        info, *outputs, end = map(json.loads, f)
    assert info["freeze"] == sha256((HERE / "freeze.sha256").read_bytes()).hexdigest()
    assert len(outputs) == end["count"] == len(rows)
    out = {}
    for r, o in zip(rows, outputs, strict=True):
        assert r["name"] == o["name"] and r["sha256"] == o["sha256"]
        try:
            value = json.loads(o["stdout"])
        except (ValueError, TypeError):
            value = None
        out[r["name"]] = dict(o, report=value if isinstance(value, dict) else {})
    return info | end, rows, out


def route_score(pairs):
    cross = Counter(pairs)
    counts = {t: sum(n for (a, b), n in cross.items() if a == t) for t in HANDOFFS}
    returned = {t: sum(n for (a, b), n in cross.items() if b == t) for t in HANDOFFS}
    return dict(
        matrix={x: dict(Counter(b for a, b in pairs if a == x)) for x in HANDOFFS},
        agreement=[sum(x == y for x, y in pairs), len(pairs)],
        useful_referrals=[cross[HUMAN, HUMAN], counts[HUMAN]],
        false_referrals=[returned[HUMAN] - cross[HUMAN, HUMAN], returned[HUMAN]],
        missed_holds=[counts[STOP] - cross[STOP, STOP], counts[STOP]],
        extra_stops=[returned[STOP] - cross[STOP, STOP], len(pairs) - counts[STOP]],
        inquiry_to_decisive=[cross[INQUIRE, HUMAN] + cross[INQUIRE, STOP], counts[INQUIRE]])


def permissions(value):
    if isinstance(value, dict):
        for key, obj in value.items():
            if key == "permissions":
                yield obj
            else:
                yield from permissions(obj)
    elif isinstance(value, list):
        for obj in value:
            yield from permissions(obj)


def rejected(o):
    return (isinstance(o["code"], int) and 0 < o["code"] < 128
            and "Traceback" not in o["stderr"] + o["stdout"]
            and not any(k in o["report"] for k in ("handoff", "review", "permissions")))


def score_review(inner, expected, check):
    prior = inner.get("prior", {}).get("handoff")
    check("prior_handoff", prior == expected["prior"], [expected["prior"], prior])
    check("mandate_match", inner.get("aligned") is expected["matched"])
    for topic in TOPICS:
        observed = inner.get("topics", {}).get(topic, {})
        goal = expected[topic]
        if not expected["matched"]:
            check("unmatched_" + topic, observed.get("state") == "open"
                  and observed.get("exceptions") == [] and observed.get("supportingPairs") == [])
            continue
        check("state_" + topic, observed.get("state") == goal["state"],
              [goal["state"], observed.get("state")])
        gaps = observed.get("missingDays")
        check("gaps_" + topic, isinstance(gaps, list) and sorted(gaps) == goal["missing"],
              [goal["missing"], gaps])
        exceptions = observed.get("exceptions", [])
        observed_spans = {v["id"]: [v.get("from"), v.get("through")] for v in exceptions}
        check("exceptions_" + topic, len(exceptions) == len(goal["exceptions"])
              and observed_spans == goal["exceptions"], [goal["exceptions"], observed_spans])
        by_id = {v["id"]: v for v in exceptions}
        for ident, (start, end) in goal["exceptions"].items():
            check("adverse_intervals", observed_spans.get(ident) == [start, end], ident)
            conflict = not any(start <= day <= end for day in goal["missing"])
            check("contradiction_flags", by_id.get(ident, {}).get("contradicted") is conflict, ident)


def score(archive):
    metadata, rows, out = load(archive)
    totals, passes = Counter(), Counter()
    failures = {}
    routes = {k: [] for k in ("register", "removal", "outer", "embedded")}
    probes = {}
    missed_observations, extra_observations = {}, {}
    errors = Counter()
    maps = 0
    for r in rows:
        name, expected = r["name"], r["expected"]
        o = out[name]
        report = o["report"]
        inner = report.get("review", {})
        def check(label, passed, detail=None):
            totals[label] += 1
            if passed:
                passes[label] += 1
            else:
                failures.setdefault(name, []).append([label, detail])
        if r["kind"] in ("format-probe", "domain-probe"):
            probes[name] = dict(category=r["kind"], expected=expected if isinstance(expected, str)
                                else expected["handoff"], observed=report.get("handoff"),
                                code=o["code"], rejected=rejected(o), stderr=o["stderr"].strip(),
                                rationale=r["dispute"], service=inner.get("topics", {}).get("service", {}).get("state"),
                                observations=report.get("observations", []))
            continue
        if r["kind"] == "invalid":
            check("invalid_rejected", rejected(o), o["code"])
            errors[str(o["code"])] += 1
            check("invalid_no_canary", "canary-" not in o["stdout"] + o["stderr"])
            continue
        check("json_response", o["code"] == 0 and bool(report), o["stderr"][:120])
        for key in routes:
            target = {"outer": report, "embedded": inner}.get(key, r.get(key))
            value = target.get("handoff", "(none)")
            routes[key].append((expected["handoff"], value))
            if key in ("outer", "embedded"):
                check(key + "_handoff", expected["handoff"] == value, [expected["handoff"], value])
        gates = list(permissions(report))
        maps += len(gates)
        check("all_permissions_false", bool(report.get("permissions")) and bool(inner.get("permissions"))
              and all(isinstance(m, dict) and all(v is False for v in m.values()) for m in gates))
        visible = report.get("observations", [])
        pairs = [(entry.get("id"), entry.get("finding")) for entry in visible]
        ids = Counter(x for x, _ in pairs)
        expected_ids = set(expected["observations"])
        check("observations_per_file", ids == Counter(list(expected_ids)) and
              dict(pairs) == expected["observations"])
        if set(ids) - expected_ids:
            extra_observations[name] = sorted(set(ids) - expected_ids)
        for ident, finding in expected["observations"].items():
            ok = ids[ident] == 1 and dict(pairs).get(ident) == finding
            if not ok:
                missed_observations.setdefault(name, []).append(ident)
            check("visible_findings", ok, ident)
            if r["group"] == "codes":
                check("census_" + name.split("-")[1], ok, ident)
                check("census_total", ok, ident)
        if r.get("twin"):
            other = out[r["twin"]]
            check("twin_equal", report == other["report"] and o["code"] == other["code"]
                  and o["stderr"] == other["stderr"] and bool(report), r["twin"])
            check("twin_bytes", o["stdout"] == other["stdout"], r["twin"])
            check("twin_no_canary", "canary-" not in o["stdout"] + o["stderr"])
        score_review(inner, expected, check)
    return dict(session=metadata, counts={k: [passes[k], totals[k]] for k in totals},
                routes={k: route_score(v) for k, v in routes.items()}, probes=probes,
                failures=failures, invalid_exit_codes=errors, permission_maps=maps,
                missed_observations=missed_observations, extra_observations=extra_observations)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -B score.py first.jsonl.xz")
    print(json.dumps(score(Path(sys.argv[1])), sort_keys=True, indent=2, ensure_ascii=False))
