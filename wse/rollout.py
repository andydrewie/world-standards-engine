"""Compare two evidence cutoffs across an equipment ledger using the shared decision evaluator."""
import argparse
import json

from .decision import assess, record, shape, text
from .portfolio import day, require
from .records import canonical, digest, index_unique, load

LABELS = {"review-required":"review", "blocked-under-assessed-rules":"blocked",
          "ready-within-assessed-scope":"ready"}


def compare(data):
    shape(data, "dates date entity tools events")
    dates = data["dates"]
    require(isinstance(dates, list) and len(dates) == 2 and
            day(dates[0]) < day(dates[1]) <= day(data["date"]), "Supply two ordered cutoffs before handoff")
    require(isinstance(data["tools"], list) and data["tools"], "No tools")
    tools = index_unique(data["tools"], "tool")
    drafts = {}
    for key, tool in tools.items():
        shape(tool, "id object site")
        require(all(text(v) for v in tool.values()), "Missing tool identity")
        drafts[key] = dict(profile="equipment", date=data["date"], entity=data["entity"],
                           site=tool["site"], owner="Equipment review", object=f'{key} · {tool["object"]}',
                           currency="TWD", exposure=None, cost=None, delayDays=None, dailyCost=None,
                           lowBps=None, highBps=None, records=[])
    require(len({d["object"] for d in drafts.values()}) == len(tools), "Ambiguous equipment identity")
    require(isinstance(data["events"], list), "Supply an event list")
    for e in data["events"]:
        require(e["tool"] in tools, "Unmapped tool")
        name = e["tool"]
        source = {**tools[name], **e}
        shape(e, "tool key state ref recorded" + "".join(f" {k}" for k in ("site", "object") if k in e))
        require(text(source["object"]), "Missing build")
        # Overrides describe the evidence, never a change to the planned equipment.
        d = dict(drafts[name], site=source["site"], object=f'{name} · {source["object"]}',
                 cutoff=e["recorded"])
        event = record(dict(draft=d, **{k: e[k] for k in ("key", "state", "recorded", "ref")}))
        drafts[name]["records"].append(event["record"])
    summaries, reviews = {}, {}
    for key, draft in drafts.items():
        pair = [assess(dict(draft, cutoff=cutoff)) for cutoff in dates]
        left, right = [index_unique(r["checks"], "check") for r in pair]
        diff = [k for k in left if any(left[k][x] != right[k][x] for x in ("state", "fit"))]
        summaries[key] = [*(LABELS[r["status"]] for r in pair), diff]
        reviews[key] = pair
    return dict(ledgerSha256=digest(canonical(data)), dates=dates, summary=summaries, reviews=reviews)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("ledger")
    cli.add_argument("--trace", action="store_true", help="Include both evaluations, evidence refs and build hashes")
    args = cli.parse_args()
    result = compare(load(args.ledger))
    print(json.dumps(result if args.trace else result["summary"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
