"""Compile the bounded explorer from actual decisions. No second policy implementation in JS."""
from base64 import b64encode
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import argparse
import gzip
import shutil

from adapters.xbrl import read_report
from apps.published import pin_reader
from wse.change_export import xbrl_zip
from wse.portfolio import BASE, OPEN, CHANGE, WITHDRAW, CHALLENGES, assess, require
from wse.portfolio_brief import brief
from wse.records import ROOT, canonical, decode_json, digest, load

DATES = (OPEN, CHANGE, WITHDRAW)
UI = ROOT / 'apps/portfolio'
ART = ROOT / 'docs/media/tw20'


def bundle(record):
    package = xbrl_zip(record)
    with ZipFile(BytesIO(package)) as archive:
        receipt = decode_json(archive.read("validation.json"))
        raw = archive.read("assessment.json")
        require(receipt["valid"] and receipt["reportDigest"] == digest(raw), "XBRL receipt differs")
        if record["request"]["challenge"] == "none":
            with TemporaryDirectory() as tmp:
                path = Path(tmp) / "report.json"
                path.write_bytes(raw)
                facts = read_report(path)["assertions"]
            require(len(facts) == 2 and all(
                f["entity"] == record["reportingEntity"] and f["period"] == record["actionDate"] + "T00:00:00"
                and f["lexicalDimensions"]["wse:DecisionAxis"] == record["decisionId"] for f in facts
            ), "Wrong XBRL scope")
            require({f["factId"]: f["value"] for f in facts} == {
                "assessmentStatus": record["status"],
                "assessedRuleCount": str(len(record["alternatives"][0]["findings"]))}, "XBRL assertion differs")
    return {"result": record, "en": brief(record, "en"), "zh-Hant": brief(record, "zh-Hant"),
            "xbrl": b64encode(package).decode("ascii")}


def build_case(case_id, directory):
    views, dates = {}, {}
    for day in DATES:
        views[day] = {}
        for challenge in CHALLENGES:
            r = assess({"id": case_id, "knowledge": day, "challenge": challenge})
            views[day][challenge] = bundle(r)
            if challenge == "none":
                dates[day] = r["status"]
    d = r["case"]["decision"]
    org = r["case"]["organization"]
    packed = gzip.compress(canonical(views), compresslevel=6, mtime=0)
    sha = digest(packed)
    name = case_id + "-" + sha[:16] + ".bin"
    (directory / "data" / name).write_bytes(packed)
    return {"id": case_id, "code": org["code"], "name": [org["name"], org["shortZh"]], "sector": org["sector"],
            "title": d["title"], "family": d["family"], "path": "data/" + name, "sha256": sha, "dates": dates}


def copy_assets(directory):
    for f in (UI / "index.html", UI / "app.js", UI / "style.css", ART / "taiwan.svg", ART / "social.png"):
        shutil.copyfile(f, directory / f.name)
    (directory / ".nojekyll").touch()
    pin_reader(directory, ["index.json"])


def compile_site(directory, jobs):
    require(not directory.exists() or not any(directory.iterdir()), "Supply an empty output path")
    (directory / "data").mkdir(parents=True)
    ids = [p["id"] for code in load(BASE / "pins.json")["records"]
           for p in load(BASE / "issuers" / f"{code}.json")["packages"]]
    require(len(ids) == len(set(ids)) == 40, "Expected all 40 distinct decisions")
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        items = list(pool.map(partial(build_case, directory=directory), ids))
    notes = load(BASE / "review-notes.json")
    require(notes.keys() <= set(ids) and all(isinstance(pair, list) and len(pair) == 2 and
            all(isinstance(v, str) and v.strip() for v in pair) for pair in notes.values()),
            "Unmatched or incomplete review note")
    index = {"version": "1.1", "dates": DATES, "challenges": CHALLENGES, "items": items, "reviewNotes": notes}
    (directory / "index.json").write_bytes(canonical(index))
    copy_assets(directory)
    print(f'{len(items)} cases, {len(items)*len(DATES)*len(CHALLENGES)} rendered Lean decisions and Arelle packages')
    print("Index SHA-256", digest(canonical(index)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=2, choices=range(1, 9))
    args = parser.parse_args()
    compile_site(args.output, args.jobs)
