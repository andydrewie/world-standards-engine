"""Reconcile published water tables in two locally supplied, pinned PDF reports."""
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys


def read_table(directory, receipts, source, page, count):
    path = directory / (source + ".pdf")
    if hashlib.sha256(path.read_bytes()).hexdigest() != receipts[source]["sha256"]:
        raise ValueError(f"{source} changed. Review the source before using the page mapping.")
    text = subprocess.check_output([
        "pdftotext", "-layout", "-f", str(page), "-l", str(page), str(path.resolve()), "-"
    ]).decode("utf-8")
    values = [int(v.replace(",", "")) for v in re.findall(r"\b[0-9]{1,3}(?:,[0-9]{3})+\b", text)]
    if len(values) != count:
        raise ValueError(f"Recheck numeric columns on {source} PDF page {page}.")
    return values


def reconcile(directory):
    receipts = json.loads(Path(__file__).with_name("sources.json").read_text("utf-8"))["sources"]
    # Slide 11 and slide 12 both start with 29–31 December, then 1 January.
    timeline = read_table(directory, receipts, "pre101", 73, 10)
    detail = read_table(directory, receipts, "pre101", 74, 66)
    # G17 repeats the same four monthly totals below four daily averages.
    later = read_table(directory, receipts, "pre102", 529, 17)
    if later[:8] != later[9:] or later[8] != 1700:
        raise ValueError("G17 repeated tables or annual target failed to reconcile.")
    dec, jan, feb, mar = later[4:8]
    # Slide 12 appends a total and daily average after each full month.
    if (sum(detail[:3]) != dec or sum(detail[3:34]) != detail[34] or detail[34] != jan
            or sum(detail[36:64]) != detail[64] or detail[64] != feb):
        raise ValueError("Daily table and reported totals disagree. Withhold the aggregate.")
    first_day = date(2025, 12, 29)
    return {
        "unit": "tonnes of product water",
        "datedFrom": first_day.isoformat(),
        "daysCompared": len(timeline),
        "disagreements": [
            {"date": (first_day + timedelta(days=day)).isoformat(), "slide11": a, "slide12": b}
            for day, (a, b) in enumerate(zip(timeline, detail)) if a != b
        ],
        "reported2026Q1": jan + feb + mar,
        "meterVerified": False,
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Supply a directory containing pre101.pdf and pre102.pdf.")
    print(json.dumps(reconcile(Path(sys.argv[1])), indent=2))
