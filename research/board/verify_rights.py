"""Check the technical rights source trail. No network or protected documents needed by default."""
import argparse
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_filing(issuer, refs):
    snapshot = read(ROOT / f"adapters/company_ixbrl/snapshots/{issuer}.json")
    doc = snapshot["document"]
    code = "2330" if issuer == "tsmc" else "2303"
    public = read(ROOT / f"cases/tw20/public/{code}.json")
    research = read(ROOT / f"cases/tw20/research/{code}.json")
    esg = research["sources"][issuer + "-sustainability-fy2025-en"]
    reports = [r for r in refs if r["code"] == code]
    require(len(reports) == 2 and all(r["nameZh"] == public["nameZh"]
            and r["businessId"] == public["businessId"] for r in reports), "Wrong issuer scope " + code)
    sources = {r["url"]: r for r in reports}
    filing = sources[doc["entryPoint"]]
    require(filing["sha256"] == snapshot["reportDigest"] and doc["accession"] in filing["version"]
            and filing["filed"] == doc["filedOn"], "Changed filing " + code)
    require(sources[esg["url"]]["sha256"] == esg["sha256"], "Changed ESG source " + code)


def verify(archive=None, inventory=False):
    path = HERE / "authorities/rights.json"
    pin = read(HERE / "pins.json")[str(path.relative_to(ROOT))]
    require(hashlib.sha256(path.read_bytes()).hexdigest() == pin, "Review changed authority package")
    rules = read(path)
    index = {r["id"]: r for r in rules}
    require(len(rules) == 3 and set(index) == {"tw-tsa2", "tw-tsa7", "tw-tsa10"}, "Scope changed")
    for rule in rules:
        require(rule["url"] == "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0080028"
                and date.fromisoformat(rule["effective"]) == date(1996, 1, 17) + timedelta(days=2),
                "Check promulgation and effective date")
    issuers = index["tw-tsa7"]["companyEvidence"]
    for name in ("tsmc", "umc"):
        check_filing(name, issuers)
    case, = read(HERE / "incidents/rights.json")
    require(case["jurisdiction"] == "US" and case["businessId"] == "47217677"
            and case["order"] == "3:18-cr-00465-MMC (defendant 1)", "US proceeding identity changed")
    require(case["decision"] == case["penaltyDate"] == case["publication"] == "2020-10-28"
            and "2020-10-29" in case["dateBasis"], "Reconcile California and Taiwan dates")
    require(case["penalty"] == {"currency": "USD", "amount": 60_000_000}
            and all(case[k] is None for k in ("appeal", "reversal", "payment", "remediationCost",
                                             "statutoryExposure", "forecastLoss", "demonstratedAvoidedLoss")),
            "Review the US outcome and separate economic categories")
    sources = rules + index["tw-tsa2"]["editionEvidence"] + issuers + case["sources"]
    documents = {}
    for source in sources:
        url, digest = source["url"], source["sha256"]
        require(urlsplit(url).scheme == "https" and source["locator"] and source["rights"]
                and date.fromisoformat(source["retrieved"]) <= date(2026, 12, 12)
                and re.fullmatch("[a-f0-9]{64}", digest), "Incomplete receipt " + url)
        require(documents.setdefault(digest, url) == url, "Inconsistent source identity")
    require(len(documents) == 25 and len(set(documents.values())) == 25, "Incomplete source set")
    for digest, url in sorted(documents.items()):
        if inventory:
            print(digest, url, sep="\t")
        if archive:
            with (archive / digest).open("rb") as stream:
                require(hashlib.file_digest(stream, "sha256").hexdigest() == digest,
                        "Changed bytes require a new receipt and review: " + url)
    if not inventory:
        scope = "original bytes matched" if archive else "retained metadata only"
        print(f"Taiwan technology rights and historical US case · {len(documents)} sources · {scope}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Local files named by lowercase SHA-256")
    parser.add_argument("--inventory", action="store_true", help="Print SHA-256 and URL as TSV")
    args = parser.parse_args()
    verify(args.archive, args.inventory)
