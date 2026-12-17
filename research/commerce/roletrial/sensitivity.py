"""After the first result only. Keep both frozen judgments and the competing reading visible."""
from copy import deepcopy
import json
from pathlib import Path
import sys

from wse.commerce import parties
from wse.commerce.wire import sha
from . import cases, trial, worksheet

DISPUTE = "dates/unseen-review"
ALTERNATE = "QR" + "R" * 10  # open inquiry outside the ten known slots, merchant ready


def knowable(x):
    """For a comparison of known information only. Orphan references are intentional here."""
    return {**x, **{k: [r for r in x[k] if r["known"] <= x["merchant"]["asOf"]]
                    for k in ("fields", "reviews")}}


def dated_sheet(x):
    # Check all schema constraints first, then work exclusively with the dated extract.
    worksheet.intake(x)
    current = knowable(x)
    ids = {f["id"] for f in current["fields"]}
    day = x["merchant"]["actionDate"]
    unmatched = sorted(r["id"] for r in current["reviews"] if r["target"] not in ids
                       and r["from"] <= day <= r["through"])
    current["reviews"] = [r for r in current["reviews"] if r["target"] in ids]
    result = worksheet.assess(current)
    result["unplacedReviews"] = unmatched
    if unmatched and result["handoff"] == "human-review":
        result["handoff"] = "seek-evidence"
    return result


def open_roles(result):
    return sorted(s for s, v in result["slots"].items() if v["handoff"] == "seek-evidence")


def without_packet_digests(result):
    data = deepcopy(result)
    data.pop("digest", None)
    data.get("reproducibility", {}).pop("requestSha256", None)
    return data


def timing_contrast(packet):
    # Keep r10's existing binding unchanged. Tomorrow's row may match or contradict it.
    other = deepcopy(packet)
    other["fields"][-1]["field"] = "invoice.billTo"
    same = sha(knowable(packet))
    if same != sha(knowable(other)) or sha(packet) == sha(other):
        raise ValueError("contrast does not isolate tomorrow's role")
    contrast = {"sameKnownSha256": same, "packets": [sha(v) for v in (packet, other)]}
    for who, method in (("candidate", parties.assess), ("frozenSheet", worksheet.assess),
                        ("datedSheet", dated_sheet)):
        a, b = [method(deepcopy(v)) for v in (packet, other)]
        contrast[who] = {
            "sameSlots": a["slots"] == b["slots"], "sameOutput": sha(a) == sha(b),
            "sameExceptPacketDigests": without_packet_digests(a) == without_packet_digests(b),
            "open": [open_roles(v) for v in (a, b)],
            "unplaced": [v.get("unplacedReviews") for v in (a, b)],
            "handoffs": [v["handoff"] for v in (a, b)]}
    return contrast


def scope_contrast():
    packet = cases.complete(17)
    target = cases.edit(packet, 5, scope=sha(dict(cases.seed()["proposal"], revision=3)))
    cases.opinion(packet, target, "stop", reviewer="desk-B", origin="credit")
    slot = "work.processor"
    report = parties.assess(packet)
    alternative = worksheet.assess(packet)
    return {"packet": sha(packet), "candidate": report["handoff"], "sheet": alternative["handoff"],
            "candidateHoldReasons": [v["code"] for v in report["slots"][slot]["blocking"]],
            "candidateOpenReasons": [v["code"] for v in report["slots"][slot]["open"]]}


def review(raw):
    """One post hoc alternative changes one slot label, without dropping any case."""
    amended = {}
    for t in cases.suite():
        name = t.group + "/" + t.name
        if name in raw["duplicateExcluded"]:
            continue
        row = raw["rows"][name]
        if row["key"] != t.key():
            raise ValueError("not the original row key")
        if name == DISPUTE:
            timing = timing_contrast(t.file)
        answer, flags, _ = trial.inspect_result(dated_sheet, t.file, t.trace)
        amended[name] = {**row, "key": ALTERNATE if name == DISPUTE else t.key(),
                         "datedSheet": answer, "datedSheetNote": flags}
    if amended.keys() != raw["rows"].keys():
        raise ValueError("denominator mismatch")
    metrics = {arm: trial.summarize(amended.values(), arm, True)
               for arm in ("candidate", "worksheet", "datedSheet")}
    return {"status": "exploratory after unblinding", "rawCandidatePass": raw["methods"]["candidate"]["passes"],
            "changedJudgment": {"case": DISPUTE, "frozen": raw["rows"][DISPUTE]["key"], "alternative": ALTERNATE},
            "timing": timing, "alternateMeasures": metrics, "outOfSampleScopeReading": scope_contrast()}


if __name__ == "__main__":
    print(trial.to_json(review(json.loads(Path(sys.argv[1]).read_bytes()))), end="")

