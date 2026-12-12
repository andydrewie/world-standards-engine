"""Check banking case joins offline, optionally also the original public bytes."""

import argparse
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
UNITS = {"2881": "fbunit.html", "2882": "caunit.html", "2891": "ctunit.html"}


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf8"))


def require(ok, context):
    if not ok:
        raise ValueError(f"Review bank source or interpretation before reuse • {context}")


def text_digest(text):
    return hashlib.sha256(re.sub(r"\s+", "", text).encode()).hexdigest()


def provisions(path, expected):
    """Reproduce selected article digests for the exact historical downloads."""
    if path.suffix == ".pdf":
        text = subprocess.check_output(["pdftotext", "-layout", str(path), "-"]).decode()
        text = re.sub(r"\s+", "", text)
        require("115年07月版" in text, path.name)
        body = text.split("第二十七條業務委託")[1].split("23第二十七條之一")[0]
        require(text_digest(body) == expected["27"], path.name)
        return
    page = path.read_text(encoding="utf8")
    for number, digest in expected.items():
        # The MOJ snapshots put each provision's text in the line after its number.
        pattern = rf'第 {number} 條(?:</a>)?</div><div class="col-data"><div class="law-article">\s*([^\n]+)'
        article, = re.findall(pattern, page)
        text = html.unescape(re.sub(r"<[^>]+>", "", article))
        require(text_digest(text) == digest, f"{path.name} 第 {number} 條")


def check_downloads(archive, data):
    for filename, source in data["sources"].items():
        path = archive / filename
        require(hashlib.sha256(path.read_bytes()).hexdigest() == source["sha256"], filename)
        if filename in data["provisionDigests"]:
            provisions(path, data["provisionDigests"][filename])
    lines = (archive / "bank.csv").read_text(encoding="utf-16").splitlines()
    for code, chain in data["bankRows"].items():
        for row in chain:
            fields = lines[row["row"] - 1].split("\t")[:3]
            require(fields == [f'="{v}"' for v in row["fields"]], row["row"])
        bank, unit = [r["fields"][2] for r in chain[-2:]]
        page = (archive / UNITS[code]).read_text(encoding="utf8")
        require(bank in page and unit in page, code)


def run(archive=None):
    data = read("bank-sources.json")
    sources = data["sources"]
    pairs = {(rec["url"], rec["sha256"]) for rec in sources.values()}
    require(len(pairs) == len(sources) == 49, "source population")
    require(data["bankRows"].keys() == UNITS.keys(), "group coverage")
    entities = {row["code"]: row for row in read("entities.json")}
    for code, chain in data["bankRows"].items():
        parent = entities[code]
        child, = parent["subsidiaries"]
        require([r["fields"] for r in chain] == [
            [child["groupCode"], "", parent["nameZh"]],
            [child["groupCode"], child["affiliateCode"], child["nameZh"]],
            [child["bankCode"], "", child["nameZh"]],
            [child["bankCode"], child["obuCode"], child["nameZh"].removesuffix("股份有限公司") + "國際金融業務分行"],
        ], code)
        unit = parse_qs(urlsplit(sources[UNITS[code]]["url"]).query)["bank_no"]
        require(unit == [child["obuCode"]], code)

    cases = read("incidents/banks.json")
    require(len({c["order"] for c in cases}) == len(cases) == 4, "distinct orders")
    for case in cases:
        child, = entities[case["code"]]["subsidiaries"]
        first = case["sources"][0]
        ref, = parse_qs(urlsplit(first["url"]).query)["dataserno"]
        require(ref in child["fscReferences"] and case["entity"] == child["nameZh"]
                and child["businessId"] in first["locator"], case["id"])
        for rec in case["sources"]:
            require((rec["url"], rec["sha256"]) in pairs, rec["locator"])
        exposure = case["statutoryExposure"]
        require(exposure["currency"] == case["penalty"]["currency"] == "TWD"
                and exposure["low"] <= case["penalty"]["amount"] <= exposure["high"]
                and all(case[key] is None for key in ("remediationCost", "forecastLoss", "demonstratedAvoidedLoss")),
                case["id"])
        if archive:
            body = (archive / f"{ref}.html").read_text(encoding="utf8")
            year, month, day = map(int, case["penaltyDate"].split("-"))
            markers = [case["order"], case["entity"], child["businessId"], case["publication"],
                       f"{year-1911}年{month}月{day}日", f'{case["penalty"]["amount"]//10000:,}萬元']
            require(all(v in body for v in markers), ref)

    laws = read("authorities/banks.json")
    require({a["id"] for a in laws} == {"bank-" + k for k in (
        "obu", "policy", "notice", "continuity", "contract", "subcontract", "offshore")}, "law coverage")
    for law in laws:
        rec = sources["offshoreall.html" if law["id"] == "bank-obu" else "out.html"]
        require(law["sha256"] == rec["sha256"] and law["url"] == rec["url"], law["id"])
    digests = data["provisionDigests"]
    for older, newer, changed in [("out2023.html", "out.html", {"3", "13"}),
                                   ("bank2019.html", "banks.html", set())]:
        require(digests[older].keys() == digests[newer].keys(), newer)
        require({k for k, v in digests[older].items() if v != digests[newer][k]} == changed, newer)
    require(digests["fb-40.pdf"]["27"] == digests["fb-132.pdf"]["27"]
            and sources["fb-40.pdf"]["sha256"] != sources["fb-132.pdf"]["sha256"], "edition distinction")
    if archive:
        check_downloads(archive, data)
    mode = "original downloads and projections" if archive else "retained projections only"
    print(f"Verified three bank identities, four FSC dispositions and seven banking mappings ({mode}).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Directory of original receipts as named in bank-sources.json")
    run(parser.parse_args().archive)
