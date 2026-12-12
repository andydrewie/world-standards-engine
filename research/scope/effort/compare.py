"""Score retained public research observations without asserting pilot eligibility."""
import csv
import json

from research.commitment.pilot.score import digest, measure, require
from .observe import ADDITION, HERE, LOCK, reference

# Machine coding of the two recorded briefs. Further observations remain unscored.
CODED = {
    "worksheet": {
        "warnings": [
            "report-exclusion", "report-level", "report-procedure", "report-technical",
            "reliance-unresolved", "report-quantity", "report-population",
        ],
        "reopened": ["direct-population", "direct-technical"],
    },
    "citedModel": {
        "warnings": [
            "report-technical", "report-level", "report-exclusion", "report-procedure",
            "reliance-unresolved", "report-quantity", "report-population", "report-unit",
            "report-inventory", "annex-detail",
        ],
        "reopened": ["direct-technical", "direct-population"],
    },
}


def readings(stage):
    a, b = stage["c1"], stage["c2"]
    return {
        "direct-amount": a["facets"]["amount"],
        "direct-period": a["facets"]["period"],
        "direct-criteria": a["facets"]["inventory-criteria"],
        "direct-level": a["facets"]["level"],
        "direct-population": a["facets"]["boundary"],
        "direct-technical": a["technical"],
        "report-exclusion": b["facets"]["direct-verification"],
        "report-procedure": b["facets"]["procedure"],
        "report-level": b["facets"]["level"],
        "report-technical": b["technical"],
        "reliance-unresolved": (a["reliance"], b["reliance"]),
        "report-quantity": b["facets"]["amount"],
        "report-population": b["facets"]["boundary"],
        "report-period": b["facets"]["period"],
        "report-unit": b["facets"]["unit"],
        "report-inventory": b["facets"]["inventory-criteria"],
    }


def wse_codes(stages):
    start, changed = (readings(stages[k]) for k in ("initial", "change"))
    warnings = [k for k, v in start.items()
                if (k == "reliance-unresolved" and v == ("unresolved", "unresolved"))
                or (k != "reliance-unresolved" and v not in ("yes", "match"))]
    return {"warnings": warnings, "reopened": [k for k in start if start[k] != changed[k]]}


def result():
    ref = reference()
    wse = json.loads((HERE / "wse.json").read_text())
    with (HERE / "worksheet.csv").open(newline="") as stream:
        worksheet = list(csv.DictReader(stream))
    review = wse["review"]
    counts = {field: sum(len(x[field]) for x in review.values())
              for field in ("proposed", "accepted", "corrected", "supplied", "unresolved", "mappings")}
    require(counts["proposed"] == counts["accepted"] + counts["corrected"], "unaccounted proposal")
    # Keep a single cutoff, with an amended question. No invented event or sponsor.
    initial = digest([ref["cutoff"], ref["target"], (HERE / "pages.sha256").read_text().splitlines()])
    receipts = {"initial": initial, "change": digest([initial, ref["target"]["population"] + ADDITION])}
    arms = {}
    for name, observed in {**CODED, "wse": wse_codes(wse["stages"])}.items():
        pair = dict(**receipts, **observed, prepareMinutes=None, reviseMinutes=None,
                    resolvedMinutes=None, clarity=None)
        arms[name] = measure(pair, receipts, ref["issues"])
    return {"kind": ref["type"], "lock": LOCK, "cutoff": ref["cutoff"], "receipts": receipts,
            "arms": arms, "worksheetCells": {k: sum(bool(row[k]) for row in worksheet)
                                              for k in ("A", "A_page_lines", "B", "B_page_lines")},
            "wseFieldActions": counts}


if __name__ == "__main__":
    print(json.dumps(result(), indent=2, sort_keys=True))
