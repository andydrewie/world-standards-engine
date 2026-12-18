"""Generate or verify a complete paired wire example. No historical fixtures are replaced."""
import argparse
from pathlib import Path
import subprocess

from wse.commerce.interface import run
from wse.commerce.wire import canonical, decode, need, sha

BASE = Path(__file__).resolve().parents[3]
CASES = BASE / "cases/commerce"
OUT = CASES / "evidence"


def make_example():
    before = decode((CASES / "export.json").read_bytes())
    after = run("example", name="changed-user")
    change = run("pair", name="changed-user")
    need(change["previous"] == run("demo", name="export"), "base report mismatch")
    need(change["current"] == run("demo", name="changed-user"), "new report mismatch")
    for request, report in ((before, change["previous"]), (after, change["current"])):
        need(sha(request) == report["requestSha256"], "request mismatch")
        need(len(report["checks"]) == 37 and not report["blocking"], "unexpected finding set")
    for report in (change, change["previous"], change["current"]):
        need(sha({k: v for k, v in report.items() if k != "digest"}) == report["digest"], "report hash")
        need(all(v is False for v in report["permissions"].values()), "invalid permission")
    delta = {k: len(change[k]) for k in ("unchanged", "retainedSupport", "reconsidered", "added", "removed")}
    need(list(delta.values()) == [18,17,19,0,0], "unexpected change partition")
    need(change["previous"]["handoff"] == "human-review"
         and change["handoff"] == change["current"]["handoff"] == "seek-evidence"
         and len(change["current"]["open"]) == 18, "example no longer agrees with guide")
    reports = {"export.result.json": change["previous"], "changed-user.request.json": after,
               "changed-user.result.json": change["current"], "change.json": change}
    summary = {"readOnly": True, "fiction": True, "before": "../export.json", "after": "changed-user.request.json",
               "checksPerAction": 37, "beforeHandoff": change["previous"]["handoff"],
               "currentHandoff": change["current"]["handoff"], "comparisonHandoff": change["handoff"],
               "partition": delta, "retainedSupport": change["retainedSupport"], "open": change["current"]["open"],
               "permissions": change["permissions"], "requestSha256": [sha(before),sha(after)],
               "reportDigest": {k: v["digest"] for k,v in reports.items() if "digest" in v}}
    return {**reports, "summary.json": summary}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    a = p.parse_args()
    records = make_example()
    if a.write:
        OUT.mkdir(parents=True, exist_ok=True)
    for name, data in records.items():
        location = OUT / name
        raw = canonical(data) + b"\n"
        if a.write:
            location.write_bytes(raw)
        need(location.read_bytes() == raw, f"example drift in {name}")
    checker = BASE / "research/commerce/consumer/check.mjs"
    for name, request, extra in (("export.result.json", CASES / "export.json", []),
                                 ("changed-user.result.json", OUT / "changed-user.request.json", []),
                                 ("change.json", OUT / "changed-user.request.json",
                                  ["--previous", CASES / "export.json"])):
        subprocess.run(["node", checker, OUT/name, "--expect", records[name]["digest"],
                        "--request", request, *extra, "--challenge", "end-user"], check=True,
                       stdout=subprocess.DEVNULL)
    print("2 requests, 2 decisions, 1 change. Python replay and independent Node reader agree.")
    print("Comparison digest",records["change.json"]["digest"])


if __name__ == "__main__":
    main()
