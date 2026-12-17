"""Post-outcome sensitivity only. Never edit or replace an original challenge input or judgment."""
import argparse
from copy import deepcopy
from itertools import product
import lzma

from frozen import (CAPTURED, CORE_FILES, HERE, assess, canon, digest, integrity, load, pretty, require, write_new)
from run import evaluate, historical_checkout, read, save

DIR = HERE / "diagnostic"
LINKS = ("exposure", "priority", "assignment")
FILES = ["diagnostic.py", "diagnostic/observations.json.xz", "diagnostic/requests.jsonl.xz",
         "diagnostic/results.json"]


def expand(link, request):
    """Supply the extra scope explicitly, without asking the evaluator what it wants."""
    proposal = request["proposal"]
    name = link["id"]
    terms, entities = link["scope"]["terms"], link["scope"]["entities"]
    extra = {}
    if name in ("exposure", "assignment"):
        buyer = proposal["roles"]["buyer"]
        extra.update({"roles.buyer": buyer, "contract": proposal["contract"]})
        require("buyer" not in entities, "buyer already present")
        entities["buyer"] = digest(next(r for r in request["entities"] if r["id"] == buyer))
    if name == "exposure":
        extra["invoice"] = proposal["invoice"]
    if name in ("priority", "assignment"):
        extra["$terms.law"] = request["terms"]["law"]
    require(not (extra.keys() & terms.keys()), "would overwrite a filed term")
    terms.update(extra)


def scenario(original, selected, mode):
    """A fresh filing retains all original statements, including the older narrow opinions."""
    q = deepcopy(original)
    for link in q["links"]:
        key = link["id"]
        if key not in selected:
            continue
        expand(link, q)
        for old in original["evidence"]:
            if old["link"] != key or mode == "headers":
                continue
            role = old["role"]
            if mode == "claimants" and role == "verifier":
                continue
            name = f"synthetic-{key}-{role}"
            record = dict(
                id=name, link=key, issuer="author-" + name, origin="source-" + name, source="document-" + name,
                reviewer="panel-" + name, role=role, kind=old["kind"], method=old["method"],
                access="review", disclose="none", recordedOn=q["asOf"], validFrom=q["asOf"],
                validThrough=q["actionDate"], withdrawnOn=None, supersedes=[], scope=deepcopy(link["scope"]),
                limit="Fictional supplemental statement. " + old["limit"], value=True,
            )
            if mode == "dependent":
                record["origin"] = "single-origin-" + key
            if mode == "adverse" and key == "priority" and role == "verifier":
                record["value"] = False
            q["evidence"].append(record)
    require(canon(q["evidence"][:len(original["evidence"])]) == canon(original["evidence"]), "older evidence changed")
    require(all(canon(q[k]) == canon(v) for k, v in original.items() if k not in ("links", "evidence")),
            "non-documentary input changed")
    return q


def inputs(groups):
    old = {r["id"]: r for r in groups["probes"]}
    entries = []
    for number in ("W03", "W06", "W01", "W02"):
        root = old[number]
        configs = []
        if number in ("W03", "W06"):
            for flags in product((0, 1), repeat=3):
                selected = tuple(k for k, flag in zip(LINKS, flags, strict=True) if flag)
                configs.append(("pairs-" + "".join(map(str, flags)), selected))
            configs.extend((mode, LINKS) for mode in ("headers", "claimants", "dependent", "adverse"))
        else:
            configs.append(("pairs-111", LINKS))
        for mode, selected in configs:
            q = scenario(root["request"], selected, mode)
            entries.append(dict(id=number + "-" + mode, request=q, inputSha256=digest(q),
                                baseSha256=root["inputSha256"], mode=mode, expanded=list(selected),
                                addedRecords=len(q["evidence"]) - len(root["request"]["evidence"])))
    return {"diagnostic": entries}


def results(entries, observed):
    require(observed["sameBuild"] is True, "source drift")
    mark = observed["stamp"]
    require(digest(mark["sources"]) == mark["implementationSha256"], "implementation manifest")
    values = []
    for row, seen in zip(entries["diagnostic"], observed["observations"], strict=True):
        name = row["id"]
        require(seen["set"] == "diagnostic" and name == seen["id"], name + " position")
        raw = seen["first"]
        require("differentReplay" not in seen and digest(raw) == seen["replaySha256"], name + " repetition")
        require(raw["inputPreserved"] is True, name + " input mutated")
        response = raw["result"]
        require(response["requestSha256"] == row["inputSha256"] == seen["inputSha256"], name + " binding")
        require(response["digest"] == digest({k: v for k, v in response.items() if k != "digest"}), name + " result")
        require(response["reproducibility"]["implementationSha256"] == mark["implementationSha256"], name + " source")
        require(response["permissions"] == assess.PERMISSIONS and assess.denial(response), name + " permission")
        calc = response["calculations"]
        values.append(dict(
            **{k: v for k, v in row.items() if k != "request"}, route=response["handoff"],
            open=response["open"], blocking=response["blocking"], maximumMinor=calc["maximumMinor"],
            residualMinor=calc["waterfall"]["residualMinor"], acceptedMinor=calc["waterfall"]["acceptedInScenarioMinor"],
            upperBoundMinor=calc["upperBoundMinor"],
            statuses={c["id"]: c["state"] for c in response["checks"] if c["id"] in (*LINKS, "security-limit")},
        ))
    return values


def raw_lines(entries):
    return b"".join(canon(r["request"]) + b"\n" for r in entries["diagnostic"])


def capture(entries, scratch):
    with historical_checkout(scratch) as root:
        outcome = evaluate(entries, confirm_git=True, root=root)
    values = results(entries, outcome)
    DIR.mkdir(exist_ok=True)
    save("diagnostic/observations.json.xz", outcome)
    write_new(DIR / "requests.jsonl.xz", lzma.compress(raw_lines(entries), preset=3))
    write_new(DIR / "results.json", pretty(values))


def check(entries, *, live=False):
    integrity(DIR / "SHA256SUMS", FILES)
    archived = read("diagnostic/observations.json.xz")
    require(archived["verifiedRevision"] == CAPTURED and archived["stamp"] == read()["stamp"], "different target")
    require(raw_lines(entries) == lzma.decompress((DIR / "requests.jsonl.xz").read_bytes()), "request bytes changed")
    values = results(entries, archived)
    require(pretty(values) == (DIR / "results.json").read_bytes(), "changed sensitivity report")
    if live:
        current = evaluate(entries)
        actual = results(entries, current)
        require(canon(actual) == canon(values), "diagnostic responses changed")
        print("Live diagnostic implementation", current["stamp"]["implementationSha256"])
    print("Separate sensitivity observations", len(values))
    for row in values:
        print(row["id"], row["route"], row["open"], row["blocking"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--capture", metavar="SCRATCH")
    p.add_argument("--check", action="store_true")
    p.add_argument("--live", action="store_true")
    args = p.parse_args()
    integrity(HERE / "SHA256SUMS", CORE_FILES)
    records = inputs(load())
    if args.capture:
        capture(records, args.capture)
    else:
        check(records, live=args.live)
