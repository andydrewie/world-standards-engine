"""Offline check of the bounded NVIDIA review. Run with Python 3.11+.

  python3 -B check.py
  python3 -B check.py --raw DIR

Default verifies the two frozen files, pin structure, clocks and pay formulas.
Only --raw checks actual filing contents. Supply each indexed key as DIR/key.gz
(gzip compression) or DIR/key (original bytes). Requires lxml for the eight
pinned HTML documents and predecessor plan. No network or output file.
"""
from argparse import ArgumentParser
from datetime import date, datetime
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import unicodedata
from zoneinfo import ZoneInfo


HERE = Path(__file__).resolve().parent
INDEX = "83d2fa64d427586905470b144af57917644e6737a4d8c56a9f62284764b4dada"
PAPER = "56147c0d7789e09dc37342815da392b6fdf53fcbb2d914293d9d300425a698db"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def digest(data):
    return sha256(data).hexdigest()


def local_index():
    index = (HERE / "index.json").read_bytes()
    paper = (HERE / "README.md").read_bytes()
    check(digest(index) == INDEX and digest(paper) == PAPER, "frozen file changed")
    j = json.loads(index)
    s = j["sources"]
    check(len(s) == 154, "source count")
    for key, row in s.items():
        check(re.fullmatch(r"[A-Za-z0-9._-]+", key), key)
        check(row["bytes"] > 0 and re.fullmatch("[0-9a-f]{64}", row["sha256"]), key)
        for zone, tag in [("America/New_York", "NewYork"), ("Asia/Taipei", "Taipei")]:
            if tag in row:
                accepted = datetime.fromisoformat(row["acceptedUTC"])
                check(accepted.astimezone(ZoneInfo(zone)).isoformat() == row[tag], key)
    links = re.findall(r"\]\((https:[^)]*)\)", paper.decode("utf-8"))
    check(len(links) == 29 and set(links) <= {r["url"] for r in s.values()}, "links")
    n = 0
    for key, pins in j["textPins"].items():
        for a, b, h in pins:
            check(0 <= a < b <= s[key]["textChars"] and re.fullmatch("[0-9a-f]{64}", h), key)
            n += 1
    check(n == 21 and len(j["textPins"]) == 8, "pin count")
    days = date.fromisoformat
    reply = s["CC20250731"]
    gap = (days(reply["publicEvidenceDay"]) - days(reply["filed"])).days
    check(gap == 166 and (days(reply["filed"]) - days("2025-07-27")).days == 4, "chronology")
    pre = [k for group in ("prePrimary", "preRelease", "preEx10") for k in j["groups"][group]]
    check(len({s[k]["sha256"] for k in pre}) == 58 and all(s[k]["matches"] == 0 for k in pre),
          "recorded pre-notice screen")
    return j


def cash_factor(revenue, stretch):
    # Proxy p. 44, note 1. Revenue in $m. Straight lines, then capped.
    if revenue < 100000:
        return Fraction(0)
    if revenue < 130000:
        return Fraction(1, 2) + Fraction(revenue - 100000, 60000)
    return min(Fraction(2), 1 + Fraction(revenue - 130000, stretch - 130000))


def formula(j):
    f = j["formulaCheck"]
    cash, sy = f["variableCashUSD"], f["SYperformanceUnits"]
    revenue, op = (f["USD_million"][name] for name in ("cashMetricRevenue", "SYmetricNonGAAPOI"))
    check(sum(op["bridge"]) == op["reported"] == 137300, "operating income bridge")
    check(op["reported"] > op["original"] == 120000 > op["reset"] == 96000, "unit thresholds")
    check(revenue["reportedRounded"] == 215900 and revenue["original"] == 190000
          and revenue["reset"] == 160000, "cash thresholds")
    check(sum(cash["targets"]) == 4450000 and cash["capPercent"] == 200, "target sum")
    check(sy["capPercent"] == [150, 200, 200, 200, 200], "unit caps")
    check(sum(sy["eligibleForVestingShares"]) == sy["total"] == 407045, "eligible shares")
    check(sy["incrementalFromChangingGoalAtReportedMetric"] == 0, "both unit results capped")
    output = {}
    for name, rev, expected in (("reported", revenue["reportedRounded"], [8900000, 8900000]),
                                ("hypothetical", 160000, [6675000, 8900000])):
        totals = []
        for goal in ("original", "reset"):
            factor = cash_factor(rev, revenue[goal])
            payments = [target * factor for target in cash["targets"]]
            if name == "reported":
                check(payments == cash["reported"] and sum(payments) == cash["total"], "cash by executive")
            totals.append(sum(payments))
        check(totals == expected, name)
        output[name] = {"revenue_USD_m": rev, "original_USD": int(totals[0]),
                        "reset_USD": int(totals[1]), "delta_USD": int(totals[1] - totals[0])}
    check(output["reported"]["delta_USD"] == cash["incrementalFromChangingGoalAtReportedMetric"], "delta")
    return output


def filing_check(j, directory):
    from lxml.html import fromstring
    s = j["sources"]

    def raw(key):
        gz = directory / (key + ".gz")
        return gzip.decompress(gz.read_bytes()) if gz.is_file() else (directory / key).read_bytes()

    def normalized(key):
        nodes = fromstring(raw(key)).xpath(".//text()")
        merged = " ".join(" ".join(nodes).split()).replace("\u00ad", "")
        return " ".join(unicodedata.normalize("NFKC", merged).split())

    for key, r in s.items():
        data = raw(key)
        check(len(data) == r["bytes"] and digest(data) == r["sha256"], key + " body")
    for key, pins in j["textPins"].items():
        text = normalized(key)
        check(len(text) == s[key]["textChars"], key + " normalized length")
        for a, b, h in pins:
            check(digest(text[a:b].encode("utf-8")) == h, f"{key} pin {a}-{b}")
    template = j["method"]["templateControl"]
    for key, year in [("EX18", "2025"), ("PLAN26", "2026")]:
        text = normalized(key)
        body = text[text.index(template["fromInclusive"]):]
        check(len(body) == 5430 and body.count(year) == 8, key + " template")
        check(digest(body.replace(year, "YEAR").encode("utf-8")) == template["matchingSha256"], key)
    feed = raw("MA20260113").splitlines()
    for line, key in enumerate(("CC20250731", "CC20250722", "CC20250910"), start=72):
        accession = s[key]["accession"].encode("ascii")
        check(accession in feed[line - 1] and accession not in raw("MA" + key[2:]), key + " feed")
        check(b"<PRIVATE-TO-PUBLIC>" in raw(key + "DOC")[:370], key + " header")

    # Extract pp. 46–47 independently. Exclude the following MY PSU rows.
    proxy = normalized("PROXY2026")
    a = proxy.index("45 Table of Contents", 165000)
    rows = proxy[a:proxy.index("Additional Executive Compensation Practices", a)]
    def integers(pattern):
        return [int(x.replace(",", "")) for x in re.findall(pattern, rows)]
    f = j["formulaCheck"]
    check(integers(r"Variable Cash ([\d,]+)") == f["variableCashUSD"]["targets"], "proxy targets")
    check(integers(r"200% payout under Variable Cash Plan \(\$([\d,]+)\)") ==
          f["variableCashUSD"]["reported"], "proxy paid")
    check(integers(r"of target opportunity \(([\d,]+) shares\) becoming eligible to vest MY PSUs") ==
          f["SYperformanceUnits"]["eligibleForVestingShares"], "proxy single-year units")
    for fragment in ("$190.0 billion was automatically adjusted to $160.0 billion",
                     "$120.0 billion was automatically adjusted to $96.0 billion",
                     "$215.9 billion revenue $137.3 billion Non-GAAP Operating Income",
                     "Base Compensation Plan $130.0 billion 100% $71.0 billion 100%",
                     "Stretch Compensation Plan $160.0 billion (4) 200% $96.0 billion",
                     "straight-line interpolation", "GAAP operating income $130,387",
                     "Stock-based compensation expense 6,386", "Acquisition-related and other costs 471",
                     "Other 56 (3) Non-GAAP Operating Income $137,300"):
        check(fragment in proxy, "proxy " + fragment)
    return "154 bodies, 21 text pins, plan templates, correspondence dates and proxy awards verified"


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, help="retained source directory for full byte and text checks")
    opts = parser.parse_args()
    index = local_index()
    result = {"locks": "verified both files, links, metadata and pin bounds", "cash": formula(index),
              "eligible_units": 407045, "additional_eligible_units": 0,
              "source_bytes": "not supplied, original contents unchecked"}
    if opts.raw:
        result["source_bytes"] = filing_check(index, opts.raw)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
