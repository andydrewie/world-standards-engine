"""Follow-up to study.py. Compare removals before and after permission and freshness checks."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import json
import sys

from wse.commerce import ledger, scenarios
from wse.commerce.intervention import CONDITIONS
from wse.commerce.wire import need, sha

from .study import FAMILIES, HERE


def file_review(book, when, channel):
    # Recompute a commitment solely for a CONTROLLED alternative world. In a real
    # review the issuer supplies a separately trusted digest. Never repin user edits.
    v = ledger.run(book, sha(book), when, "exporter", channel)
    r = v["report"]
    need(v["matched"] and not any(r["permissions"].values()), "unexpected authority or disagreement")
    return [r["handoff"],r["blocking"],r["open"]]


def forced_inputs():
    rows, totals, divergences = {}, {}, []
    observed = json.loads((HERE/"observations.json").read_text())
    for label,keys in FAMILIES.items():
        counts = Counter()
        data = {}
        for name,params in scenarios.SCENES.items():
            original = scenarios.synthetic(name)
            need(sha(original)==json.loads(scenarios.PIN.read_text())["materials"][name], "case drift")
            altered = deepcopy(original)
            altered["entries"]=[r for r in altered["entries"] if r["key"] not in keys]
            if label == "valuation":
                altered["valuation"] = None
            for channel in CONDITIONS:
                before = file_review(original, params[2], channel)
                after = file_review(altered, params[2], channel)
                tag = name + "/" + channel
                if before[0]!=after[0]:
                    counts["route"]+=1
                if before[1:]!=after[1:]:
                    counts["question"]+=1
                if before!=after:
                    data[tag] = [before,after]
                inner = observed["families"]["changed"][name].get(channel+"."+label, {})
                retained = inner.get("without", before)
                if after != retained:
                    divergences.append(dict(key=tag, group=label, original=before,
                        removedAfterProjection=retained, removedFromLedger=after))
                counts["cells"]+=1
        totals[label] = dict(counts)
        rows[label]=data
    return dict(groups=totals, discrepancies=divergences, changes=rows)


def main():
    result = forced_inputs()
    data = json.dumps(result,sort_keys=True,indent=2)+"\n"
    out = Path(__file__).with_name("effects.json")
    if sys.argv[1:] == ["--check"]:
        need(data == out.read_text(), "structural study has changed")
    else:
        need(not sys.argv[1:],"unknown option")
        with out.open("x") as file:
            file.write(data)
    print(result["groups"],result["discrepancies"])


if __name__ == "__main__":
    main()
