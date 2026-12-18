"""Exploratory probes after the key was unblinded. Never included in the primary counts."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import sys

from histories import digest, filestack
from run import LABELS, pretty, submitted
import worksheet


def summarize(report):
    current = report["current"]
    return {
        "onItsOwn": LABELS[current["handoff"]], "history": LABELS[report["handoff"]],
        "localHolds": current["blocking"], "localGaps": current["open"],
        "earlierHolds": report["blockingHistory"], "earlierGaps": report["openHistory"],
        "against": {str(c["prior"]["revision"]): LABELS[c["handoff"]] for c in report["comparisons"]},
    }


def diagnose(assess):
    details, packets, examples = {}, {}, {}
    histories = list(submitted())
    for case, request, register in histories:
        if case.startswith("X") or case == "F10":
            continue
        for x, ref in zip(request["packets"], register, strict=True):
            packets[ref] = x
            examples.setdefault(ref, []).append(case + "." + str(x["proposal"]["revision"]))
        if case not in ("B03", "E01", "E07", "F05"):
            continue
        snapshots = []
        for length in range(1, len(register) + 1):
            excerpt = {**request, "packets": request["packets"][:length]}
            report = assess(excerpt, register[:length])
            snapshots.append(summarize(report))
        details[case] = {"timeline": snapshots, "fullReportSha256": digest(report)}
        if case == "F05":
            amended = deepcopy(request["packets"])
            release = amended[2]
            records = [r for r in release["links"] if r["id"] == "priority"]
            records += [r for r in release["evidence"] if r["link"] == "priority"]
            for r in records:
                del r["scope"]["entities"]["related.other-bank"]
            for length in (3, 4):
                req, reg = filestack(*amended[:length])
                details[case]["alternate" + str(length)] = {
                    "requestSha256": digest(req), "assessment": summarize(assess(req, reg))}
    differences = {}
    counts = Counter()
    for ref, packet in packets.items():
        raw = assess({"version": "merchant-history/1", "packets": [packet]}, [ref])
        current = raw["current"]
        sheet = LABELS[worksheet.decide([packet])["handoff"]]
        merchant = LABELS[current["handoff"]]
        counts[sheet + merchant] += 1
        if sheet != merchant:
            differences[ref] = {"occurrences": examples[ref], "sheet": sheet, "standalone": merchant,
                                "currentHolds": current["blocking"], "currentGaps": current["open"]}
    return {"classification": "after unblinding, outside the score",
            "timelines": details, "uniquePackets": len(packets),
            "sheetThenMerchant": counts, "packetDifferences": differences}


if __name__ == "__main__":
    sys.path.insert(0, str(Path.cwd()))
    from wse.commerce.history_review import assess
    print(pretty(diagnose(assess)), end="")
