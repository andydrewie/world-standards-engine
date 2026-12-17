"""Read-only check from the project root. Default includes both historical executions."""
import argparse
import gzip
import json
import os

from capture import replay
from cases import encode
from grade import score
from seal import checked
from snapshot import ORIGINAL, PROTOCOL, HERE, ROOT, hash_bytes

LOCK = "96b07ca5124b6495301fbe4bb583005de5bf7967899d974beef788962618d79d"
REVISED = "fee4df6ce9b1c227059a78bfd77d450611ee3abd"
BUILDS = {
    "first": (ORIGINAL, (), "0b8bcad4bb0c8633d4a7c1a1c2fbc30a7f5e56693ea510b1edfbc7cdf12cb165"),
    "revised": (REVISED, (PROTOCOL,), "46dc85bd3d784d2d1e6aad7db4dd98825bd9ca2ef3c28c887fa0272b056aa8bb"),
}


def observations(tag, execute):
    revision, extra, pin = BUILDS[tag]
    body = gzip.decompress((HERE / f"{tag}.json.gz").read_bytes())
    if hash_bytes(body) != pin:
        raise ValueError("historical evidence changed", tag)
    saved = json.loads(body)
    if saved["revision"] != revision or saved["design"] != LOCK:
        raise ValueError("wrong version", tag)
    if execute:
        print("Replaying", revision, flush=True)
        raw = replay(revision, extra)
        if encode(raw) + b"\n" != body:
            raise ValueError("historical replay changed", tag)
    return saved


def describe(tag, result):
    print(tag, result["revision"][:7])
    for layer in ("merchant", "role", "principal", "slot"):
        counts = result["expectedToObserved"][layer]
        print(f"  {layer:<12}", "  ".join(f"{k} {n}" for k, n in sorted(counts.items())))
    print("  packets with a discrepancy including missing match detail", len(result["discrepancies"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="regenerate and replay both versions (default)")
    mode.add_argument("--records", action="store_true", help="regenerate, verify and rescore saved outputs only")
    parser.add_argument("--case", metavar="NAME", help="also show a selected record's key and observed decisions")
    args = parser.parse_args()
    if not args.records and not os.access(ROOT / ".lake/build/bin/wse-commerce", os.X_OK):
        parser.error("run from the project root with the local commerce kernel built")
    if hash_bytes((HERE / "lock.json").read_bytes()) != LOCK:
        raise ValueError("changed design")
    packets, manifest = checked()
    index = {row["name"]: i for i, row in enumerate(manifest)}
    if args.case and args.case not in index:
        parser.error("case missing from the locked manifest")
    print(len(packets), "packets and conventional judgments verified", flush=True)
    if args.case:
        print(json.dumps(manifest[index[args.case]], ensure_ascii=False, indent=2))
    saved = json.loads((HERE / "scores.json").read_bytes())
    for tag in BUILDS:
        observed = observations(tag, not args.records)
        result = score(observed, packets, manifest)
        if result != saved[tag]:
            raise ValueError("grade changed", tag)
        describe(tag, result)
        if args.case:
            record = observed["observations"][index[args.case]]
            role, outer = record["role"], record["principal"]
            if "error" in role:
                print(record)
            else:
                print(json.dumps(dict(role=role["handoff"], principal=outer["handoff"],
                    earlierIssues=outer["earlierIssues"],
                    issues={k: dict(stop=s["blocking"], query=s["open"]) for k, s in role["slots"].items()
                            if s["blocking"] or s["open"]}), ensure_ascii=False, indent=2))
    print("Historical discrepancies reproduced. Revised discrepancies", len(saved["revised"]["discrepancies"]))


if __name__ == "__main__":
    main()
