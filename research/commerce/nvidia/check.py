"""Independent expected dates, arithmetic and adverse examples for the NVIDIA history."""
from collections import Counter
from copy import deepcopy
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
import history


def expect(ok, diagnostic):
    if not ok:
        raise AssertionError(diagnostic)


def refused(fn, why):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("accepted " + why)


def check_cutoff(rows, sources, challenge):
    day = challenge["on"]
    result = history.view(rows, sources, day, full=True)
    seen = {event["id"] for event in result["records"]}
    expect(set(challenge.get("present", ())) <= seen, day + " missed observation")
    expect(not seen.intersection(challenge.get("absent", ())), day + " used later evidence")
    for state, marker in (("effective", "reached"), ("future", "future")):
        for eid in challenge.get(state, ()):
            expect(result["effectiveDateMarkers"][eid] == marker, day + " " + eid)
    for flag in ("approval", "authorization", "execution"):
        expect(result[flag] is False, "authority leak on " + day)
    for sid in result["sourceUrls"]:
        expect(sources[sid]["publicOn"] <= day, "later source in early output")
    for row in result["records"]:
        expect(all(sources[p["source"]]["publicOn"] <= day for p in row["evidence"]),
               "invisible citation")
    for calc in result["calculations"].values():
        expect(all(i["event"] in seen for i in calc["inputs"]), "invisible arithmetic input")
    expect(result == history.view(rows, sources, day, full=True), "non-repeatable snapshot")


def check_arithmetic(rows, sources, expected):
    observed = history.view(rows, sources, history.LAST)["calculations"]
    expect(set(expected) == set(observed), "calculation denominator changed")
    for name, ref in expected.items():
        day = date.fromisoformat(ref["from"])
        early = history.view(rows, sources, (day - timedelta(days=1)).isoformat())
        expect(name not in early["calculations"], "premature " + name)
        actual = history.view(rows, sources, day.isoformat())["calculations"][name]
        expect((actual["value"], actual["unit"], actual["knownFrom"]) ==
               (ref["value"], ref["unit"], ref["from"]), name)
    f = {v["id"]: Decimal(v["value"]) for r in rows for v in r.get("figures", [])}
    expect(f["q322Stock"] + f["q322Orders"] == f["q322Charge"] == 702, "2022 charge")
    expect(f["q1Inventory"] + f["q1Orders"] == 4500 and f["q1Charge"] == 4538,
           "rounded versus more precise H20 amount")
    expect(f["q1Gross"] + f["q1Adjustments"] + f["q1Charge"] == f["q1AdjustedGross"] == 31396,
           "adjusted gross profit")
    for key, adjustments in [("q1GAAP", 0), ("q1NonGAAP", 190), ("q1Adjusted", 4728)]:
        pct = 100 * (f["q1Gross"] + adjustments) / f["q1Group"]
        expect(pct.quantize(Decimal("0.1")) == f[key], "basis of " + key)
    expect(f["q1Charge"] + f["q2Release"] == f["h1Net"] == 4358, "issuer's first-half bridge")
    expect(f["q1Group"] == f["q1RecastGroup"] == 44062, "Q1 worldwide control")
    expect(f["q2Group"] == f["q2RecastGroup"] == 46743, "Q2 worldwide control")
    expect(f["q1Group"] + f["q2Group"] == f["h1Group"] == f["h1RecastGroup"] == 90805,
           "first-half worldwide control")
    expect(f["q1BillingCN"] + f["q2BillingCN"] == f["h1BillingCN"] == 8291,
           "billing cross-check")
    expect(f["q1HQCN"] + f["q2HQCN"] == f["h1HQCN"] == 13644, "headquarters cross-check")
    expect(sum(f["fy27q3" + label] for label in ["Supply", "Cloud", "Leases", "Equity", "Capex"]) ==
           f["fy27q3Total"] == f["previewCommit"] == 518000, "future commitments")
    expect(f["guaranteeNeo"] + f["guaranteeSB"] + f["guaranteeSystems"] ==
           f["guaranteeTotal"] == f["previewGuarantee"] == 118000, "gross guarantees")
    expect(f["fy27q3Neo"] == f["previewNeo"] == 32000, "neocloud commitments")
    expect(f["q3HopperShip"] == f["hopperRevenue"] == 2400, "family label")
    expect(f["h200ChargeHalf"] == f["h200ChargeNine"] == 400, "overlapping H200 periods")


def check_intervals(rows, sources):
    periods = sorted({history.FIRST, history.LAST} | {r["publicOn"] for r in rows})
    for a, b in zip(periods, periods[1:]):
        before = history.view(rows, sources, a, full=True)
        after = history.view(rows, sources, b, full=True)
        delta = history.view(rows, sources, b, since=a)
        expect(before["records"] + delta["records"] == after["records"], b + " lost a prior record")
        expect((before["calculations"] | delta["calculations"]) == after["calculations"],
               b + " misstated a calculation")
    # The same action date cannot make a later publication visible in the earlier view.
    early = history.view(rows, sources, "2023-10-23", action="2023-11-18")
    expect("oct23-rule" not in early["visibleIds"], "future rule visible")
    later = history.view(rows, sources, "2023-10-25", action="2023-11-18")
    expect(later["effectiveDateMarkers"]["oct23-rule"] == "reached", "wrong scheduled date")
    moved = history.view(rows, sources, "2023-11-17", since="2023-11-16")
    expect(moved["records"] == [] and moved["markerChanges"] == {"oct23-rule": "reached"},
           "publication-free change")
    return len(periods) - 1


def check_rejections():
    bad = ("2021-12-31", "2026-12-18", "2026-02-29", "20250415")
    for day in bad:
        refused(lambda: history.cutoff(day), day)
    refused(lambda: history.read('{"on":"2025-04-15","on":"2025-05-28"}'), "duplicate date")
    refused(lambda: history.read('{"value":NaN}'), "NaN")
    src = history.load_file("sources.json")
    raw = history.load_file("timeline.json")
    def mutate(eid, fn):
        copy = deepcopy(raw)
        row = next(e for e in copy["events"] if e["id"] == eid)
        fn(row)
        history.validate(src, copy)
        history.derive(copy["events"])
    trials = [
        ("h20-notice", lambda row: row.update(publicOn="2025-04-09")),
        ("fy26-q1-charge", lambda row: row["evidence"].clear()),
        ("fy26-q1-charge", lambda row: row["evidence"][0].update(source="unknown")),
        ("fy26-q1-charge", lambda row: row["figures"][0].update(unit="USD")),
        ("fy26-q1-charge", lambda row: row["figures"][0].update(measure="h20-sales")),
        ("fy26-h1-net", lambda row: row["figures"][0].update(value="180")),
        ("h20-estimate", lambda row: row["figures"][0].update(id="q1Charge")),
        ("fy26-q1-recast", lambda row: row.update(periodEnd="2026-12-10")),
        ("hearing-held", lambda row: row.update(eventDate="2026-12-11")),
    ]
    for eid, fn in trials:
        refused(lambda: mutate(eid, fn), "altered " + eid)
    # A plausible monetary edit is structurally valid. It must fail against the trusted receipt.
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "pins.json").write_bytes((history.ROOT / "pins.json").read_bytes())
        altered = json.dumps(raw).replace('"4538"', '"5538"')
        (root / "timeline.json").write_text(altered, encoding="utf-8")
        refused(lambda: history.load_file("timeline.json", root), "drift from the trusted copy")
    return len(bad) + 2 + len(trials) + 1


def check_warning_revision(rows, sources):
    # This extension follows discovery of Form 12b-25. Keep the original cutoffs intact.
    for day, warning, detail in (("2026-12-03", False, False), ("2026-12-04", True, False),
                                 ("2026-12-08", True, False), ("2026-12-09", True, True)):
        data = history.view(rows, sources, day, full=True)
        seen = data["visibleIds"]
        for event in ("controls-warning", "taiwan-warning"):
            expect((event in seen) == warning, day + " late notice")
        for event in ("control-review", "taiwan-review"):
            expect((event in seen) == detail, day + " detail")
        expect(("DELAY" in data["sourceUrls"]) == warning, day + " early source")
        expect(("Q327" in data["sourceUrls"]) == detail, day + " report source")


def check_pointers(rows, sources):
    docs = history.load_file("anchors.json")["documents"]
    pointers = [pointer for row in rows for pointer in row["evidence"]]
    linked = {(p["source"], number) for p in pointers for number in p["passages"]}
    expected = {(key, i) for key, spec in docs.items() if sources[key]["publicOn"]
                for i in range(1, 1 + len(spec["spans"]))}
    expect(linked == expected, "substantive passages omitted")
    for altered in ([], [2], [1, 1], [True]):
        raw = history.load_file("timeline.json")
        raw["events"][0]["evidence"][0]["passages"] = altered
        refused(lambda: history.validate(history.load_file("sources.json"), raw), "altered passage link")
    return {"references": len(pointers), "distinctPassages": len(linked), "invalidLinksRejected": 4}


def check_receipts(sources):
    pins = history.read((history.ROOT / "pins.json").read_bytes())["sha256"]
    expect(set(pins) == {"history.py", "check.py", "sources.json", "timeline.json", "checkpoints.json",
                         "anchors.json", "evidence.py", "verification.json"}, "receipt scope")
    for key, expected in pins.items():
        expect(sha256((history.ROOT / key).read_bytes()).hexdigest() == expected, "changed " + key)
    anchors = history.load_file("anchors.json")
    expect(anchors["version"] == "nvidia-anchors/1", "anchor format")
    docs = anchors["documents"]
    expect(set(docs) == set(sources), "unpaired document")
    for spec in docs.values():
        expect(spec["mode"] in ("html-block", "pdf-page", "json-body") and spec["spans"], "no spans")
        for start, end, value in spec["spans"]:
            expect(1 <= start <= end and re.fullmatch("[0-9a-f]{64}", value), "bad span")
    total = sum(len(spec["spans"]) for spec in docs.values())
    expect(total == 130, "wrong passage count")
    review = history.load_file("verification.json")
    expect(review["version"] == "nvidia-rechecks/1" and
           review["correctedReaderSha256"] == pins["evidence.py"], "reader mismatch")
    # Reconstruct the earlier reader by reverting its sole XPath change, without executing it.
    earlier = (history.ROOT / "evidence.py").read_bytes().replace(b"|//title|", b"|")
    expect(sha256(earlier).hexdigest() == review["firstReaderSha256"], "first reader mismatch")
    comparisons = review["runs"]
    initial = set(sources) - {"DELAY"}
    fails = {r[0] for r in comparisons["first"] if r[4] != "exact"}
    tallies = {}
    for run, expected_ids in [("first", initial), ("diagnostic", fails), ("repeat", initial),
                              ("supplement", {"DELAY"})]:
        attempts = comparisons[run]
        expect(len(attempts) == len(expected_ids) and {a[0] for a in attempts} == expected_ids, run)
        stats = Counter()
        for code, stamp, size, digest, status, count in attempts:
            ref = sources[code]
            expect(stamp >= ref["acquiredUtc"] and size > 0 and re.fullmatch("[0-9a-f]{64}", digest),
                   "repeat receipt " + code)
            same = (size, digest) == (ref["bytes"], ref["sha256"])
            if run == "diagnostic":
                expect(status == "projection-equal", "unexpected diagnostic")
            else:
                expect(status in {"exact", "different-body", "different-span"} and
                       same == (status != "different-body"), "repeat status " + code)
            if status in {"exact", "projection-equal"}:
                expect(count == len(docs[code]["spans"]), "passage count " + code)
            else:
                expect(count is None, "unchecked span " + code)
            stats[status] += 1
        tallies[run] = stats
    expect(tallies == {
        "first": {"exact": 36, "different-body": 8, "different-span": 10},
        "diagnostic": {"projection-equal": 18},
        "repeat": {"exact": 48, "different-body": 6},
        "supplement": {"exact": 1}
    }, "original and repeat outcomes")
    # Test both failure paths on invented local bytes. Never require an HTML or PDF processor here.
    import evidence
    body = b"{}"
    ref = {"id": "TEST", "bytes": 2, "sha256": sha256(body).hexdigest()}
    spec = {"mode": "json-body", "spans": [[1, 1, ref["sha256"]]]}
    expect(evidence.verify(body, ref, spec)["matchedSpans"] == 1, "unexpected mismatch")
    refused(lambda: evidence.verify(b"[]", ref, spec), "altered body")
    spec["spans"][0][2] = "0" * 64
    refused(lambda: evidence.verify(body, ref, spec), "altered passage")
    return total, tallies


def check_documents(sources):
    totals = {}
    for name in ("README.md", "zh-Hant.md"):
        paper = (history.ROOT / name).read_text(encoding="utf-8")
        body, defs = paper.split("<!-- Primary source links -->")
        refs = re.findall(r"\[([A-Z][A-Z0-9]+)\](?!\()", body)
        links = re.findall(r"^\[([A-Z][A-Z0-9]+)\]: (https://\S+)$", defs, flags=re.MULTILINE)
        expect(set(refs) == {i for i, _ in links} and len(set(refs)) == len(links), "missing reference")
        expect(all(sources[i]["url"] == url for i, url in links), "document and catalog differ")
        if name == "README.md":
            expect(set(refs) == set(sources), "source omitted from study")
        totals[name] = len(refs)
    return totals


def main():
    rows, sources = history.evidence()
    plan = history.load_file("checkpoints.json")
    expect(plan["version"] == "nvidia-checkpoints/1" and len(plan["cutoffs"]) == 33, "frozen scope")
    for case in plan["cutoffs"]:
        check_cutoff(rows, sources, case)
    check_arithmetic(rows, sources, plan["calculations"])
    periods = check_intervals(rows, sources)
    blocked = check_rejections()
    check_warning_revision(rows, sources)
    passages, counts = check_receipts(sources)
    pointers = check_pointers(rows, sources)
    used = {ref["source"] for row in rows for ref in row["evidence"]}
    expect(set(sources) - used == {"SEC", "GPO"}, "unlinked substantive record")
    print(json.dumps({"events": len(rows), "figures": sum(len(r.get("figures", [])) for r in rows),
                      "citedSources": len(used), "referenceAids": len(sources) - len(used),
                      "cutoffsChecked": len(plan["cutoffs"]), "calculationWindows": len(plan["calculations"]),
                      "adjacentIntervals": periods, "invalidInputsRejected": blocked,
                      "passages": passages, "eventLinks": pointers, "receiptAttempts": counts,
                      "linkedReferences": check_documents(sources),
                      "supplementalCutoffs": 4, "invalidBodiesOrSpansRejected": 2,
                      "scope": "Offline integrity and chronology. No original downloads or legal findings."}))


if __name__ == "__main__":
    main()
