"""Check retained Taiwan identity joins. Optionally rescan the pinned MOEA archive."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import parse_qs, urlsplit
import zipfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(test, subject):
    if not test:
        raise ValueError(f"Unverified coverage join for {subject}")


def normalize(value):
    return "".join(unicodedata.normalize("NFKC", value).split()).replace("臺", "台")


def subjects():
    issuers = read(HERE / "entities.json")
    actors = {}
    mol = {r["code"]: r for r in read(HERE / "labor-search.json")["subjects"]}
    paths = {p.stem for p in (ROOT / "cases/tw20/public").glob("????.json")}
    require(len(issuers) == len(paths) == 20 and {r["code"] for r in issuers} == paths, "cohort")
    for issuer in issuers:
        code = issuer["code"]
        path = f"cases/tw20/public/{code}.json"
        require(issuer["source"] == path and issuer["native"] == "t187ap03_L", path)
        twse = read(ROOT / path)["native"][issuer["native"]]
        fields = twse["fields"]
        require(twse["rowSha256"] == issuer["rowSha256"]
                and fields["出表日期"] == "1151211" and issuer["asOf"] == "2026-12-11"
                and fields["公司代號"] == code and fields["公司名稱"] == issuer["nameZh"]
                and fields["營利事業統一編號"] == issuer["businessId"], code)
        for actor in [issuer, *issuer["subsidiaries"]]:
            ban = actor["businessId"]
            require(re.fullmatch("[0-9]{8}", ban) and ban not in actors, ban)
            actors[ban] = actor
            key = code if actor is issuer else code + "-B"
            screen = actor["screen"]
            require(screen["molKey"] == key and mol[key]["name"] == actor["nameZh"], key)
            counts = screen["molGroups"]
            require(set(counts) == {"exactLsa", "exactOsh", "mixed", "nonexact"}
                    and all(mol[key][k] == v for k, v in counts.items()), key)
    require(len(actors) == len(mol) == 23, "distinct actors")
    return actors


def factory_scan(path, actors, receipt):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == receipt["sha256"], "changed MOEA archive")
    hits = {k: [] for k in actors}
    with zipfile.ZipFile(io.BytesIO(data)) as archive, archive.open("11510.csv") as source:
        rows = csv.DictReader(io.TextIOWrapper(source, encoding="utf-8-sig", newline=""))
        for number, row in enumerate(rows, 1):
            ban = row["統一編號"]
            if ban in actors:
                name = row["工廠名稱"]
                require(normalize(name).startswith(normalize(actors[ban]["nameZh"])), number)
                hits[ban].append(dict(row=number, registration=row["工廠登記編號"], name=name,
                                      status=row["工廠登記狀態"]))
        require(number == 101527, "archive row count")
    return hits


def reference_joins(actors):
    """Bind the retained agency candidate slices and each bank disposition to its own actor."""
    datasets = read(HERE / "env-sources.json")["datasets"]
    for key, expected_rows in (("DOC_P_15", 195), ("EMS_P_46", 1000)):
        dataset = datasets[key]
        require(dataset["rows"] == expected_rows, key)
        for ban, actor in actors.items():
            matches = []
            for entry in dataset["selected"]:
                item = entry["fields"]
                raw = item["actor_name"] if key == "DOC_P_15" else item["transgress_name"]
                name = normalize(actor["nameZh"])
                if item.get("ban") == ban:
                    match = "businessId"
                elif normalize(raw) == name:
                    match = "legalName"
                elif name.removesuffix("股份有限公司") in normalize(raw):
                    match = "substringOnly"
                else:
                    continue
                matches.append(dict(row=entry["row"], match=match))
            require(matches == actor["screen"]["moenvCandidates"][key], (ban, key))
    banks = {}
    for case in read(HERE / "incidents/banks.json"):
        url = urlsplit(case["sources"][0]["url"])
        ref, = parse_qs(url.query)["dataserno"]
        require(url.hostname == "www.fsc.gov.tw" and ref not in banks, ref)
        banks[ref] = case
    for issuer in read(HERE / "entities.json"):
        for child in issuer["subsidiaries"]:
            for ref in child["fscReferences"]:
                case = banks.pop(ref)
                require(case["entity"] == child["nameZh"] and case["code"] == issuer["code"]
                        and issuer["nameZh"] in case["relationship"]
                        and all(child[key] in case["relationship"] for key in
                                ("businessId", "bankCode", "affiliateCode", "obuCode")), ref)
    require(not banks, "unmapped FSC disposition")
    for case in read(HERE / "incidents/rights.json"):
        actor = actors[case["businessId"]]
        require(actor["code"] == case["code"] and actor["nameZh"] == case["nameZh"]
                and actor["usReference"].split("-MMC")[0] in case["order"], case["order"])


def verify(archive=None):
    actors = subjects()
    reference_joins(actors)
    sites = read(HERE / "labor-sites.json")
    register = read(HERE / "factories.json")
    groups = register["byBusinessId"]
    receipt = sites["sources"]["registrycsv"]
    require(register["sha256"] == receipt["sha256"] and groups.keys() == actors.keys(), "register")
    if archive is not None:
        require(factory_scan(archive, actors, receipt) == groups, "factory projection")
    row_ids, registrations = set(), set()
    for ban, group in groups.items():
        for row in group:
            require(normalize(row["name"]).startswith(normalize(actors[ban]["nameZh"]))
                    and row["status"] == "生產中" and row["row"] not in row_ids
                    and row["registration"] not in registrations, ban)
            row_ids.add(row["row"])
            registrations.add(row["registration"])
    for site in sites["sites"]:
        retained = dict(row=site["registryDataRow"], registration=site["registration"],
                        name=site["name"], status=site["status"])
        require(retained in groups[site["businessId"]], site["registration"])
    print(f"{len(actors)} legal actors, {len(row_ids)} registrations for {sum(map(bool, groups.values()))} actors."
          + (" Archive digest and all rows checked." if archive else " Retained joins only."))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, help="Original zip from labor-sites.json › sources › registrycsv")
    verify(parser.parse_args().registry)
