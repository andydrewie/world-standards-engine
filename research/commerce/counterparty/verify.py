"""Replay public projections, archived regression witnesses and current synthetic assessments.

With no arguments this reads only the local checkout. Optional raw files belong
outside the repository. Replayed assessments require the commerce executable.
"""
import argparse
from copy import deepcopy
from datetime import datetime
import gzip
import json
from pathlib import Path
import re

import incumbent
import lineage
import register
import stress
from register import HERE, ROOT, check, compact, digest, read

PINS = {
    "first.json": "d45c2aed34746a324a151123029cd7a2df80fda43fb97a98a5a0e1eed99dcc0e",
    "first.txt": "677d8cbc4e30403a80209fd530adbcb65cada2ef38c045e9084021635b86325d",
    "probe-v1.py": "22a96249a022184961e17805f31dc606b7788f85bdad0918979c56f3922945ad",
    "receipt-v1.py": "2c1b856757941a7470d6186ddffebdeda0c906a0860786a6da247a2242f3fc53",
    "sources.json": "57ad7f1673684d00e84cefa89e41eb6ad8f8c639f2af6a4ed0f0623d2b8e5b0b",
    "crosswalk.json": "36495ed41930ffc25d8cd5da92d1da892ac50cfcbd49c51a7826a8bec082a6d8",
    "score.json": "07e1babe46524ed1e8a95d33bc509fb78b5d6d2d5473f41acd645715d622e90b",
    "lineage-score.json": "6ae0650ce0eadedb2af3722e8e7541952aaaa4b01f62d16ffe39009080e4dd0a",
    "incumbent-score.json": "8594f4d1b3d41712d93d28ee263a782317eed5f17578dc7a63b2d03df1b8ffe1",
}
HISTORY = {
    "advance": "45cfc4f661d3193ac9686068e3993b7458abcd547ea7f8563570e962c31fe1e6",
    "export": "390f59f46bf5c2facb87cd0b16de340c853ad0b95033a52c6268e73ef9156251",
}


def ledger(originals):
    data = read(HERE / "sources.json")
    files = {}
    for path, pin in data["files"].items():
        check(digest((ROOT / path).read_bytes()) == pin, "changed upstream file " + path)
        files[path] = read(ROOT / path)
    check(len(data["fresh"]) == 20 and len(data["inherited"]) == 29, "receipt count")
    for key, entry in data["fresh"].items():
        check(entry["authorityKey"] in data["authorities"] and key == entry["id"], "authority")
        check(entry["url"].startswith("https://") and entry["scope"] and entry["locator"], "source scope")
        check(entry["bytes"] > 0 and re.fullmatch("[a-f0-9]{64}", entry["sha256"]), "source size or digest")
        check(datetime.fromisoformat(entry["retrievedUtc"]).date().isoformat() == data["observed"],
              "observation date")
        if originals:
            f = originals / (key + ".gz")
            contents = gzip.decompress(f.read_bytes()) if f.exists() else (originals / (key + ".html")).read_bytes()
            check(len(contents) == entry["bytes"] and digest(contents) == entry["sha256"], "original " + key)
    for key, entry in data["inherited"].items():
        value = files[entry["file"]]
        if entry["select"] == "sources/id":
            value, = (s for s in value["sources"] if s["id"] == key)
        else:
            for part in entry["select"].split("/"):
                value = value[part]
        check(value["url"] == entry["url"] and value[entry["timeBasis"]] == entry["observed"],
              "upstream receipt " + key)
        check(value.get("sha256", value.get("entryPointSha256")) == entry["sha256"], "upstream digest")
    check(data["fresh"]["tsm"]["sha256"] == data["inherited"]["tsmc-20f-pdf-fy2025"]["sha256"],
          "issuer document mismatch")
    return {"fresh": 20, "inherited": 29, "gleifResponses": 78, "checkedOriginals": bool(originals)}


def archive():
    for name, pin in HISTORY.items():
        check(digest((ROOT / "cases/commerce/v1" / (name + ".json")).read_bytes()) == pin, "v1 fixture")
    p = read(ROOT / "cases/commerce/v1/advance.json")
    first = read(HERE / "first.json")
    check(first["probe"] == PINS["probe-v1.py"] and first["stdoutMatched"]
          and first["stdoutSha256"] == PINS["first.txt"], "v1 transcript")
    calls = first["calls"]
    check(len(calls) == 18 and not any(any(row["permissions"].values()) for row in calls), "v1 permissions")
    def request(index, x):
        check(digest(compact(x)) == calls[index]["requestSha256"], "v1 input " + str(index))

    for i, k, v in ((0, "account", "A2"), (2, "amountMinor", 3400000), (4, "invoice", "I2"),
                    (6, "contract", "K2"), (8, "beneficiary", "affiliate"), (11, "seller", "affiliate"),
                    (13, "buyer", "other-bank")):
        request(i, p)
        edited = deepcopy(p)
        proposal = edited["proposal"]
        proposal["revision"] = 2
        (proposal if k in proposal else proposal["roles"])[k] = v
        request(i + 1, edited)
    # Reconstruct the original private replacement example without evaluating
    # under the current policy or filling any absent historical fields.
    a = next(e for e in p["evidence"] if e["link"] == "account" and e["role"] == "verifier")
    a["value"] = False
    p["evidence"].append(dict(a, id="v3", source="r3", value=True,
                              issuer="other", origin="other-root", recordedOn="2026-12-05"))
    request(16, p)
    p["evidence"].append(dict(a, id="v2", source="r2", access="private", value=None,
                              recordedOn="2026-12-10", supersedes=[a["id"]]))
    request(17, p)
    check([calls[i]["handoff"] for i in (3, 10, 16, 17)] ==
          ["human-review", "human-review", "hold-proposal", "human-review"], "archived failure changed")
    return dict(version=first["evaluatorCommit"], archivedCalls=len(calls), reconstructedRequests=16,
                historicalEvaluatorRerun=False)


def verify(originals=None, api_originals=None):
    for name, pin in PINS.items():
        check(digest((HERE / name).read_bytes()) == pin, "changed archive " + name)
    sources = ledger(originals)
    sources["checkedApiOriginals"] = bool(api_originals)
    public = register.verify(api_originals)
    archived = archive()
    reports = {}
    for filename, module in (("score", stress), ("lineage-score", lineage), ("incumbent-score", incumbent)):
        result = module.run()
        check(not result["failures"], "case failures " + str(result["failures"]))
        check(result == read(HERE / (filename + ".json")), "changed results " + filename)
        reports[filename] = result
    subjects = reports["score"]
    return {
        "sources": sources, "crosswalk": public, "historical": archived,
        "fieldDecisions": subjects["scope"]["linkDecisions"], "scope": subjects["scope"]["scores"],
        "transferCases": len(subjects["transfers"]), "intakeTests": len(subjects["trust"]["tests"]),
        "disclosedRoots": reports["lineage-score"]["counts"],
        "lineageControls": len(reports["lineage-score"]["controls"]),
        "incumbentPairs": len(reports["incumbent-score"]["paired"]),
        "incumbentAdditional": len(reports["incumbent-score"]["legacyOnly"]),
        "status": "Matched local records and expected synthetic outcomes. No permission or legal clearance.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="local raw bodies of the 20 fresh sources")
    parser.add_argument("--original-dir", type=Path, help="local raw bodies of the 78 GLEIF observations")
    args = parser.parse_args()
    print(json.dumps(verify(args.source_dir, args.original_dir), indent=2, ensure_ascii=False))
