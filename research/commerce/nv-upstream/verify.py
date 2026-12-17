"""Offline integrity, scope and counterfactual checks. No external requests or writes."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import replace
from datetime import date, datetime
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

import advance
import observations
import options
import source_index
import stress

HERE = Path(__file__).resolve().parent
DAY = "2026-12-17"
PINS = {
    "design": options.PIN,
    "result": "4a28798e25808c881062cc7d80ff51d3757caaa8a0220b627a22b0fdbca026b6",
    "stress-design": stress.PIN,
    "stress": "a2e0ecc8b23e1c4fafb781ffb524bbd71bb8d57c06939fba64f6316d80cbfd97",
    "advance-design": advance.PIN,
    "advance": "1d228de49137f7e100b1b4dc1934fcb0733b0218289f147d7369f514ef19b76c",
    "series": "4f8d43675ea0c9c8320abe3a257df1ce521e77718629beca5ab1a7f42849cdfc",
    "sources": "cf06988e70b82d50fedc81a2cd251403b8182c5816ad46f3d548577ac97b116e",
    "ecosystem": "f8568ed5da445bbf271e612d3f7c1f74aaba0d27140620d8bacfc9ac6e8f0e6a",
    "revision": "a2f13fade2c9fa946c5b328b4c9d1bec312014c57a09094430df875d86b0fcc2",
}
HOSTS = {"data.sec.gov", "www.sec.gov", "investor.tsmc.com", "pr.tsmc.com", "investors.micron.com",
         "news.skhynix.com", "news.samsung.com", "developer.download.nvidia.com", "developer.nvidia.com",
         "docs.nvidia.com", "images.nvidia.com", "download.nvidia.com", "nvidianews.nvidia.com",
         "blogs.nvidia.com", "chinaselectcommittee.house.gov"}
SHA = re.compile("[a-f0-9]{64}")
check = options.require


def strict(entries):
    check(len(entries) == len(dict(entries)), "duplicate field")
    return dict(entries)


def day(value):
    check(date.fromisoformat(value).isoformat() == value and value <= DAY, "invalid date")
    return value


def load():
    docs = {}
    for name, pin in PINS.items():
        data = (HERE / (name + ".json")).read_bytes()
        check(sha256(data).hexdigest() == pin, "changed input " + name)
        docs[name] = json.loads(data.decode(), object_pairs_hook=strict)
    return docs


def span(rec):
    check(0 <= rec["start"] < rec["stop"] and SHA.fullmatch(rec["sha256"]), "evidence locator")


def ledger(data):
    records = data["sources"]
    check(day(data["acquired"]) == DAY, "retrieval edition")
    check(len(records) == len({v["url"] for v in records.values()}), "duplicate URL")
    check(Counter(v["kind"] for v in records.values()) ==
          {"filing": 31, "index": 6, "technical": 10, "release": 24, "call": 3, "report": 6, "policy": 2},
          "receipt counts")
    for key, r in records.items():
        for link in (r["url"], r["finalUrl"]):
            url = urlsplit(link)
            check(url.scheme == "https" and url.netloc in HOSTS and not url.fragment, "source host " + key)
        check(r["kind"] in data["rights"] and r["dateBasis"] and r["period"] and r["locator"], key)
        check(r["bytes"] > 0 and SHA.fullmatch(r["sha256"]), "hash " + key)
        check(r["root"].isascii() and r["root"].strip(), "root")
        check(day(r["known"]) <= datetime.fromisoformat(r["retrievedUtc"]).date().isoformat() == DAY,
              "source date " + key)
        if "anchor" in r:
            span(r["anchor"])
        if r["kind"] == "filing":
            index = records[r["index"]]
            check(index["kind"] == "index", "submissions missing")
            cik, accession = r["url"].split("/")[-3:-1]
            check(r["accession"].replace("-", "") == accession and
                  index["url"].endswith("CIK" + cik.zfill(10) + ".json"), "join " + key)
            check(r["known"] == max(day(r["filingDate"]), day(r["acceptedUtc"][:10])), "filing time")
            if "parent" in r:
                parent = records[r["parent"]]
                check(all(r[k] == parent[k] for k in ("accession", "known", "issuer", "period", "root")),
                      "exhibit mismatch")
        if r["kind"] == "report" or key in ("nv-branch", "nv-rel-archive"):
            check(r["known"] == DAY, "retrieval-only observation")
    for r in data["excludedAttempts"]:
        check(r["id"] not in records and r["error"] and day(r["attemptedUtc"][:10]) == DAY, "exclusion")
    audit = sorted((r["period"],r["reviewedInYear"],r["reviewedInTwo"]) for r in records.values()
                   if r["kind"] == "report")
    check([(a,b) for _,a,b in audit] == [(55,95),(70,93),(25,93),(67,93),(48,91),(45,93)], "audit coverage")
    articles = [v for v in records.values() if v["kind"] == "release"]
    check(sum(bool(v["articleStamps"]) for v in articles) == 9, "article date metadata")
    for v in articles:
        check(v["known"] == max([day(v["dateline"])] + [day(x["utcDay"]) for x in v["articleStamps"]]),
              "backdated release")
    check(records["nv-az2"]["known"] == "2026-06-01" and records["nv-az"]["known"] == "2025-04-14",
          "news version")
    check(records["nv-az"]["paragraphDigest"] ==
          "b0a629a1cace277bf1d4b61e82e4a71325bdf417141f9cd7733a544f3f295b86", "shared article content")
    check(records["us-jan"]["modified"] == "Thu, 30 Jan 2025 15:19:32 GMT" and
          records["us-jan"]["sha256"] == "552aca5e232b7438d36cebb2cd6dd90a9a00eecb750c2bbeb1119a46cc49d21d",
          "letter identity")
    check({s["field"]:s["utcDay"] for s in records["us-jan-date"]["articleStamps"]} ==
          {"article:published_time":"2025-01-30", "article:modified_time":"2026-09-09"}, "letter posting history")
    return records


def scope(records, series):
    for family in ("manufacturing", "wafer", "minerals", "drivers"):
        for row in series[family]:
            check(row["known"] == records[row["source"]]["known"], family + " publication date")
    m, w, f, d = [series[k] for k in ("manufacturing", "wafer", "minerals", "drivers")]
    check([x["year"] for x in m] == list(range(2021, 2027)), "annual filings")
    check([x["h20Token"] for x in m] == [False]*5 + [True], "H20 comparison")
    for x in m:
        span(x["section"])
        names = set(x["reportedInManufacturing"])
        early = x["year"] <= 2023
        check({"wafers", "memory"} <= names and ("cowos" in names) != early, "manufacturing coverage")
        check(x["samsungMemory"] == ("Samsung Semiconductor, Inc." if early else "Samsung Electronics"),
              "issuer reference")
        if x["year"] > 2021:
            span(x["leadTimeSpan"])
    check([x["year"] for x in w] == [x["year"] for x in f] == list(range(2021, 2026)), "calendar years")
    check([x["namedInParagraph"] for x in w] == [True]*4 + [False], "negative control")
    check([x["capacityRelation"] for x in w] == ["approximately"]*4 + ["above"], "qualifier")
    check([x["shippedK"] > x["capacityK"] for x in w] == [True]*2 + [False]*3, "shipment ratios")
    check(sum(x["capexNtdM"] for x in w) == 5100103, "capex sum")
    for x in w:
        for witness in x["spans"].values():
            span(witness)
    check([x["responsePct"] for x in f] == [None, None, None, 100, 100], "response scope")
    for x in f:
        cols = ("compliant", "active", "underReview", "inactiveOrReclassified", "unauditedOrUncertified")
        check(sum(x[k] for k in cols) == x["upTo"], "mineral categories")
        check(str(x["year"]) + "-12-31" < day(x["asOf"]) <= x["known"], "RMAP clock")
        span(x["incompleteOriginSpan"])
        span(x["countSpan"])
    check([x["known"] for x in d] == ["2024-01-16","2024-02-22","2024-02-23","2024-06-06"], "driver clock")
    check([x["subdeviceIds"] for x in d] == [[]] + [["198B", "198C"]]*3, "technical references")
    for x in d[1:3]:
        web, package = records[x["source"]], records[x["package"]]
        check(web["sha256"] == x["memberHash"] and web["root"] == package["root"], "documentation")
        check(x["version"] in package["url"] and day(x["memberMtimeUtc"][:10]) <= x["known"], "member")
    check(d[1]["known"] < "2025-04-09" < records["nv-8k25"]["known"] < w[3]["known"], "cutoff")
    check(f[3]["asOf"] < "2025-04-09" < f[3]["known"], "hidden audit snapshot")


def projection(sources, series, rows, revision):
    check(rows == observations.make(sources, series), "changed map")
    check(len(rows) == 105 and len({r["source"] for r in rows}) == 59 and
          len({r["root"] for r in rows}) == 56, "map coverage")
    check(Counter(r["status"] for r in rows) == {"documented": 103, "unknown": 2}, "status coverage")
    fields = set("id known period from to relationship status en zh limit limitZh source issuer url locator sha256 root".split())
    check([x["known"] for x in rows] == sorted(x["known"] for x in rows), "chronology")
    previous = [revision["supersededObservation"] if r["id"] == "UP-075" else r for r in rows]
    previous.sort(key=lambda r:(r["known"],r["source"],r["to"],r["relationship"]))
    previous_bytes = (json.dumps(previous, ensure_ascii=False, indent=2) + "\n").encode()
    check(sha256(previous_bytes).hexdigest() == revision["supersededMapHash"], "unrelated date changes")
    original = [r for r in previous if r["id"] < "UP-100"]
    original_bytes = (json.dumps(original, ensure_ascii=False, indent=2) + "\n").encode()
    check(sha256(original_bytes).hexdigest() == "9e7f7b576047158cb35bfe57eac598dff12febd78b26ce079acefb10184a2f10",
          "original map changed")
    for n, r in enumerate(sorted(rows, key=lambda x: x["id"]), 1):
        check(set(r) == fields and all(isinstance(x,str) and x.strip() for x in r.values()), "map fields")
        check(r["id"] == f"UP-{n:03d}", "map identifier")
        check(all(len(r[k]) <= 240 for k in ("en", "zh", "limit", "limitZh")), "display length")
        src = sources[r["source"]]
        check(all(r[k] == src[k] for k in ("known", "period", "issuer", "url", "locator", "sha256", "root")),
              "map lineage")
    for a,b in (("nv-sk","sk-my"), ("nv-ss","ss-nv"), ("nv-535","drv-550-54-14"), ("us-jan","us-jan-date")):
        check(sources[a]["root"] == sources[b]["root"], "related publications")


def timing(a):
    spec, r = a["design"], a["result"]
    check(r == options.run() and not r["permission"], "timing replay")
    n = r["worlds"]
    check(n == 2*24*6 and r["lineReviews"] == 4*n and r["affected"] == 2*n, "denominators")
    check(r["observerAlertDay"] == 6 and r["observerMissedWindowDays"] == 5, "observer date")
    bound = r["anonymousBound"]
    check(bound["possible"] == [list(x) for x in combinations(range(4), 2)], "slot ambiguity")
    check(len(bound["rules"]) == 16, "anonymous rules")
    for rule in bound["rules"]:
        z = len(rule["marked"])
        check(rule["maximumMiss"] == min(2,4-z) and rule["maximumExtra"] == min(2,z), "slot error bound")
    for name, c in spec["scenarios"].items():
        for mode in ("main", "free-preservation", "closed"):
            v = r[mode][name]
            t = v["totals"]
            # By symmetry each of the two affected lines is assigned any particular
            # slot in 1/4 of worlds and that slot has an offer in half of those.
            times = (c["offer"], max(c["offer"], c["hq"]))
            possible = sum(d >= arrival for d in spec["slotDeadlines"] for arrival in times)
            if mode == "closed":
                possible = 0
            if mode == "free-preservation":
                possible = 6
            check(t["creditCount"] == possible*n//8, "analytical value " + name)
            check(t["credits"] == spec["creditPerTimelyOffer"]*t["creditCount"], "credit units")
            check(t["credits"] + t["residual"] == 2*n*spec["grossPerAffected"], "residual")
            check(t["missed"] == t["falseAdverse"] == 0, "correct-label assumption")
            check(t["pending"] == 2*n*(c["hq"] > 1) and t["unnecessaryDeferrals"] == t["pending"]//2,
                  "review partition")
            check(t["lineDays"] == n*max(c["hq"]-1,0), "unaffected line-days")
            check(sum(v["worldsByCredits"].values()) == n, "credit histogram")
    check([x["breakEven"] for x in r["comparisons"]] == ["6/47", "75/322", "12/35"], "cost thresholds")
    check(r["AtoCInteraction"] == 7500, "timing complementarity")


def reliance(a):
    spec, r = a["design"], a["stress"]
    check(r == stress.run() and not r["permission"], "reliance replay")
    rows = {tuple(v[:3]): dict(zip(r["columns"][3:], v[3:], strict=True)) for v in r["cells"]}
    check(len(rows) == 189, "reliance history cells")
    check(rows["common-wrong", "ready", "terms"]["invalidEarly"] == 108, "duplicate roots")
    check(rows["common-correct", "ready", "separate"]["unnecessaryOpen"] == 288, "abstention cost")
    check(rows["common-correct", "ready", "separate"]["withOrdinaryFallback"] == 144, "recovery cost")
    check(rows["ready", "ready", "separate"]["earlyHonored"] ==
          a["result"]["main"]["D"]["totals"]["creditCount"], "bridge")
    # Isolate term and time changes. No reliance on combined defects in a history.
    file = stress.snapshot(spec, ({0,1}, (1,2,3,0), {1,2}), "ready", "ready", 0)
    judgments = stress.assess(file, "separate")
    letter = file.letters[0]
    def early(c, clock=0):
        return list(stress.proposals(replace(file, letters=(c,)), "separate", judgments, clock))

    check(early(letter) == [letter], "eligible booking")
    for kw in ({"revision":1}, {"line":1}, {"slot":2}, {"issuer":"other"}, {"ceiling":59999},
               {"effective":1}, {"through":-1}, {"original_cutoff":-1}):
        check(not early(replace(letter, **kw)), "unbound letter " + str(kw))
    check(early(replace(letter, signed=1, effective=1, through=1),1), "same-day clock")
    check(not early(replace(letter, signed=2, original_cutoff=3),2), "late after current cutoff")
    check(not early(letter,1), "stale signature replay")
    check(stress.assess(replace(file, findings=()), "separate") == (True,None,None,False),
          "withholding stays unresolved")


def anticipation(a):
    r = a["advance"]
    check(r == advance.run() and not r["permission"], "advance replay")
    check(r["cutoff"] == "2025-04-07" and r["extension"] == "2025-04-14", "reservation dates")
    timing = {(k,w,d): (ready, query) for k,w,d,ready,query in r["timing"]}
    check(len(timing) == 96, "time grid")
    check(timing["us-jan-date",65,2] == (True,True), "exact deadline")
    check(timing["us-jan-date",66,2] == (True,False), "lost day")
    check(timing["nv25",41,0] == (False,False), "February warning")
    p = r["policiesIfTimely"]
    check(sorted(v["credits"] for k,v in p.items() if k.startswith("watch-")) == [18,18,36,36,54,54],
          "selection risk")
    for row in p.values():
        check(row["credits"] + row["missedCredits"] == 72, "advance opportunity")
        check(row["credits"] + row["nonproductiveDossiers"] == row["dossiers"], "advance workload")
    check(int(p["calendar"]["costPerWorld"]) - int(p["precheck"]["costPerWorld"]) == 550, "diligence cost")


def replay(docs, directory):
    import intake
    import harvest
    intake.BASE = directory.resolve(strict=True)
    # Fail before parsing any source body whose bytes do not match this edition.
    for key, m in docs["sources"]["sources"].items():
        check(sha256(intake.read(key)).hexdigest() == m["sha256"], "different body " + key)
    ledger_out, series_out = harvest.build()
    check(ledger_out == docs["sources"], "public receipts changed")
    check(series_out == docs["series"], "observation extraction changed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, help="Optional local directory of original receipt pairs")
    args = parser.parse_args()
    a = load()
    records = ledger(a["sources"])
    check(source_index.make(a["sources"], a["ecosystem"]) == (HERE/"SOURCES.md").read_text(),
          "citation index")
    scope(records, a["series"])
    projection(records, a["series"], a["ecosystem"], a["revision"])
    timing(a)
    reliance(a)
    anticipation(a)
    if args.raw_dir:
        replay(a, args.raw_dir)
    print(f"UP verified {len(records)} receipts, {len(a['ecosystem'])} map rows, "
          f"{a['result']['worlds']} worlds, {len(a['stress']['cells'])} reliance cells "
          f"and {len(a['advance']['timing'])} calendar cases. "
          f"Originals {'replayed' if args.raw_dir else 'not read (offline)'}.")


if __name__ == "__main__":
    main()
