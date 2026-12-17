"""Independent integer witnesses, family removals and public factor replays for G6."""
import argparse
from collections import Counter
from copy import deepcopy
import csv
from decimal import Context, Decimal, localcontext
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from io import BytesIO
from itertools import product
import json
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from wse import freight
from wse.commerce import operations as op


HERE = Path(__file__).resolve().parent
FROZEN = {
    "protocol.md": "809362e486bbb10654f5aac15d37c06a67aab7271a31426ea613f14ab0ee9db5",
    "challenge.csv": "4d51dd3c0a341a02568084e56c861eb18e6d5027db24386273ec3e7aecbc57cb",
}
FAMILIES = ("capacity", "materials", "electricity", "process", "yield", "product", "freight", "renewable")
SUBJECT = dict(order="PO-800", lot="LOT-08", product="AC-8", site="FAB-1", quantity=800)
DAY = "2026-12-15"
BOOK = "b5c4f2f86cdc74707337b2fb013b44ded189a1b528f5e29ea99856ba65ae0205"
# DESNZ 2026 full set v1. kg CO2e / tonne-km. See SOURCES.md.
CELLS = {
    "Freighting goods": {"D63": "0.10356", "E153": "0.01266", "D100": "0.89939", "H100": "0.53130"},
    "WTT- delivery vehs & freight": {"D58": "0.02359", "E148": "0.00287", "D95": "0.13516", "E95": "0.13516"},
}
XML_VALUES = {
    "D63": "0.10356", "E153": "1.2659999999999999E-2", "D100": "0.89939000000000002",
    "H100": "0.53129999999999999", "D58": "2.359E-2", "E148": "2.8700000000000002E-3",
    "D95": "0.13516", "E95": "0.13516",
}


def check(condition, label):
    if not condition:
        raise AssertionError(label)


def check_workbook(data):
    """Optional local verification. Only read XML from the exact publisher file."""
    check(sha256(data).hexdigest() == BOOK, "workbook fingerprint")
    with ZipFile(BytesIO(data)) as archive:
        workbook = ElementTree.fromstring(archive.read("xl/workbook.xml"))
        styles = ElementTree.fromstring(archive.read("xl/styles.xml"))
        formats = {r.attrib["numFmtId"]: r.attrib["formatCode"] for r in styles.find("{*}numFmts")}
        cell_styles = styles.find("{*}cellXfs")
        rels = ElementTree.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        paths = {r.attrib["Id"]: r.attrib["Target"] for r in rels}
        sheets = {s.attrib["name"]: paths[next(v for k, v in s.attrib.items() if k.endswith("}id"))]
                  for s in workbook.iterfind(".//{*}sheet")}
        for name, cells in CELLS.items():
            path = sheets[name]
            sheet = ElementTree.fromstring(archive.read(path.lstrip("/") if path.startswith("/") else "xl/" + path))
            observed = {c.attrib["r"]: c for c in sheet.iterfind(".//{*}c")
                        if c.attrib.get("r") in cells}
            for key, value in cells.items():
                cell = observed[key]
                raw = cell.findtext("{*}v")
                check(raw == XML_VALUES[key], (name, key, raw))
                style = cell_styles[int(cell.attrib["s"])]
                check(formats[style.attrib["numFmtId"]] == "0.00000", (name, key, "format"))
                with localcontext(Context(prec=30)):
                    check(Decimal(raw).quantize(Decimal(".00001")) == Decimal(value), (name, key, raw, value))


def route_checks():
    """Re-use the existing production path and check against exact rational arithmetic."""
    base = deepcopy(freight.EXAMPLE)
    collision = deepcopy(base)
    collision["proposal"] = dict(collision["current"], legs=[dict(mode="road", km="2200", intensity="100")])
    main, wtt = CELLS.values()

    def factor(a, b):
        with localcontext(Context(prec=30)):
            return str((Decimal(main[a]) + Decimal(wtt[b])) * 1000)

    sea, road, air, plain = factor("E153", "E148"), factor("D63", "D58"), factor("D100", "D95"), factor("H100", "E95")
    published = deepcopy(collision)
    published["basis"] = "DESNZ 2026 outbound transport plus WTT. Fictional tonne lots."
    published["current"]["legs"] = [dict(mode="sea", km="12715", intensity=sea)]
    published["proposal"]["legs"] = [dict(mode="road", km="1553", intensity=road)]
    variants = {"illustration": base, "collision": collision, "publishedFactors": published}
    for key, rate in (("rf", air), ("withoutRf", plain)):
        case = deepcopy(base)
        case["basis"] = "DESNZ 2026 plus WTT • " + key
        truck = dict(mode="road", km="100", intensity=road)
        case["current"]["legs"] = [dict(mode="sea", km="10000", intensity=sea), truck]
        case["proposal"]["legs"] = [dict(mode="air", km="8000", intensity=rate), truck]
        variants[key] = case
    answers = {k: freight.compare(d) for k, d in variants.items()}
    for key, case in variants.items():
        for route in ("current", "proposal"):
            tonnes = Fraction(case["massKg"]) / 1000
            expected = sum(tonnes * Fraction(x["km"]) * Fraction(x["intensity"]) / 1000
                           for x in case[route]["legs"])
            check(Fraction(answers[key][route + "Kg"]) == expected, (key, route, expected))
    for key, value in (("collision", "220"), ("publishedFactors", "197.46395")):
        check(answers[key] == dict(currentKg=value, proposalKg=value, deltaKg="0", deltaCost="0", daysSaved=0), key)
    check(answers["illustration"]["deltaKg"] == "4590", "illustration")
    check(answers["rf"]["deltaKg"] == "8121.1" and answers["withoutRf"]["deltaKg"] == "5176.38", "RF")
    return answers


def run(packet):
    return op.evaluate(packet, subject=SUBJECT, effective=DAY, known=DAY)


def named():
    for name, digest in FROZEN.items():
        check(sha256((HERE / name).read_bytes()).hexdigest() == digest, "changed lock " + name)
    with (HERE / "challenge.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    counts = Counter()
    for row in rows:
        packet = op.example(row["case"])
        result = run(packet)
        check(result["status"] == row["expected"], (row, result["status"]))
        check(not any(result["permissions"].values()), "permissions")
        check(result == run(json.loads(json.dumps(packet))), "replay " + row["case"])
        counts[result["status"]] += 1
    return dict(cases=len(rows), matched=sum(counts.values()), byStatus=dict(counts))


def dossier(bounds, yield_bps, outside):
    packet = op.example()
    slots = {r["family"]: r for r in packet["records"]}

    def put(key, field, n):
        row = slots[key]
        row["values"][field] = [n, n]
        # Reissue this simulation's matching mock opinion. No real signatures.
        row["review"]["covers"] = op.statement_id(row)

    capacity, materials, electricity, process = bounds
    put("capacity", "utilizationBps", capacity * 8)  # 1250 × 8 basis points = 1 start
    put("materials", "receipts", materials * 1000)
    put("electricity", "meter", electricity * 12_000)
    put("process", "emitted", process * 40)
    put("yield", "goodBps", yield_bps)
    if outside == "product":
        put("product", "intensity", 7651)
    elif outside == "freight":
        put("freight", "allocated", 230_001)
    elif outside == "renewable":
        put("renewable", "retired", 11)
    return packet


@lru_cache(maxsize=None)
def witness(bounds, yield_bps):
    """Reference uses integer existence on generating coordinates, no evaluator predicates.

    If every upper bound is omitted, 1,000 starts suffice for both yields in this grid.
    """
    limit = min(bounds, default=1001)
    return next((k for k in range(0, 1002) if k <= limit and 800 * 10_000 <= k * yield_bps), None)


def reference(bounds, yield_bps, outside, selected):
    ceilings = tuple(v for k, v in zip(FAMILIES[:4], bounds, strict=True) if k in selected)
    example = witness(ceilings, yield_bps if "yield" in selected else 10_000)
    if example is None or outside in selected:
        return "conflict"
    return "supported" if len(selected) == 8 else "open"


def stress(*, raw=False):
    """All independently labeled files, with and without each source family."""
    scenarios = {"all": FAMILIES, "empty": ()}
    for i, key in enumerate(FAMILIES):
        scenarios["only-" + key] = (key,)
        scenarios["less-" + key] = tuple(k for k in FAMILIES if k != key)
        scenarios["through-" + key] = FAMILIES[:i+1]
    counts = {k: Counter() for k in scenarios}
    checklist = Counter()
    physical_replays = 0
    for bounds, y, outside in product(product((799, 999, 1001), repeat=4), (8000, 10000),
                                      ("none", "product", "freight", "renewable")):
        packet = dossier(bounds, y, outside)
        full = run(packet)
        paired = full["ablations"]
        check(paired["withoutAssurance"]["status"] == "open", "assurance gate")
        # Mechanical checklist. For the two tested yields a reviewer requires 1,000 or 800 starts.
        compatible = all(n >= (1000 if y == 8000 else 800) for n in bounds) and outside == "none"
        manual = "supported" if compatible else "conflict"
        check(full["status"] == manual, ("checklist", bounds, y, outside))
        checklist[manual] += 1
        for label, keys in scenarios.items():
            name, _, family = label.partition("-")
            expected = reference(bounds, y, outside, keys)
            if label == "all":
                result = full
            elif label == "empty":
                result = paired["baseline"]
            elif name == "only":
                result = paired["alone"][family]
            elif name == "less":
                result = paired["without"][family]
            else:
                result = run(dict(packet, records=[r for r in packet["records"] if r["family"] in keys]))
            check(result["status"] == expected, (label, bounds, y, outside, keys, result["status"], expected))
            if raw and name in ("only", "less"):
                rerun = run(dict(packet, records=[r for r in packet["records"] if r["family"] in keys]))
                check(all(rerun[k] == v for k, v in result.items()), ("fresh removal", bounds, label))
                physical_replays += 1
            counts[label][expected] += 1
        if raw:
            no_opinions = run(dict(packet, records=[dict(r, review=None) for r in packet["records"]]))
            check(no_opinions["status"] == "open", "without review")
            physical_replays += 1
    check(counts["all"] == {"supported": 17, "conflict": 631}, "grid coverage")
    families = {}
    previous = 0
    for key in FAMILIES:
        cumulative = counts["through-" + key]["conflict"]
        alone, without = counts["only-" + key]["conflict"], counts["less-" + key]["conflict"]
        families[key] = dict(alone=alone, cumulative=cumulative, addedInOrder=cumulative-previous,
                             without=without, lostWithout=631-without)
        previous = cumulative
    return dict(files=sum(checklist.values()), full=dict(counts["all"]), baseline=dict(counts["empty"]),
                independentChecklist=dict(checklist), families=families, rawRemovals=physical_replays,
                comparisons=sum(sum(c.values()) for c in counts.values()))


def results(raw=False):
    return dict(version=op.VERSION, locks=FROZEN, freight=route_checks(), named=named(), grid=stress(raw=raw))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path, help="optional, authorized local DESNZ 2026 full set")
    parser.add_argument("--check", action="store_true", help="recompute all raw removals and compare saved output")
    parser.add_argument("--raw", action="store_true", help="also check physically withheld records")
    args = parser.parse_args()
    if args.workbook:
        check_workbook(args.workbook.read_bytes())
    report = results(args.raw or args.check)
    if args.check:
        check(json.loads((HERE / "results.json").read_text(encoding="utf-8")) == report, "saved results")
    print(json.dumps(report, sort_keys=True, ensure_ascii=False, indent=2))
