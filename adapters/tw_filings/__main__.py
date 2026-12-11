"""Use the existing company Inline XBRL processor with an additive local catalog."""

import argparse
from pathlib import Path

from adapters import company_ixbrl as profile
from adapters.company_ixbrl.__main__ import provision
from wse.records import ROOT, digest, load


HERE = ROOT / "cases" / "tw20" / "filings"
CATALOG = HERE / "manifest.json"


def register(records):
    """Extend only this standalone process. Never replace an inherited issuer or byte pin."""
    extra = {item["url"]: item for item in records["artifacts"]}
    if (records["extends"] != profile.PROFILE
            or len(extra) != len(records["artifacts"]) or extra.keys() & profile.ARTIFACTS.keys()
            or records["companies"].keys() & profile.COMPANY_ENTRIES.keys()):
        raise ValueError("The supplemental filing catalog conflicts with its parent")
    profile.COMPANY_ENTRIES.update(records["companies"])
    profile.ARTIFACTS.update(extra)


def check_mapping(code, result, issuer):
    """Check exactly the selected FY2025 consolidated TWD fact used in a decision."""
    company = profile.COMPANY_ENTRIES[code]
    fact = issuer["extra"]["issuedRevenue"]
    chosen = [a for a in result["assertions"] if a["factId"] == fact["locator"]]
    if len(chosen) != 1:
        raise ValueError("Revenue locator is missing or ambiguous")
    target = chosen[0]
    expected = {
        "url": company["entryPoint"], "sha256": result["reportDigest"],
        "source": f"{code}-20f-fy2025", "unit": "TWD", "period": "2025",
        "scope": "group", "field": "ifrs-full:Revenue",
        "asOf": company["filedOn"], "value": target["value"],
    }
    if (issuer["code"] != code or any(fact[k] != v for k, v in expected.items())
            or company["accession"] not in fact["version"]
            or target["period"] != company["reportingPeriod"] or target["dimensions"]
            or target["concept"] != {"namespace": profile.IFRS_NAMESPACE, "localName": "Revenue"}
            or target["unit"] != {"namespace": "http://www.xbrl.org/2003/iso4217", "localName": "TWD"}
            or target["entity"] != {"scheme": profile.ENTITY_SCHEME, "identifier": company["cik"]}
            or target["valueState"] != "reported-value"
            or not any(s["fact"] == "issuedRevenue" for p in issuer["packages"] for s in p["screens"])):
        raise ValueError(f"{code} decision mapping differs from issued revenue")


def read_supplement(code):
    company = profile.COMPANY_ENTRIES[code]
    path = HERE / f"{code}.json"
    if digest(path.read_bytes()) != company["snapshot"]["sha256"]:
        raise ValueError(f"Damaged original-filing extract for {code}")
    result = load(path)
    validation = result["validation"]
    pinned = profile._new_validation(company)
    if (result["document"] != profile._document(code)
            or result["reportDigest"] != pinned["reportDigest"]
            or validation["taxonomy"] != pinned["taxonomy"]
            or validation["processor"] != pinned["processor"]
            or validation["diagnostics"] or not validation["valid"]
            or not validation["identityVerified"] or not validation["processorCompleted"]
            or not validation["taxonomyResolved"]
            or [a["factId"] for a in result["assertions"]] != company["factIds"]):
        raise ValueError(f"Extract does not match pinned report and processor for {code}")
    check_mapping(code, result, load(HERE.parent / "issuers" / f"{code}.json"))
    return result


def compare(expected, local):
    if (expected["assertions"] != local["assertions"]
            or expected["document"] != local["document"]
            or expected["reportDigest"] != local["reportDigest"]
            or expected["validation"]["taxonomy"] != local["validation"]["taxonomy"]
            or expected["validation"]["processedFactCount"] != local["validation"]["processedFactCount"]
            or local["validation"]["diagnostics"]):
        raise ValueError("Reprocessed original differs from reviewed report")


def check_coverage(ids):
    """Keep the filing population aligned to the dated issuer evidence."""
    rows = load(HERE / "coverage.json")["issuers"]
    population = {p.stem for p in (HERE.parent / "public").glob("[0-9][0-9][0-9][0-9].json")}
    if len(rows) != 20 or rows.keys() != population or not ids.keys() <= population:
        raise ValueError("Incomplete filing investigation")
    for code, row in rows.items():
        identity = load(HERE.parent / "public" / f"{code}.json")
        if (identity["code"] != code or row["issuer"] != identity["nameZh"]
                or row["domesticStatus"] != "domestic-original-unverified"):
            raise ValueError(f"Recheck filing identity or new domestic record for {code}")
        if code not in ids:
            if (row["secStatus"] != "no-match-on-register-screen" or row["matchedCik"]
                    or not row["issuerPages"]):
                raise ValueError(f"Recheck issuer access for {code}")
            continue
        report = (profile.read_snapshot(ids[code]) if ids[code] != code else read_supplement(code))
        validation = report["validation"]
        expected = {
            "secStatus": "offline-original-validated",
            "matchedCik": [report["document"]["cik"]],
            "entryPointSha256": report["reportDigest"],
            "url": report["document"]["entryPoint"],
            "filed": report["document"]["filedOn"],
            "accession": report["document"]["accession"],
            "documents": len(validation["taxonomy"]["sha256"]),
            "graphSha256": validation["taxonomy"]["graphSha256"],
            "processedFacts": validation["processedFactCount"],
            "diagnostics": [],
        }
        if any(row[k] != v for k, v in expected.items()):
            raise ValueError(f"Receipt and coverage disagree for {code}")
        yield code, ids[code], report


def main():
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("mode", choices=["check", "provision", "validate"])
    command.add_argument("--cache-dir", type=Path)
    args = command.parse_args()
    records = load(CATALOG)
    register(records)
    cache = profile.cache_directory(args.cache_dir)
    baseline = records["baseline"]
    ids = {**baseline, **{code: code for code in records["companies"]}}
    if len(ids) != 4:
        raise ValueError("Incomplete SEC cohort")
    if args.mode == "provision":
        provision(ids.values(), cache)
        print("Provisioned four filing graphs and pinned transforms")
        return
    for code, name, report in check_coverage(ids):
        if args.mode == "validate":
            compare(report, profile.read_report(name, cache_dir=cache))
        label = "offline originals" if args.mode == "validate" else "verified extract"
        print(code, label, report["validation"]["processedFactCount"], "facts", report["reportDigest"])


if __name__ == "__main__":
    main()
