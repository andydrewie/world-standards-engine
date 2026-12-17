"""Private aggregate audit. Reads local files only. No transaction authorization."""
import argparse
from datetime import date, datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
PINS = {
    "sources.json": "3932057f2ec1ed24f7e452e6bc829fcd5f5983de652dfd9554aad7f6a16d92c5",
    "controls.json": "bba22480d166ea4dc7385fbcc6eac98e22167fbde03b18d3c006796add8d14fe",
}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read_pin(name):
    buf = (HERE / name).read_bytes()
    require(sha256(buf).hexdigest() == PINS[name], "changed " + name)
    return json.loads(buf)


def day(s):
    d = date.fromisoformat(s)
    require(d.isoformat() == s, "expected YYYY-MM-DD")
    return d


def reconcile(table):
    prev = None
    for b in table["bands"]:
        lo, hi = day(b["start"]), day(b["stop"])
        require((prev is None or prev == lo) and lo < hi, "gap or overlap")
        prev = hi
        for measure in table["total"]:
            require(type(b[measure]) is int and b[measure] >= 0, "invalid measure")
    for measure, total in table["total"].items():
        require(sum(b[measure] for b in table["bands"]) == total, "band sum")
        if "laterPartition" in table:
            parts = table["laterPartition"]
            require(sum(b[measure] for b in parts.values()) == table["bands"][-1][measure],
                    "later partition")


def check_manifest(registry, controls):
    cutoff = day(registry["asOf"])
    require(cutoff == day(controls["asOf"]) == day("2026-12-17"), "scope")
    sources = {r["id"]: r for r in registry["records"]}
    require(len(sources) == len(registry["records"]) == 18, "source ids")
    for k, r in sources.items():
        u = urlparse(r["url"])
        require(u.scheme == "https" and u.hostname in {
            "www.bis.gov", "www.sec.gov", "data.sec.gov"}, "authority")
        require(re.fullmatch("[a-f0-9]{64}", r["sha256"]) and r["bytes"] > 0, "pin")
        observed = datetime.fromisoformat(r["observed"]).date()
        usable = day(r["useFrom"])
        require(day(r.get("eventDate", r["useFrom"])) <= usable <= observed <= cutoff, k)
        if "accession" in r:
            require(sources[r["index"]]["posture"] == "filing_dates_only", "index")
            accepted = datetime.fromisoformat(r["accepted"].replace("Z", "+00:00"))
            require(accepted.date() <= usable == day(r["filingDate"]), "filing date")
            require("/" + r["accession"].replace("-", "") + "/" in r["url"], "accession")
        else:
            require(usable == observed, "unstated first public release")
    for k, table in controls["tables"].items():
        require(table["id"] in sources[k]["title"] and
                sources[k]["posture"] == "final_consent_order_conduct_admitted", k)
        require(day(table["bands"][-1]["stop"]) < day(sources[k]["eventDate"]), k)
        reconcile(table)
    # Source availability tests only. A later disclosure cannot enter a past public set.
    def visible(through):
        return {k for k, r in sources.items() if day(r["useFrom"]) <= day(through)}

    require(visible("2017-08-22") == set(), "Q2 early")
    require(visible("2017-11-21") == {"nvq2", "nvq3"}, "Gaming chronology")
    require(visible("2021-09-29") == {"nvq2", "nvq3", "nvk"}, "private notification")
    require(visible("2023-04-18") - visible("2021-09-29") == {"sgtq"}, "disputed only")
    require(visible("2023-04-19") - visible("2023-04-18") == {"sgtk", "sgtex"}, "agreement")
    require(visible("2025-07-29") - visible("2025-07-27") == {"cdn8"}, "acceptance")
    require(visible("2025-07-30") - visible("2025-07-29") == {"cdnap", "cdnbis"}, "plea")
    require(visible("2026-10-28") - visible("2026-10-27") == {"cdn26"}, "follow-up")
    require(sources["sec"]["posture"] == "settlement_without_merits_admission", "posture")
    return sources


def check_text(sources, controls):
    linked = {r["url"] for r in sources.values() if r["posture"] != "filing_dates_only"}
    # The later chronological correction cites two additional originals.
    # Keep the adjudication schedule and its original pins independent.
    calendar = (HERE.parent / "incumbent-join/sources.json").read_bytes()
    require(sha256(calendar).hexdigest() == "18ff1282c042aec705b7226f37c852146431b5e6fcbd351ccea4a8ab22b4d766",
            "calendar source register")
    extra = {r["url"] for r in json.loads(calendar)["records"] if r["id"] in {"F1","PI"}}
    require(len(extra) == 2 and all("2020-28031" in url for url in extra), "listing and inspection pair")
    linked |= extra
    for filename in ("README.md", "zh-Hant.md"):
        prose = (HERE / filename).read_text(encoding="utf-8")
        targets = re.findall(r"\]\(([^)]+)\)", prose)
        direct = {t.split("#")[0] for t in targets if t.startswith("https://")}
        require(direct == linked, "source links in " + filename)
        for table in controls["tables"].values():
            values = [table["total"], table["bands"][-1]]
            if "laterPartition" in table:
                values.append(table["laterPartition"]["other"])
            for value in values:
                dollars, rem = divmod(value["cents"], 100)
                require(f"{dollars:,}.{rem:02d}" in prose, "amount in " + filename)


def cents(s):
    s = s.replace(",", "")
    require(re.fullmatch(r"\d+(?:\.\d{2})?", s), "USD")
    return int(s.replace(".", "")) if "." in s else 100 * int(s)


def schedule(k, pages):
    """Reconstruct minimal fields only. Never print a customer row."""
    for p in pages:
        if k == "order-sgt":
            dates = re.findall(r"^ *(\d+) +(\d+/\d+/\d{4})\b", p, re.M)
            values = re.findall(r" +([\d,]+) +\$ *([\d,]+\.\d{2}) *$", p.split("Totals")[0], re.M)
            require(len(dates) == len(values) > 0, "Seagate page alignment")
            for (i, d), (n, value) in zip(dates, values):
                yield int(i), datetime.strptime(d, "%m/%d/%Y").date(), {
                    "rows": 1, "cents": cents(value), "units": int(n.replace(",", ""))}
        elif k == "order-cdn":
            pattern = r"^ *(\d+) +(\d+/\d+/\d{4}) +.*?\$ *([\d,.]+)"
            for m in re.finditer(pattern, p, re.M):
                i = int(m[1])
                if i > 56:
                    continue
                line_above = p[:m.start()].rstrip().splitlines()[-1]
                require(("Attempted export" in line_above) == (i == 33), "attempt label")
                yield i, datetime.strptime(m[2], "%m/%d/%Y").date(), {
                    "rows": 1, "cents": cents(m[3])}
        elif k == "order-gfs":
            pattern = r"^ *(\d+) +([A-Za-z]+ +\d+, +\d{4}) +\$ *([\d,.]+) +China"
            for i, d, value in re.findall(pattern, p, re.M):
                yield int(i), datetime.strptime(d, "%B %d, %Y").date(), {
                    "rows": 1, "cents": cents(value)}


def audit_schedule(k, source, table, raw):
    cmd = ["pdftotext", "-layout", "-", "-"]
    text = subprocess.run(cmd, input=raw, stdout=subprocess.PIPE, check=True).stdout.decode()
    pages = text.rstrip("\f").split("\f")
    require(len(pages) == source["pages"], "PDF page count")
    first, last = table["pages"]
    rows = list(schedule(k, pages[first - 1:last]))
    require([i for i, _, _ in rows] == list(range(1, table["total"]["rows"] + 1)),
            "missing, reordered or duplicate charge")

    def compare(group, expected):
        sums = {m: sum(row[m] for row in group) for m in table["total"]}
        require(all(sums[m] == expected[m] for m in sums), "source totals " + k)

    compare([v for _, _, v in rows], table["total"])
    for b in table["bands"]:
        band = [(i, v) for i, d, v in rows if day(b["start"]) <= d < day(b["stop"])]
        compare([v for _, v in band], b)
        if b["key"] == "later" and "laterPartition" in table:
            for key, exp in table["laterPartition"].items():
                compare([v for i, v in band if (i == 33) == (key == "attempt")], exp)


class Index(HTMLParser):
    """Capture only table cell text from the BIS discovery index."""
    def __init__(self):
        super().__init__()
        self.rows = []
        self.inside = False
        self.row = []

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag == "td":
            self.inside = True
            self.row.append("")

    def handle_data(self, data):
        if self.inside:
            self.row[-1] += data

    def handle_endtag(self, tag):
        if tag == "td":
            self.inside = False
        elif tag == "tr" and self.row:
            self.rows.append([" ".join(s.split()) for s in self.row])


def audit_raw(k, path, sources, controls, registry):
    raw = path.read_bytes()
    r = sources[k]
    require(len(raw) == r["bytes"] and sha256(raw).hexdigest() == r["sha256"], "raw pin " + k)
    if k in controls["tables"]:
        audit_schedule(k, r, controls["tables"][k], raw)
    elif k == "bisexp":
        index = Index()
        index.feed(raw.decode())
        index.close()
        require(len(index.rows) == 1133 and all(len(x) == 3 for x in index.rows), "index")
        terms = [x.casefold() for x in registry["caseNameSearch"]]
        require(not any(t in x[1].casefold() for t in terms for x in index.rows), "name search")
        dates = {x[0]: x[2] for x in index.rows}
        for name, table in controls["tables"].items():
            d = datetime.strptime(dates[table["id"]], "%m/%d/%Y").date()
            require(d == day(sources[name]["eventDate"]), "case date")
    elif r["posture"] == "filing_dates_only":
        index = json.loads(raw)
        if "filings" in index:
            index = index["filings"]["recent"]
        for s in sources.values():
            if s.get("index") == k:
                i = index["accessionNumber"].index(s["accession"])
                require(index["filingDate"][i] == s["filingDate"] and
                        index["acceptanceDateTime"][i] == s["accepted"] and
                        index["form"][i] == s["form"], "SEC row")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--original", nargs=2, metavar=("SOURCE_ID", "FILE"))
    group.add_argument("--all", type=Path, metavar="DIRECTORY")
    args = parser.parse_args()
    registry, controls = read_pin("sources.json"), read_pin("controls.json")
    sources = check_manifest(registry, controls)
    check_text(sources, controls)
    print("OK manifest, dates, posture labels, paired links, amounts and schedule sums")
    files = {}
    if args.original:
        k, name = args.original
        require(k in sources, "unknown source")
        files[k] = Path(name)
    if args.all:
        files = {k: args.all / k for k in sources}
    for k, path in files.items():
        audit_raw(k, path, sources, controls, registry)
        print("OK raw", k, "and schedule" if k in controls["tables"] else "")
    if not files:
        print("No original documents supplied. Raw pins and row extraction were not rerun.")


if __name__ == "__main__":
    main()
