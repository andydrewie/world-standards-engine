"""Offline, synthetic scope and trust experiments. No network or stateful actions."""
from __future__ import annotations

from copy import deepcopy
from datetime import date
from itertools import product
import json
import sys
from pathlib import Path

from register import HERE, ROOT, check, digest, read

sys.path.insert(0, str(ROOT))
from wse.commerce.engine import compare, evaluate
from wse.commerce.examples import document, example, observation
from wse.commerce.wire import sha

TESTS = {
    "stress.json": "087406322b5e588770f00d18027b0d9e27daba98f2f85a57646e198b639b97f3",
    "trust.json": "66f7c4183e29296e75d013720e66825d42d04a315f4fb2a941bfae8665e6ae4d",
}


def run_transfer(label):
    p = example("advance")
    account = observation(p, "account")
    claim = observation(p, "account", "claimant")
    if label.startswith("third-party-") or label in ("changed-with-verified-mandate", "same-group-only"):
        p["proposal"]["revision"] += 1
        p["proposal"]["roles"]["beneficiary"] = "affiliate"
        p["terms"]["collectionBasis"] = {
            "third-party-direct": "direct", "third-party-denied": "denied",
        }.get(label, "mandate")
        # Creating explicitly fictional records is a fixture operation only. In
        # this one case the older ownership and mandate files are left intact.
        keys = ["screening", "identity", "account", "collection", "exposure"] if label == "same-group-only" else None
        document(p, keys=keys, issue="2026-12-15")
    elif label in ("private-replacement", "non-fact-replacement", "later-replacement",
                   "named-replacement", "named-withdrawn"):
        account["value"] = False
        replacement = dict(account, id="v2", source="r2", value=True,
                           recordedOn="2026-12-10", supersedes=[account["id"]])
        if label in ("private-replacement", "non-fact-replacement", "later-replacement"):
            p["evidence"].append(dict(account, id="v3", source="r3", value=True,
                                      issuer="other", origin="other-root", recordedOn="2026-12-05"))
        if label == "private-replacement":
            replacement.update(access="private", value=None)
        elif label == "non-fact-replacement":
            replacement.update(kind="forecast")
        elif label == "later-replacement":
            replacement.update(recordedOn="2026-12-16")
        elif label == "named-withdrawn":
            replacement.update(withdrawnOn="2026-12-15")
        p["evidence"].append(replacement)
    elif label in ("reused-origin", "reused-source"):
        field = label.split("-")[1]
        account[field] = claim[field]
    elif label == "common-examiner":
        account["reviewer"] = claim["reviewer"] = "shared-reviewer"
    elif label == "wrong-signer":
        r = observation(p, "collection")
        r["reviewer"] = r["issuer"]
    elif label == "counterparty-changed":
        p["proposal"]["revision"] += 1
        next(e for e in p["entities"] if e["id"] == "maker")["country"] = "TW"
    elif label == "adverse-and-gap":
        p["evidence"] = [r for r in p["evidence"] if r["link"] != "ownership"]
        account["value"] = False
    elif label == "reversal":
        initial = deepcopy(p)
        p["proposal"].update(revision=2, account="OTHER-ACCOUNT")
        check("account" in compare(initial, p)["current"]["open"], "initial mismatch lost")
        restored = deepcopy(initial)
        restored["proposal"].update(revision=3)
        p = restored
    else:
        raise ValueError("unknown trial")
    result = evaluate(p)
    check(not any(result["permissions"].values()), "unexpected permission")
    return {
        "case": label, "handoff": result["handoff"], "blocking": result["blocking"],
        "open": result["open"], "requestSha256": result["requestSha256"],
    }


def test_scope(tests):
    baseline = example(tests["action"])
    check(baseline["policyId"] == tests["policy"], "unexpected research version")
    codes = {k: symbol for k, symbol in zip(tests["links"], "OMCA", strict=True)}
    trials = []
    for path, value, expected in tests["edits"]:
        p = deepcopy(baseline)
        parts = path.split(".")
        if parts[0] == "entity":
            item = next(e for e in p["entities"] if e["id"] == parts[1])
        else:
            item = p
            for part in parts[:-1]:
                item = item[part]
        check(item[parts[-1]] != value, "no-op change")
        item[parts[-1]] = value
        p["proposal"]["revision"] = 2
        # Only the original assertions are supplied. No relinking or new opinions.
        report = compare(baseline, p)
        states = {r["id"]: r["state"] for r in report["current"]["checks"]}
        changed = "".join(codes[k] for k in codes if states[k] == "open")
        check(all(states[k] in {"supported", "open"} for k in codes), "unexpected state")
        check(changed == "".join(codes[k] for k in codes if k not in report["retainedSupport"]),
              "difference report mismatch for " + path)
        check(not any(report["permissions"].values()), "unexpected permission")
        trials.append({"field": path, "expected": expected, "observed": changed,
                       "requestSha256": sha(p)})
    n = len(trials) * len(codes)
    truth = {(t["field"], c) for t in trials for c in t["expected"]}
    measured = {(t["field"], c) for t in trials for c in t["observed"]}
    # A separate mechanical checklist, spelled out column by column instead of by edit.
    people = {"buyer", "seller", "payer", "beneficiary"}
    parties = {"proposal.roles." + p for p in people} | {"entity.maker.country", "proposal.order"}
    checklists = {
        "O": {"proposal.roles." + p for p in people | {
            "consignee", "owner", "operator", "endUser", "controller", "financier"}}
             | {"entity.maker.country", "entity.customer.group", "proposal.order"},
        "M": parties | {"proposal.contract", "proposal.intent", "terms.limitMinor"},
        "A": parties | {"proposal.contract", "proposal.account", "proposal.amountMinor", "proposal.invoice"},
    }
    checklists["C"] = checklists["A"] | {"terms.collectionBasis"}
    checklist = {(f, c) for c, fields in checklists.items() for f in fields}
    all_links = {(t["field"], c) for t in trials for c in codes.values()}
    methods = {"reuse-all": set(), "refresh-all": all_links, "field-checklist": checklist,
               "merchant/2": measured}
    scores = {m: {"staleRetentions": len(truth - found), "unnecessaryReopens": len(found - truth)}
              for m, found in methods.items()}
    return {"tests": trials, "linkDecisions": n, "shouldReopen": len(truth),
            "shouldRetain": n - len(truth), "scores": scores}


def roots(nodes, key, previous=frozenset()):
    """unknown lineage is None. A listed original has an explicit empty parent list."""
    if key in previous or nodes.get(key) is None:
        return None
    if nodes[key] == []:
        return {key}
    parents = [roots(nodes, k, previous | {key}) for k in nodes[key]]
    if None in parents:
        return None
    return set().union(*parents)


def diligence(packet, edit, evidence):
    """Separate pre-intake thought experiment. It never supplies evidence to merchant/2."""
    grant = packet["grant"] | edit
    order = packet["order"]
    effective = date.fromisoformat(packet["effective"])
    if None in grant.values():
        return "incomplete"
    if grant["withdrawn"] or not date.fromisoformat(grant["first"]) <= effective <= date.fromisoformat(grant["last"]):
        return "not-in-force"
    if grant["act"] != "direct-collection":
        return "other-purpose"
    if (grant["principal"], grant["delegate"], grant["payee"]) != (order["seller"], "D", order["payee"]):
        return "other-person"
    if any(grant[k] != order[k] for k in ("order", "account", "currency")):
        return "other-instruction"
    if grant["limit"] < order["amount"]:
        return "over-limit"
    left = roots(packet["nodes"], packet["claim"])
    right = roots(packet["nodes"], evidence)
    if left is None or right is None:
        return "unknown-source"
    return "shared-source" if left & right else "admit"


def test_trust(tests):
    trials = []
    for label, edit, evidence, expected in tests["tests"]:
        observed = diligence(tests, edit, evidence)
        trials.append({"test": label, "expected": expected, "observed": observed})
    # Enumerate *sets* of origins, not issuer strings. A and B are the two
    # mandatory roots of the claim. C is independent. The verifier can use any
    # nonempty subset. Encode each set as one opaque digest in a second run.
    claim = ["A", "B"]
    worlds = []
    for bits in product([False, True], repeat=3):
        verifier = [x for x, live in zip(("A", "B", "C"), bits, strict=True) if live]
        if not verifier:
            continue
        p = example("advance")
        observation(p, "account", "claimant")["origin"] = sha(claim)
        observation(p, "account")["origin"] = sha(verifier)
        report = evaluate(p)
        check(not any(report["permissions"].values()), "unexpected permission")
        worlds.append({"claimantRoots": claim, "verifierRoots": verifier,
                       "disjoint": not set(verifier) & set(claim),
                       "scalarOriginHandoff": report["handoff"]})
    return {"tests": trials, "worlds": worlds,
            "unsafeDigestSubstitutions": sum(not t["disjoint"] and t["scalarOriginHandoff"] == "human-review"
                                             for t in worlds)}


def run():
    for k, v in TESTS.items():
        check(digest((HERE / k).read_bytes()) == v, "changed expectations " + k)
    scenarios = read(HERE / "stress.json")
    result = {"version": "counterparty-experiment/1", "expectationSha256": TESTS,
              "scope": test_scope(scenarios), "transfers": [], "trust": test_trust(read(HERE / "trust.json"))}
    for label, route, issues, _ in scenarios["transfers"]:
        case = run_transfer(label)
        case["matched"] = route == case["handoff"] and set(issues) <= set(case["blocking"] + case["open"])
        result["transfers"].append(case)
    result["failures"] = [x["case"] for x in result["transfers"] if not x["matched"]]
    result["failures"] += [x["field"] for x in result["scope"]["tests"] if x["expected"] != x["observed"]]
    result["failures"] += [x["test"] for x in result["trust"]["tests"] if x["expected"] != x["observed"]]
    return result


if __name__ == "__main__":
    report = run()
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    if report["failures"]:
        raise SystemExit(1)
