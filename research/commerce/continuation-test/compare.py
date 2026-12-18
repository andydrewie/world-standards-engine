"""Display audit deltas only. Does not replace frozen answers or blind scores."""
from hashlib import sha256
import json
import lzma

from score import load


def diagnostics(archive, version):
    with lzma.open(archive, "rt") as stream:
        entries = list(map(json.loads, stream))
    for entry in entries:
        assert entry["version"] == version
        assert entry["sha256"] == sha256(entry["wire"].encode()).hexdigest()
    return {x["name"]: x for x in entries}


def views(first, second):
    after = second["report"]
    review = after.get("review", {})
    return dict(initial=first["report"].get("handoff"), replay=after.get("handoff"),
                operatorRoleDisputes=review.get("operatorRoleDisputes"),
                knownAfterExpiry=review.get("knownAfterExpiry"))


def main():
    old, rows, first = load("first.jsonl.xz")
    new, _, second = load("repaired.jsonl.xz")
    changes = {}
    probes = {}
    missing = {}
    for row in rows:
        name = row["name"]
        before, after = first[name], second[name]
        if before["code"] != after["code"] or before["report"].get("handoff") != after["report"].get("handoff"):
            changes[name] = views(before, after)
        if row["kind"].endswith("-probe"):
            probes[name] = dict(views(before, after), exitFirst=before["code"], exitReplay=after["code"])
        if row["kind"] == "decision" and not row["expected"]["matched"]:
            missing[name] = {r["id"]: r["admission"] for r in after["report"]["observations"]}
    extra = diagnostics("first-follow.jsonl.xz", old["version"])
    replay = diagnostics("repaired-follow.jsonl.xz", new["version"])
    assert sorted(extra) == sorted(replay)
    check = {}
    for name in extra:
        left, right = extra[name], replay[name]
        assert left["wire"] == right["wire"]
        check[name] = views(dict(report=json.loads(left["stdout"])), dict(report=json.loads(right["stdout"])))
    report = dict(first=old["version"], replay=new["version"], main_and_probe_route_changes=changes,
                  restored_rows=missing, disputes=probes, follow_up=check)
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
