"""Reconstruct a dated, non-transactional issuer and parent crosswalk, offline.

Only the optional --original-dir path uses original GLEIF response bodies. The
shipped projections omit addresses and other fields unnecessary for this study.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime
from gzip import decompress
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TW = ROOT / "cases/tw20"
BOARD = ROOT / "research/board"
NETWORK = ROOT / "research/decision/network"
COPY = "2026-12-17T00:00:00Z"
API = "https://api.gleif.org/api/v1/lei-records"
REG = "RA000551"
ABSENT = ("unresolved", "unresolved")


def check(test, reason):
    if not test:
        raise ValueError(reason)


def unique(pairs):
    result = {}
    for key, value in pairs:
        check(key not in result, "duplicate key " + key)
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def digest(data):
    return sha256(data).hexdigest()


def compact(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def lei_ok(lei):
    if not re.fullmatch("[A-Z0-9]{18}[0-9]{2}", lei):
        return False
    # ISO 17442 LEI check digits. Syntactic evidence only.
    digits = "".join(str(int(ch, 36)) for ch in lei)
    return int(digits) % 97 == 1


def project(source, original):
    """One explicit, lossy projection of the referenced JSON:API response."""
    check(original["status"] == 200 and original["url"] == original["finalUrl"], "unexpected API response")
    receipt = {k: original[k] for k in ("url", "retrievedUtc", "sha256", "bytes")}
    x = json.loads(source, object_pairs_hook=unique)
    if original["id"] == "ra-tw":
        attr = x["data"]["attributes"]
        return dict(receipt, **{key: attr[key] for key in ("code", "internationalOrganizationName",
                                                           "localOrganizationName", "website")})
    receipt["copy"] = x["meta"]["goldenCopy"]["publishDate"]
    if isinstance(x["data"], list):
        m = x["meta"]["pagination"]
        receipt["total"] = m["total"]
        receipt["returned"] = len(x["data"])
        # The loose-name experiment only reports pagination, no other actors.
        if original["id"] == "name-cht-en":
            return receipt
        check(m["total"] == len(x["data"]) <= 1, "undetermined candidate count")
        if not x["data"]:
            return dict(receipt, candidate=None)
        r = x["data"][0]
        e, status = r["attributes"]["entity"], r["attributes"]["registration"]
        candidate = {
            "lei": r["id"], "legalName": e["legalName"]["name"],
            "jurisdiction": e["jurisdiction"], "authority": e["registeredAt"]["id"],
            "registeredAs": e["registeredAs"], "created": e["creationDate"],
            "entityStatus": e["status"], "registrationStatus": status["status"],
            "validatedAs": status["validatedAs"], "validatedAt": status["validatedAt"]["id"],
            **{key: status[key] for key in ("lastUpdateDate", "nextRenewalDate", "corroborationLevel")},
        }
        return dict(receipt, candidate=candidate)
    row = x["data"]
    a = row["attributes"]
    if row["type"] == "reporting-exceptions":
        return dict(receipt, **{key: a[key] for key in ("lei", "category", "reason", "validFrom", "validTo")})
    check(row["type"] == "relationship-records", "wrong relationship type")
    relation, status = a["relationship"], a["registration"]
    return dict(receipt, lei=relation["startNode"]["id"], parent=relation["endNode"]["id"],
                category=relation["type"], periods=relation["periods"], relationshipStatus=relation["status"],
                validFrom=a["validFrom"], validTo=a["validTo"], registrationStatus=status["status"],
                **{key: status[key] for key in ("corroborationLevel", "corroborationDocuments",
                                               "corroborationReference", "lastUpdateDate")})


def verify_ledger(original_dir):
    data = read(HERE / "gleif.json")["records"]
    for k, v in data.items():
        check(re.fullmatch(r"[a-z0-9-]{1,32}", k), "unexpected local record name")
        check(re.fullmatch("[0-9a-f]{64}", v["sha256"]) and v["bytes"] > 0, "bad receipt")
        check(v["url"].startswith("https://api.gleif.org/api/v1/"), "unrecognized host")
        if k != "ra-tw":
            check(v["copy"] == COPY and datetime.fromisoformat(v["retrievedUtc"]) >= datetime.fromisoformat(COPY),
                  "cross-vintage join " + k)
        if original_dir:
            path = original_dir / (k + ".json")
            body = path.read_bytes() if path.exists() else decompress((original_dir / (k + ".gz")).read_bytes())
            check(digest(body) == v["sha256"] and len(body) == v["bytes"], "changed original " + k)
            original = dict(v, id=k, status=200, finalUrl=v["url"])
            check(project(body, original) == v, "projection mismatch " + k)
    check(len(data) == 78, "ledger population")
    check(data["ra-tw"]["code"] == REG and data["ra-tw"]["localOrganizationName"] == "經濟部", "TW authority")
    return data


def find(registry, ban):
    key = "lei-" + ban
    v = registry[key]
    query = urlsplit(v["url"])
    check(v["url"].split("?")[0] == API and parse_qs(query.query) == {
        "filter[entity.registeredAs]": [ban], "filter[entity.jurisdiction]": ["TW"]}, "incorrect ID filter")
    candidate = v["candidate"]
    check(v["total"] == v["returned"] == int(candidate is not None), "partial result")
    if candidate:
        check(lei_ok(candidate["lei"]) and candidate["jurisdiction"] == "TW" and
              candidate["validatedAt"] == candidate["authority"] == REG and
              candidate["registeredAs"] == candidate["validatedAs"] == ban, "issuer identity mismatch")
    return candidate


def links(registry, key, company):
    if company is None:
        return ABSENT
    reasons = []
    for relation in ("direct", "ultimate"):
        r = registry[key + "-" + relation]
        check(r["lei"] == company["lei"] and lei_ok(r["lei"]), "wrong relationship subject")
        base = API + "/" + r["lei"] + "/" + relation + "-parent-"
        if "reason" in r:
            check(r["url"] == base + "reporting-exception" and
                  r["category"] == relation.upper() + "_ACCOUNTING_CONSOLIDATION_PARENT",
                  "wrong exception")
            reasons.append(r["reason"])
        else:
            check(lei_ok(r["parent"]) and r["url"] == base + "relationship" and
                  r["category"] == "IS_" + relation.upper() + "LY_CONSOLIDATED_BY",
                  "wrong relationship")
            reasons.append(r["parent"])
    return tuple(reasons)


def actor(row, registry):
    ban, name = row["businessId"], row["nameZh"]
    check(re.fullmatch("[0-9]{8}", ban), "preserve business ID as eight digits")
    c = find(registry, ban)
    direct, ultimate = links(registry, ban, c)
    return dict(businessId=ban, registeredName=name, query="lei-" + ban,
                lei=c and c["lei"], nameExact=c and c["legalName"] == name,
                registration=c and c["registrationStatus"], entity=c and c["entityStatus"],
                corroboration=c and c["corroborationLevel"], direct=direct, ultimate=ultimate)


def bank(row, bank, parent, registry, bank_sources):
    code = row["code"]
    checked = actor(bank, registry)
    rows = bank_sources["bankRows"][code]
    expected = [[bank["groupCode"], "", row["nameZh"]],
                [bank["groupCode"], bank["affiliateCode"], bank["nameZh"]],
                [bank["bankCode"], "", bank["nameZh"]], [bank["bankCode"], bank["obuCode"]]]
    for x, values in zip(rows, expected, strict=True):
        check(x["fields"][:len(values)] == values, "bank mapping " + code)
    for ref in bank["fscReferences"]:
        check(bank["businessId"] in bank_sources["sources"][ref + ".html"]["locator"], "bank identifier")
    checked.update(group=code, groupCode=bank["groupCode"], affiliateCode=bank["affiliateCode"],
                   bankCode=bank["bankCode"], obu=bank["obuCode"], rows=[x["row"] for x in rows],
                   fscIdentifiers=bank["fscReferences"], comparison="different-questions")
    if checked["direct"] == parent["lei"] == checked["ultimate"]:
        edge = registry[bank["businessId"] + "-direct"]
        p = find(registry, parent["businessId"])
        c = find(registry, bank["businessId"])
        start, = (p["startDate"] for p in edge["periods"] if p["type"] == "RELATIONSHIP_PERIOD")
        checked.update(comparison="same-pair", relationshipStart=start, parentCreation=p["created"],
                       childCreation=c["created"], relationEvidence=edge["corroborationLevel"],
                       reviewTiming=start < p["created"])
    return checked


def crosswalk(registry):
    directory = read(BOARD / "entities.json")
    fsc = read(BOARD / "bank-sources.json")
    founding = read(NETWORK / "foundry.json")
    supplier = read(NETWORK.parent / "apple/supplier.json")
    apple = read(NETWORK / "apple-list.json")
    matrix = read(ROOT / "research/tw20/matrix.json")
    filers = read(TW / "filings/coverage.json")["issuers"]
    twse = read(TW / "public/sources.json")["t187ap03_L"]
    pages = {r["code"]: r["page"] for r in apple["rows"]}
    purchases = {r["code"]: r for r in supplier["cohort"]}
    gas = {r["code"]: r["page"] for r in supplier["otherCommitments"]}
    awards = {r["twse"]: r for r in founding["selectedSupplierAwards"]}
    names = {r["customer"]: r["sourceIds"] for r in founding["customers"]}
    sources = {x["id"]: x for x in founding["sources"]}
    check(sources[apple["source"]]["sha256"] == apple["sha256"], "Apple list vintage")
    check(all(r["supplier"] == "TSMC" and r["shareOfTsmcSales"] is None and
              set(r["sourceIds"]) <= sources.keys() for r in founding["customers"]), "buyer link scope")
    check(len(awards) == 7 and len(names) == 5, "coverage of foundry links")
    for key, a in awards.items():
        check((a["awardNameZh"] == a["twseName"]) == (a["identityBasis"] == "exact Chinese name")
              and set(a["sourceIds"]) <= sources.keys(), "award match " + key)
    issuers, banks = [], []
    for row in directory:
        code = row["code"]
        issuer = read(TW / "issuers" / (code + ".json"))
        native = read(TW / "public" / (code + ".json"))
        record = native["native"]["t187ap03_L"]
        s = native["sources"]["t187ap03_L"]
        f = record["fields"]
        check(issuer["code"] == native["code"] == f["公司代號"] == code and
              f["營利事業統一編號"] == row["businessId"] == purchases[code]["businessId"] and
              f["公司名稱"] == row["nameZh"] == purchases[code]["nameZh"] and
              f["出表日期"] == "1151211" and s["sha256"] == twse["sha256"] and
              s["rowSha256"] == row["rowSha256"] == record["rowSha256"] and
              digest(compact(f)) == s["projectionSha256"], "TWSE projection " + code)
        ids = sorted(a["package"] for a in matrix if a["code"] == code)
        check(len(ids) == 2 and ids == sorted(p["id"] for p in issuer["packages"]), "package join")
        leads = {}
        if code in pages:
            leads[apple["source"]] = pages[code]
        if purchases[code]["match"] == "named":
            leads[purchases[code]["source"]] = purchases[code]["page"]
        if code in gas:
            leads["apple-gas-2025"] = gas[code]
        item = actor(row, registry)
        if code in awards:
            check(awards[code]["twseName"] == item["registeredName"], "inconsistent award candidate")
        filing = filers[code]
        item.update(code=code, twseRow=record["index"], publicName=issuer["name"], examples=ids,
                    form20F=filing.get("accession"), applePages=leads,
                    foundryAward=awards.get(code, {}).get("identityBasis"),
                    foundryCustomers=sorted(names) if code == "2330" else [])
        issuers.append(item)
        banks.extend(bank(row, b, item, registry, fsc) for b in row["subsidiaries"])
    subsidiaries = []
    for k, name, juris in (("name-az", "TSMC Arizona Corporation", "US-AZ"),
                           ("name-glob", "TSMC Global Ltd.", "VG"), ("name-na", "TSMC North America", None)):
        row = registry[k]
        c = row["candidate"]
        check(parse_qs(urlsplit(row["url"]).query) == {"filter[entity.legalName]": [name]} and
              row["total"] == row["returned"] == int(c is not None), "unresolved name response " + k)
        if c:
            check(name.casefold() == c["legalName"].casefold() and juris == c["jurisdiction"],
                  "name and jurisdiction")
        direct, ultimate = links(registry, k, c)
        subsidiaries.append(dict(query=k, filingName=name, candidate=c and c["lei"],
                                 direct=direct, ultimate=ultimate, basis="name only, check local records"))
    check(len(issuers) == len({i["code"] for i in issuers}) == 20 and len(banks) == 3, "cohort")
    all_rows = issuers + banks
    check(len(set(x["businessId"] for x in all_rows)) == 23 and
          len(set(x["lei"] for x in all_rows if x["lei"])) == 22, "unexpected duplicates")
    totals = {
        "issuers": len(issuers), "banks": len(banks), "packages": sum(len(x["examples"]) for x in issuers),
        "appleCandidates": sum(bool(x["applePages"]) for x in issuers),
        "appleRecords": sum(len(x["applePages"]) for x in issuers),
        "foundryCustomerNames": len(names), "listedAwardCandidates": len(awards),
        "awardInCohort": sum(bool(x["foundryAward"]) for x in issuers),
        "issuerSEC": sum(bool(x["form20F"]) for x in issuers),
        "issuerCandidates": sum(bool(x["lei"]) for x in issuers),
        "issuerExactName": sum(bool(x["nameExact"]) for x in issuers),
        "issuerRegistration": dict(Counter(x["registration"] or "unresolved" for x in issuers)),
        "issuerCorroboration": dict(Counter(x["corroboration"] or "unresolved" for x in issuers)),
        "issuerParentCodes": dict(Counter(x["direct"] for x in issuers)),
        "sameDirectAndUltimateValue": sum(x["direct"] == x["ultimate"] for x in all_rows if x["lei"]),
        "bankMatchedPairs": sum(x["comparison"] == "same-pair" for x in banks),
        "bankDatesNeedingReview": sum(bool(x.get("reviewTiming")) for x in banks),
        "candidateNameActiveIssuedFull": sum(bool(x["lei"] and x["nameExact"] and x["entity"] == "ACTIVE"
                                              and x["registration"] == "ISSUED"
                                              and x["corroboration"] == "FULLY_CORROBORATED")
                                          for x in all_rows),
    }
    return {"version": "research-relationships/1", "totals": totals, "copy": COPY,
            "scope": "Discovery only. No transaction, ultimate individual, authority, account or performance verified.",
            "credit": "FSC Securities and Futures Bureau via TWSE and Banking Bureau, Open Government Data License Taiwan 1.0. GLEIF LEI and LE-RD (CC0). WSE selection and comparison.",
            "issuers": issuers, "banks": banks, "subsidiarySearch": subsidiaries,
            "sourceIdsByCustomer": names,
            "awards": {k: [a["awardFor"], a["identityBasis"]] for k, a in awards.items()}}


def table(data):
    """Readable compact index. Field values and complete source paths stay in JSON."""
    headers = ["| TWSE | Study label | Business ID | Candidate LEI | Direct & ultimate | Apple pages | Other leads |",
               "| --- | --- | --- | --- | --- | --- | --- |"]
    reasons = {"NO_KNOWN_PERSON": "N", "NATURAL_PERSONS": "P", "NON_CONSOLIDATING": "C", "unresolved": "?"}
    for x in data["issuers"]:
        flags = []
        pages = " ".join(k + str(x["applePages"][s]) for k, s in (
            ("L", "apple-list-fy2022"), ("E", "apple-2022"), ("G", "apple-gas-2025")) if s in x["applePages"])
        if x["form20F"]:
            flags.append("20-F")
        if x["foundryAward"]:
            flags.append("IT award")
        if x["foundryCustomers"]:
            flags.append("5 buyers")
        lei = x["lei"] or "?"
        if x["registration"] == "LAPSED":
            lei += " †"
        if x["corroboration"] == "PARTIALLY_CORROBORATED":
            lei += " ‡"
        fields = [x["code"], x["publicName"], x["businessId"], lei, reasons[x["direct"]],
                  pages or "—", ", ".join(flags) or "—"]
        headers.append("| " + " | ".join(fields) + " |")
    check(all(x["direct"] == x["ultimate"] for x in data["issuers"]), "parent exceptions differ")
    return "\n".join(headers)


def verify(original_dir=None):
    registry = verify_ledger(original_dir)
    actual = crosswalk(registry)
    check(actual == read(HERE / "crosswalk.json"), "crosswalk changed")
    check(table(actual) in (HERE / "crosswalk.md").read_text(encoding="utf-8"), "issuer table changed")
    return actual["totals"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-dir", type=Path)
    parser.add_argument("--show", action="store_true", help="print the reconstructed crosswalk instead of comparing")
    args = parser.parse_args()
    result = crosswalk(verify_ledger(args.original_dir)) if args.show else verify(args.original_dir)
    print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))
