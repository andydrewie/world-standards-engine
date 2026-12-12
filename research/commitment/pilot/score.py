"""Compare one paired preparation exercise offline. No authentication or adoption claim."""
from datetime import date
from hashlib import sha256
import argparse
import json
from pathlib import Path
import re


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "duplicate JSON key")
    return dict(pairs)


def fields(obj, names):
    require(type(obj) is dict and obj.keys() == set(names.split()), f"expected fields {names}")


def code(value):
    require(type(value) is str and re.fullmatch(r"[A-Za-z0-9_-]{1,48}", value), "expected coded ID")


def day(value):
    require(type(value) is str and date.fromisoformat(value).isoformat() == value, "expected YYYY-MM-DD")
    return value


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def freeze(ref):
    fields(ref, "kind case permission adjudication dispute initial change issues")
    require(ref["kind"] in ("synthetic", "authorized"), "identify study type")
    for field in ("case", "permission", "adjudication", "dispute"):
        code(ref[field])
    issues = ref["issues"]
    require(type(issues) is dict and ref["dispute"] in issues, "identify the disputed issue")
    for key, answer in issues.items():
        code(key)
        fields(answer, "required affected")
        require(all(type(v) is bool or v is None for v in answer.values()), "use true, false or null")
    receipts = {"reference": digest(ref)}
    seen = set()
    prior = ""
    ledger = []
    for stage in ("initial", "change"):
        packet = ref[stage]
        fields(packet, "cutoff additions")
        cutoff, additions = day(packet["cutoff"]), packet["additions"]
        require(prior < cutoff and type(additions) is list and additions, "need two dated packets")
        for record in additions:
            fields(record, "known sha256")
            require(prior < day(record["known"]) <= cutoff, "evidence outside knowledge window")
            mark = record["sha256"]
            require(type(mark) is str and re.fullmatch("[a-f0-9]{64}", mark) and mark not in seen,
                    "invalid or repeated evidence digest")
            seen.add(mark)
        ledger.extend(additions)
        receipts[stage] = digest([ref["case"], cutoff, ledger])
        prior = cutoff
    return receipts


def classify(issues, field, reported):
    require(type(reported) is list and all(type(k) is str for k in reported)
            and len(set(reported)) == len(reported), "provide distinct coded observations")
    for key in reported:
        code(key)
    expected = {k for k, v in issues.items() if v[field] is True}
    negative = {k for k, v in issues.items() if v[field] is False}
    unresolved = issues.keys() - expected - negative
    hits, errors = expected.intersection(reported), negative.intersection(reported)
    return {
        "found": sorted(hits), "missed": sorted(expected - hits),
        "incorrect": sorted(errors), "unsettled": sorted(unresolved),
        "unscoredReports": sorted(set(reported) - hits - errors),
        "outOfRegister": sorted(set(reported) - issues.keys()),
        "foundOfRequired": [len(hits), len(expected)],
        "incorrectOfAdjudicatedReports": [len(errors), len(hits) + len(errors)],
    }


def measure(arm, receipts, issues):
    fields(arm, "initial change warnings reopened prepareMinutes reviseMinutes resolvedMinutes clarity")
    for stage in ("initial", "change"):
        require(arm[stage] == receipts[stage], f"different {stage} packet")
    metrics = {}
    for field in ("prepareMinutes", "reviseMinutes", "resolvedMinutes"):
        n = arm[field]
        require(n is None or type(n) is int and n >= 0, "use nonnegative whole minutes or null")
        metrics[field] = n
    require(arm["clarity"] in (None, "clear", "unclear"), "invalid clarity")
    return dict(metrics, clarity=arm["clarity"],
                prerequisites=classify(issues, "required", arm["warnings"]),
                changeImpact=classify(issues, "affected", arm["reopened"]))


def score(data, expected=None):
    fields(data, "format reference usual assisted followUp")
    require(data["format"] == "wse-pair/1", "unknown format")
    ref = data["reference"]
    receipts = freeze(ref)
    simulation = ref["kind"] == "synthetic"
    if not simulation or expected is not None:
        require(expected == receipts["reference"], "supply independently retained --expect digest")
    arms = {k: measure(data[k], receipts, ref["issues"]) for k in ("usual", "assisted")}
    signals = data["followUp"]
    fields(signals, "sponsor staff access budget request secondPacket")
    for value in signals.values():
        if value is not None:
            code(value)
    require(signals["secondPacket"] != ref["case"], "same proposal cannot count as a return")
    pending = any(m["outOfRegister"] for arm in arms.values()
                  for m in (arm["prerequisites"], arm["changeImpact"]))
    return {
        "case": ref["case"], "kind": ref["kind"], "receipts": receipts,
        "reviewNewReports": pending, "arms": arms,
        "followUp": None if simulation else {k: "reference supplied" if v else "unknown"
                                             for k, v in signals.items()},
        "scope": "One coded comparison. No authentication, adoption or causal inference.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--freeze", action="store_true", help="emit SHA-256 receipts before observation")
    parser.add_argument("--expect", help="previously retained reference SHA-256")
    args = parser.parse_args()
    try:
        data = json.loads(args.file.read_text(encoding="utf-8"), object_pairs_hook=unique)
        result = freeze(data["reference"]) if args.freeze else score(data, args.expect)
        print(json.dumps(result, indent=2))
    except (OSError, TypeError, KeyError, ValueError) as error:
        parser.error(str(error))
