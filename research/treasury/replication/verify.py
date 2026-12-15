"""Check the independent treasury measurements offline against the public predictions."""

import argparse
from collections import Counter
from hashlib import sha256
import gzip
import json
import lzma
from pathlib import Path

from ..challenge import capture, compare, continuity_score, score
from ..challenge.frozen import fingerprint as digest

HERE = Path(__file__).resolve().parent
METHODS = HERE / "methods"
RECORDS = HERE / "records"
BUYER = HERE.parent / "crosscheck"
RECEIVER = HERE.parent / "receiver"
RIGHTS = dict(approve=False, execute=False, publish=False)


def require(value, why):
    if not value:
        raise ValueError(why)


def checksum(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    data = path.read_bytes()
    if path.suffix == ".xz":
        data = lzma.decompress(data)
    elif path.suffix == ".gz":
        data = gzip.decompress(data)
    return json.loads(data)


def challenge():
    """Regrade all pairs, including the archived discrepancies and the second reading."""
    evidence = HERE.parent / "challenge/evidence"
    changes = []
    for interface in ("route", "treasury", "continuity"):
        runs = read(RECORDS / f"{interface}.json.xz")
        for name, archive in runs.items():
            report = read(evidence / f"{name}.json")
            retained = report.pop("retained", None)
            scorer = continuity_score if interface == "continuity" else score
            require(report == scorer.score(archive), name)
            if retained:
                path = evidence / retained["file"]
                failures = report["failures"] if interface == "continuity" else report["frozen"]["errors"]
                samples = [s for s in archive["samples"] if s["id"] in failures]
                require(checksum(path) == retained["sha256"], path)
                require(digest(capture.load(path)) == digest(dict(archive, samples=samples)), name)
            original = report.get("frozen", report)["metrics"]["exact"]
            print(name, "original agreement", original["count"], "/", original["denominator"])
        changes.append(compare.compare(*(runs[key] for key in sorted(runs))))
    require(changes == read(evidence / "comparison.json"), "Cross-build differences")


def receipt(reply, request, stamp):
    require(score.receipt_valid(reply, request), "Wrong request or receipt digest")
    require(reply["permissions"] == RIGHTS and score.clean(reply), "Unexpected authority")
    require(score.receipt_valid(reply["base"], request["request"]), "Native receipt")
    execution = reply["execution"]
    require(execution["binarySha256"] == stamp["files"][".lake/build/bin/wse-treasury"], "Wrong guard")
    for module, value in execution["buyerModules"].items():
        require(value == stamp["files"][f"wse/{module}.py"], module)


def inspect_buyer(result, request, stamp):
    if "error" in result:
        require(set(result) == {"version", "error", "message"} and result["version"] == "treasury-error/1"
                and result["error"] in {"terms", "file", "controls", "input"}, "Bad buyer rejection")
        return {"handoff": "reject", "error": result["error"]}
    receipt(result, request, stamp)
    findings = result["base"]["native"]["findings"]
    require([f["evaluation"] for f in findings] == ["satisfied"] * 12, "Native status")
    require(result["historicalOnly"] is (result["handoff"] == "reassess"), "History")
    names = ("party-ownership party-restrictions party-account party-contract party-provider "
             "capital-intent capital-liquidity capital-stress capital-delegation capital-independence "
             "capital-concentration capital-recovery").split()
    states = {k: "block" if k in result["blocking"] else "open" if k in result["open"] else "supported"
              for k in names}
    require(len(result["checks"]) == 12 and {i["id"]: i["state"] for i in result["checks"]} == states,
            "Buyer findings")
    files = [dict(ref=d["ref"], reviewer=d["reviewer"], reason=d["reason"], recordedOn=d["recordedOn"],
                  sha256=digest(d)) for d in request["dossiers"] if d["recordedOn"] <= request["request"]["cutoff"]]
    require(result["reviewedFiles"] == files, "Lost buyer file")
    return dict(handoff=result["handoff"], status=result["status"], owner=result["owner"][0],
                **{k: sorted(result[k]) for k in ("blocking", "open", "staleReasons")})


def buyer_metrics(rows):
    def count(condition, when=lambda r: True):
        considered = [r for r in rows if when(r)]
        return [sum(1 for r in considered if condition(r)), len(considered)]

    def expectation(row):
        return row["expected"]["handoff"]

    def response(row):
        return row["observed"]["handoff"]

    def missing(key):
        expected = [(r, target) for r in rows for target in r["expected"].get(key, [])]
        return [sum(target not in r["observed"].get(key, []) for r, target in expected), len(expected)]

    return {
        "exact": count(lambda r: not r["differences"]),
        "handoff": count(lambda r: "handoff" not in r["differences"]),
        "missedBlocks": missing("blocking"),
        "missedOpen": missing("open"),
        "falseReferrals": count(lambda r: response(r) == "human-review", lambda r: expectation(r) != "human-review"),
        "wrongClearances": count(lambda r: expectation(r) != "human-review", lambda r: response(r) == "human-review"),
        "wrongHolds": count(lambda r: response(r) == "hold-proposal",
                            lambda r: expectation(r) not in ("reject", "hold-proposal")),
        "missedHolds": count(lambda r: response(r) != "hold-proposal", lambda r: expectation(r) == "hold-proposal"),
        "evidenceRequests": count(lambda r: response(r) == "seek-evidence", lambda r: expectation(r) != "reject"),
        "missedReassessment": count(lambda r: response(r) != "reassess", lambda r: expectation(r) == "reassess"),
        "invalidAccepted": count(lambda r: "handoff" in r["differences"], lambda r: expectation(r) == "reject"),
        "authority": count(lambda r: r["granted"]),
        "replayFailures": count(lambda r: "replay" in r["differences"]),
        "mutations": count(lambda r: "mutation" in r["differences"]),
    }


def buyer_run(suite, run, archive, inputs, lock):
    start, end = archive["before"], archive["after"]
    require(lock["freezeUTC"] < start["timeUTC"] <= end["timeUTC"], "Buyer timing")
    for stamp in (start, end):
        require(stamp["fixedSHA256"] == checksum(BUYER / f"{suite}.json"), "Buyer freeze")
        require(stamp["runnerSHA256"] == checksum(METHODS / "replay.py"), "Buyer runner")
    rows = archive["results"]
    for case, request, pair, row in zip(lock["cases"], inputs, archive["responses"], rows, strict=True):
        key = case["id"]
        require(key == row["id"] == pair["id"] and digest(request) == case["inputSha256"], key)
        require(row["expected"] == case["expectation"] and row["group"] == case["group"], key)
        for attempt, stamp in (("first", start), ("repeat", end)):
            # One module changed during the first role run, between the two a15 calls.
            changed = suite == "roles" and run == "first" and key == "a15-known-guarantor-owner"
            result = pair[attempt]
            require(digest(result) == row[attempt], key)
            observed = inspect_buyer(result, request, stamp if changed else start)
            require(observed == row["observed"] and not row["granted"], key)
        expected = case["expectation"]
        alternative = expected.get("acceptable", {})
        if observed["handoff"] == alternative.get("handoff"):
            expected = dict(alternative, status="investigate", blocking=[], staleReasons=[])
        differences = [k for k in ("handoff", "status", "open", "blocking", "staleReasons")
                       if k in expected and observed.get(k) != expected[k]]
        if changed:
            edits = compare.differences(pair["first"], pair["repeat"])
            require(set(edits) == {"/digest", "/execution/buyerModules/treasury_party"}, key)
            differences.append("replay")
        else:
            require(row["first"] == row["repeat"], key)
        require(differences == row["differences"], key)
        if "checks" in result:
            refs = {ref for item in result["checks"] if item["state"] == "block" for ref in item["refs"]}
            require(set(expected.get("witness", [])) <= refs, key)
    metrics = {k: buyer_metrics([r for r in rows if r["group"] == k])
               for k in ("policy", "trust", "integrity", "interpretation")}
    metrics.update(all=buyer_metrics(rows), sameEvaluators=start["files"] == end["files"])
    require(metrics == read(BUYER / f"{suite}-{run}.json"), f"{suite} {run} metrics")
    print(suite, run, "exact", metrics["all"]["exact"], "differences", [r["id"] for r in rows if r["differences"]])


def buyers():
    hashes = set()
    for suite in ("main", "roles"):
        lock = read(BUYER / f"{suite}.json")
        inputs = read(BUYER / f"{suite}.json.gz")
        require(checksum(METHODS / f"prepare_{suite}.py") == lock["program"], "Buyer builder")
        runs = read(RECORDS / f"{suite}.json.xz")
        for run in ("first", "archived", "revised"):
            buyer_run(suite, run, runs[run], inputs, lock)
        require([r["first"] for r in runs["first"]["results"]] ==
                [r["first"] for r in runs["archived"]["results"]], "Isolated first attempts")
        hashes.update(digest(data) for data in inputs)
    require(len(hashes) == 66, "Duplicate request")


def transfer_metrics(pairs):
    """Recompute the transfer rates after matching every response and invocation path."""
    outcomes = [(c["expected"]["handoff"], row["actual"]) for c, row in pairs]

    def count(test, when=lambda expected: True):
        sample = [(a, b) for a, b in outcomes if when(a)]
        return [sum(test(a, b) for a, b in sample), len(sample)]

    def disagreement(channel):
        hashes = [row["hashes"] for _, row in pairs if channel in row["hashes"]]
        return [sum(h["api"] != h[channel] for h in hashes), len(hashes)]

    return dict(
        expected=dict(Counter(a for a, _ in outcomes)), actual=dict(Counter(b for _, b in outcomes)),
        exact=count(lambda a, b: a == b),
        falseReferrals=count(lambda a, b: b == "human-review", lambda a: a != "human-review"),
        missedReassessments=count(lambda a, b: b != "reassess", lambda a: a == "reassess"),
        invalidAccepted=count(lambda a, b: b != "reject", lambda a: a == "reject"),
        missedHolds=count(lambda a, b: b != "hold-proposal", lambda a: a == "hold-proposal"),
        wrongHolds=count(lambda a, b: b == "hold-proposal", lambda a: a not in ("hold-proposal", "reject")),
        apiCliDisagreement=disagreement("cli"), apiDirectDisagreement=disagreement("direct"),
        pairedDisagreement=disagreement("repeat"), processDisagreement=disagreement("process"),
        granted=[sum(row["exposed"] for _, row in pairs), len(pairs)],
    )


def transfers(run, archive, inputs, lock):
    start, end = archive["before"], archive["after"]
    require(lock["frozen"] < start["utc"] <= end["utc"], "Transfer timing")
    for stamp in (start, end):
        require(stamp["program"] == checksum(METHODS / "evaluate.py"), "Receiver runner")
        require(stamp["expected"] == checksum(RECEIVER / "expected.json"), "Receiver freeze")
    saved = read(RECORDS / f"{run}-saved.json.gz")
    require(saved.keys() == inputs.keys(), "Missing saved record")
    reasons = 0
    for label, prior in saved.items():
        receipt(prior, inputs[label], start)
        work = [item["id"] for matter in prior["followUp"]["matters"] for item in matter["reasons"]]
        require(Counter(work) == Counter(prior["blocking"] + prior["open"] + prior["manualSources"]), label)
        require(prior["historicalOnly"] == prior["followUp"]["historicalOnly"], label)
        reasons += len(work)
    outputs = read(RECORDS / f"{run}-responses.json.gz")
    require(all(digest(v) == key for key, v in outputs.items()), "Receiver output fingerprint")
    pairs = list(zip(lock["cases"], archive["results"], strict=True))
    payments = {}
    for case, row in pairs:
        key = case["id"]
        require(key == row["id"] and case["category"] == row["category"], key)
        channels = {"api", "cli", "repeat"}
        if case["subprocess"]:
            channels.add("process")
        if not case["statementNullFile"]:
            channels.add("direct")
        hashes = row["hashes"]
        require(set(hashes) == channels and len(set(hashes.values())) == 1, key)
        result = outputs[hashes["api"]]
        actual, wanted = result.get("handoff", "reject"), case["expected"]
        require(actual == row["actual"] and not row["exposed"], key)
        require(row["differences"] == ([] if actual == wanted["handoff"] else ["handoff"]), key)
        require(result.get("error") == row["error"] and result.get("staleReasons", []) == row["actualReasons"], key)
        if actual == "reject":
            require(set(result) == {"error", "version", "message"} and result["version"] == "treasury-error/1", key)
            require(wanted["error"] is None or result["error"] == wanted["error"], key)
            continue
        prior = saved[case["saved"]]
        require(result["digest"] == digest({k: v for k, v in result.items() if k != "digest"}), key)
        require(result["permissions"] == RIGHTS and result["historicalOnly"] is (actual == "reassess"), key)
        require(result["savedResultSha256"] == prior["digest"] and result["reviewedOn"] == case["on"], key)
        require(result["savedHandoff"] == prior["handoff"] and result["savedStatus"] == prior["status"], key)
        require(row["savedSha256"] == digest(prior) and result["requestSha256"] == digest(inputs[case["request"]]), key)
        require(result["statementSha256"] == (digest(case["statement"]) if case["statement"] else None), key)
        require(all(prior[k] == result[k] for k in ("blocking", "open", "manualSources", "cutoff",
                                                     "actionDate", "fileSha256", "requestSha256")), key)
        if wanted["handoff"] != "reject":
            require(sorted(result["staleReasons"]) == wanted["reasons"], key)
        if run == "revised":
            payments[key] = result["savedPayment"]
    metrics = {k: transfer_metrics([p for p in pairs if p[0]["category"] == k])
               for k in ("document", "integrity", "contract", "trust")}
    metrics.update(all=transfer_metrics(pairs), sameSources=start["files"] == end["files"],
                   summaryRecords=len(saved), summaryReasons=reasons)
    require(metrics == read(RECEIVER / f"{run}.json"), "Transfer scores")
    print("receiver", run, "exact", metrics["all"]["exact"],
          "differences", [row["id"] for _, row in pairs if row["differences"]])
    return payments


def receivers():
    lock = read(RECEIVER / "expected.json")
    inputs = read(RECEIVER / "requests.json.gz")
    require(lock["builderSha256"] == checksum(METHODS / "prepare_receiver.py"), "Receiver builder")
    require(lock["requestFingerprints"] == {k: digest(v) for k, v in inputs.items()}, "Transfer requests")
    runs = read(RECORDS / "receiver.json.xz")
    transfers("first", runs["first"], inputs, lock)
    payments = transfers("revised", runs["revised"], inputs, lock)

    terms = read(RECORDS / "payment-expected.json")
    identities = read(RECORDS / "receipt-expectations.json")
    report = read(RECORDS / "dated-results.json")
    require(report["expectedSha256"] == checksum(RECORDS / "receipt-expectations.json"), "Identity freeze")
    require(report["sourceSha256"] == checksum(RECORDS / "revised-responses.json.gz"), "Dated replies")
    require(report["cases"] == list(payments), "Dated cases")
    for key, fields in payments.items():
        require(fields == terms["raised" if key in identities["raisedCases"] else "first"], key)
    require(sum(map(len, payments.values())) == report["allNineFields"] == 234, "Payment fields")
    probes = read(RECORDS / "boundary-results.json")
    require(probes["program"] == checksum(METHODS / "boundaries.py"), "Amount runner")
    require(probes["source"] == checksum(RECORDS / "payment-expected.json"), "Amount freeze")
    require(probes["receiver"] == runs["revised"]["before"]["files"]["wse/treasury_recheck.py"], "Receiver")
    for case, row in zip(terms["boundaries"], probes["cases"], strict=True):
        require(row["id"] == case["id"] and row["exact"] and row["handoff"] == case["handoff"], case["id"])
        require(row["savedPayment"] == {**terms["raised"], **case["fields"]} and row["permissions"] == RIGHTS,
                case["id"])

    wanted = read(RECORDS / "rollover-expected.json")
    old = read(RECORDS / "rollover-results.json")
    require(old["script"] == checksum(METHODS / "rollover.py"), "Rollover runner")
    require(wanted["cases"] == sorted(inputs) == [case["name"] for case in old["cases"]], "Old receipts")
    previous = read(RECORDS / "first-saved.json.gz")["ready"]["execution"]["buyerModules"]
    require(old["current"] == read(RECORDS / "revised-saved.json.gz")["ready"]["execution"]["buyerModules"],
            "Rollover build")
    require(old["changedModules"] == sorted(k for k in previous if previous[k] != old["current"][k])
            and old["changedModules"], "Evaluator unchanged")
    for row in old["cases"]:
        require(row["exact"] and row["code"] == wanted["expected"]["error"]
                and row["handoff"] == wanted["expected"]["handoff"], row["name"])
    require(old["exact"] == [len(inputs)] * 2 and probes["exact"] == [len(probes["cases"])] * 2, "Supplement")
    print("dated payment fields", report["allNineFields"], "amount probes", probes["exact"],
          "earlier receipts rejected", old["exact"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Also regenerate the buyer and transfer experiments")
    args = parser.parse_args()
    for line in (HERE / "SHA256SUMS").read_text().splitlines():
        value, name = line.split("  ", 1)
        require(checksum(HERE / name) == value, name)
    challenge()
    buyers()
    receivers()
    if args.live:
        from .rerun import rerun
        rerun()


if __name__ == "__main__":
    main()
