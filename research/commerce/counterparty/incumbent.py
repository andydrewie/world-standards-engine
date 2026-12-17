"""Equivalent narrow questions across two invented policies. No data translation."""
from copy import deepcopy
import json

from register import ROOT, check, digest, read
from stress import document, evaluate, example, observation, sha
from wse import treasury_party as legacy

PINS = {
    "advance-reviewed.json": "e0e735b17eaf973129f7bb26d1c85af23091ac27c3e8da3e5f9c5734c234c643",
    "advance-affiliate.json": "904e58550bf33b49271f532db014d2add0c3e948fe9e8067531b15091584b94e",
}
# The columns here test the specific account and the collection assessment.
# A policy with a separate signed-collection test retains its own evidence.
SAME = {
    "direct": ("supported", "supported"),
    "affiliate": ("supported", "supported"),
    "old-files": ("open", "open"),
    "account-edited": ("open", "open"),
    "one-cent-lower": ("open", "open"),
    "account-denied": ("block", "supported"),
    "account-unknown": ("open", "supported"),
    "no-discharge": ("supported", "block"),
    "missing-collection": ("supported", "open"),
}
RAW = {
    "holder-mismatch": ("accounts", "holderId", "vendor-17", 2, "block"),
    "same-person": ("accounts", "requesterId", "checker-04", 2, "block"),
    "request-channel": ("accounts", "channel", "request", 2, "block"),
    "contact-revoked": ("contacts", "status", "revoked", 2, "block"),
    "contact-too-late": ("contacts", "recordedOn", "2026-12-15", 2, "open"),
    "another-signer": ("mandates", "signerId", "delegate-18", 3, "block"),
    "too-small": ("mandates", "limitMinor", 2499999, 3, "block"),
    "reserved-demand": ("contracts", "secondDemand", "retained", 3, "block"),
    "buyer-exclusion": ("contracts", "collection", "direct", 3, "block"),
    "provider-declined": ("providers", "status", "denied", 4, "block"),
    "missing-exception": ("providers", "status", "exception", 4, "open"),
    "different-controllers": ("ownership", "ownerIds", ["owner-18"], 0, "open"),
    "market-restricted": ("restrictions", "status", "restricted", 1, "block"),
}


def states(target, files):
    rows = legacy.findings(target, files, "2026-12-15", "2026-12-15")
    check([r["id"] for r in rows] == ["party-" + k for k in
            ("ownership", "restrictions", "account", "contract", "provider")], "buyer-party output")
    return [r["state"] for r in rows]


def run():
    folder = ROOT / "research/atlas"
    for name, pin in PINS.items():
        check(digest((folder / name).read_bytes()) == pin, "changed fixture")
    basic = read(folder / "advance-reviewed.json")["context"]["advances"][0]
    third = read(folder / "advance-affiliate.json")
    trials, extra, failures = [], [], []
    for case, expected in SAME.items():
        # Both amounts USD 25,000, both dates 15 December 2026, same directions
        # of evidence. Identifiers and evidence types remain native throughout.
        current = deepcopy(basic if case == "direct" else third)
        data = legacy.example(basic if case == "old-files" else current)
        p = example("advance")
        p["proposal"]["amountMinor"] = 2_500_000
        document(p)
        if case != "direct":
            p["proposal"].update(revision=2, account="ACCOUNT-8")
            p["proposal"]["roles"]["beneficiary"] = "affiliate"
            p["terms"]["collectionBasis"] = "mandate"
            if case != "old-files":
                document(p, issue="2026-12-15")
        if case == "account-edited":
            current["accountToken"] = "vault-03"
            p["proposal"].update(revision=3, account="ACCOUNT-9")
        elif case == "one-cent-lower":
            current["exposure"]["advanceMinor"] -= 1
            p["proposal"]["amountMinor"] -= 1
            p["proposal"]["revision"] += 1
        elif case in {"account-denied", "account-unknown"}:
            data["accounts"][0]["status"] = "denied" if case == "account-denied" else "unknown"
            observation(p, "account")["value"] = False if case == "account-denied" else None
        elif case == "no-discharge":
            data["contracts"][0]["discharge"] = "none"
            observation(p, "collection")["value"] = False
        elif case == "missing-collection":
            data["contracts"], data["mandates"] = [], []
            p["evidence"] = [e for e in p["evidence"] if e["link"] != "collection"]
        old = states(current, data)
        new = evaluate(p)
        check(not any(new["permissions"].values()), "unexpected permission")
        values = {r["id"]: r["state"] for r in new["checks"]}
        actual = [values[k] for k in ("account", "collection")]
        # An opposed verified refusal and a plain block both stop a proposal.
        normalized = ["block" if x == "conflict" else x for x in actual]
        if normalized != old[2:4] or old[2:4] != list(expected):
            failures.append(case)
        trials.append(dict(case=case, buyerPartyAll=old, merchantTwo=actual, handoff=new["handoff"],
                           legacyRequest=sha([current, data]), merchantRequest=sha(p)))
    for name, (group, key, value, index, desired) in RAW.items():
        data = legacy.example(third)
        row = data[group][0]
        check(row[key] != value, "unchanged input")
        row[key] = value
        actual = states(third, data)
        if actual[index] != desired:
            failures.append(name)
        extra.append(dict(case=name, expected=desired, observed=actual[index],
                          clause=index + 1, allStates=actual, legacyRequest=sha([third, data])))
    return dict(version="incumbent-party/1", paired=trials, legacyOnly=extra, failures=failures)


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    if result["failures"]:
        raise SystemExit(1)
