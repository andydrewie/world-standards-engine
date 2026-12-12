"""Verify board labor projections offline. Optionally compare pinned official downloads."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import unicodedata
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def norm(name):
    return "".join(unicodedata.normalize("NFKC", name).split()).replace("臺", "台")


def compare_files(archive, search, registry, incidents):
    sources = {**search["sources"], **registry["sources"]}
    for key in ("lsa1csv", "lsa2csv", "oshacsv", "registrycsv", "factoriescsv"):
        digest = hashlib.sha256((archive / key).read_bytes()).hexdigest()
        check(digest == sources[key]["sha256"], f"Changed snapshot {key}. Reassess under a new version.")
    with (archive / "factoriescsv").open(encoding="utf-8-sig", newline="") as stream:
        check(list(csv.DictReader(stream))[0]["下載連結"] == sources["registrycsv"]["url"], "Registry URL")
    with zipfile.ZipFile(archive / "registrycsv") as zf, zf.open("11510.csv") as stream:
        fields = {"name": 0, "registration": 1, "address": 3, "businessId": 6,
                  "registeredRoc": 9, "status": 10, "industries": 11, "products": 12}
        sites = {r["registryDataRow"]: r for r in registry["sites"]}
        rows = csv.reader(io.TextIOWrapper(stream, encoding="utf-8-sig", newline=""))
        next(rows)
        for i, row in enumerate(rows, 1):
            if i in sites:
                site = sites.pop(i)
                check(all(site[k] == row[j].strip() for k, j in fields.items()), f"Registry row {i}")
        check(i == 101527 and not sites, "Missing registry rows")
    names = {norm(r["name"]): r["code"] for r in search["subjects"]}
    candidates = re.compile("|".join(re.escape(key) for key in names))
    actual = {}
    for f in ("lsa1csv", "lsa2csv", "oshacsv"):
        with (archive / f).open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.reader(stream)
            next(rows)
            for i, row in enumerate(rows, 1):
                if not search["start"].replace("-", "") <= row[1] <= search["end"].replace("-", ""):
                    continue
                target = norm(row[4])
                hit = candidates.search(target)
                if not hit:
                    continue
                label = hit.group()
                note = row[-1] or None
                if note and "職災案" in note:
                    note = "[identity omitted] 職災案"
                key = names[label], norm(row[0]), norm(row[3])
                actual[f, i] = key, row, dict(
                    file=f, row=i, published=row[1], disposed=row[2], note=note,
                    matched=bool(re.fullmatch(re.escape(label) + r"(?:\([^()]*\))?", target)))
    for case in incidents:
        src = case["sources"][0]
        f, number = re.search(r"(\w+) data row (\d+)", src["locator"]).groups()
        _, row, _ = actual[f, int(number)]
        check(src["sha256"] == sources[f]["sha256"] and row[0] == case["agency"]
              and row[3] == case["order"] and row[4].split("(")[0] == case["entity"]
              and case["penalty"] == {"amount": int(row[7]), "currency": "TWD"}
              and row[1] == case["publication"].replace("-", "")
              and row[2] == case["penaltyDate"].replace("-", ""), case["id"])
    for subject in search["subjects"]:
        for ref in subject["references"]:
            for obs in ref["observations"]:
                key, _, values = actual.pop((obs["file"], obs["row"]))
                check(key == (subject["code"], ref["agency"], ref["order"])
                      and values == obs, ref["order"])
    check(not actual, "Missing official matches")


def verify(archive):
    search, registry, incidents = [read(name) for name in
                                   ("labor-search.json", "labor-sites.json", "incidents/labor.json")]
    roster = {}
    for issuer in read("entities.json"):
        for actor in [issuer, *issuer["subsidiaries"]]:
            screen = actor["screen"]
            if screen.get("molKey"):
                roster[screen["molKey"]] = (actor["nameZh"], screen["molGroups"])
    seen = set()
    for subject in search["subjects"]:
        code = subject["code"]
        counts = Counter()
        for ref in subject["references"]:
            key = (code, ref["agency"], ref["order"])
            check(key not in seen, f"Duplicate {key}")
            seen.add(key)
            obs = ref["observations"]
            kinds = {v["matched"] for v in obs}
            tag = "mixed" if len(kinds) == 2 else "name" if kinds == {True} else "nonexact"
            src = {"OSH" if o["file"] == "oshacsv" else "LSA" for o in obs}
            check(tag == ref["match"] and src == {ref["source"]}, f"Tag mismatch {key}")
            counts["exact" + ref["source"].title() if tag == "name" else tag] += 1
        expected = {k: subject[k] for k in ("exactLsa", "exactOsh", "mixed", "nonexact")}
        check(counts == Counter(expected) and roster.pop(code) == (subject["name"], expected), code)
    check(not roster and len(seen) == 134, "Incomplete population")
    for site in registry["sites"]:
        raw = (ROOT / site["identityPath"]).read_bytes()
        check(hashlib.sha256(raw).hexdigest() == site["identitySha256"]
              and json.loads(raw)["businessId"] == site["businessId"]
              and site["name"].startswith(json.loads(raw)["nameZh"]), site["registration"])
    orders = {(r["code"], norm(r["agency"]), norm(r["order"])) for r in incidents}
    check(len(orders) == len(incidents) and orders <= seen, "Duplicate or unsupported disposition")
    print(f"{len(search['subjects'])} subjects, {len(seen)} candidate groups, "
          f"{len(registry['sites'])} sites, {len(orders)} reviewed orders reconciled")
    if archive:
        compare_files(archive, search, registry, incidents)
        print("Reproduced from five pinned official files")
    else:
        print("Projection checks only. Supply --archive for native CSV and ZIP verification.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    verify(parser.parse_args().archive)
