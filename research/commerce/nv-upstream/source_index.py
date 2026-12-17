"""Render the public citation index from the pinned ledger and event projection."""
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
ORDER = {
    "policy": "Legislative correspondence",
    "filing": "SEC filings and linked exhibits",
    "technical": "Technical publication history",
    "release": "Dated issuer announcements",
    "call": "TSMC management statements",
    "report": "NVIDIA supplier audit reporting",
    "index": "SEC filing date checks",
}


def make(ledger, events):
    lines = [
        "# Upstream evidence index", "",
        "[Study](README.md) · [繁體中文](zh-Hant.md) · [Complete receipts](sources.json) · "
        "[Quantities and search witnesses](series.json) · [Dated observations](ecosystem.json)",
        "",
        "Public sources checked 17 December 2026. Dates below are the study’s conservative dates for the specific "
        "statement. The linked documents may have changed. For each entry see the full receipt for UTC acquisition, "
        "final URL, SHA-256, period, date basis and shared source label. The numbers in the last column are UP "
        "identifiers. A dash marks corroboration, a qualification, an input to the analysis or an index outside the map.",
        "",
        "Issuer accounting years differ. Printed filing page numbers and one-based physical PDF pages include "
        "different front matter. For dated calls, only management statements on the call are used. "
        "Version dates for the technical appendices are reconstructed from the release register and packages.",
        "",
        "The House index dates the posting event only. Do not apply later index text retrospectively. The article "
        "version check moves UP-075 to June 2026. See the [date review](revision.json) and [method](METHOD.md).",
    ]
    for kind, title in ORDER.items():
        lines.extend(["", "## " + title, "", ledger["rights"][kind], "",
                      "| Public record | Used from | Location | UP |",
                      "| --- | --- | --- | --- |"])
        records = [(k,x) for k,x in ledger["sources"].items() if x["kind"] == kind]
        for key,r in sorted(records,key=lambda p:(p[1]["known"],p[0])):
            numbers = [e["id"][3:] for e in events if e["source"] == key]
            used = "–".join([numbers[0],numbers[-1]]) if len(numbers)>1 else (numbers[0] if numbers else "—")
            label = r["issuer"] + " · " + r["title"]
            lines.append(f'| <a id="{key}"></a>[{key}]({r["url"]}) · {label} | {r["known"]} | {r["locator"]} | {used} |')
    lines.extend(["", "## Record selection", "",
                  "These are selected sources supporting the analysis. The JSON records six unsuccessful alternative "
                  "URLs separately. They do not document a missing product, statement or relationship. For example, "
                  "the 2022 SK hynix H100 statement and the FY2024 NVIDIA report were found at other official URLs. "
                  "Navigation pages, unselected versions and discovery attempts outside this evidence set are excluded."])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    docs = json.loads((HERE / "sources.json").read_bytes())
    rows = json.loads((HERE / "ecosystem.json").read_bytes())
    print(make(docs, rows), end="")
