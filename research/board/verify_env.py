"""Reconcile environmental records offline or additionally verify original public downloads."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import unicodedata
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def check(condition, description):
    if not condition:
        raise ValueError(f"Environmental source check failed: {description}")


def normalized(name):
    return "".join(unicodedata.normalize("NFKC", name).split()).replace("臺", "台")


def is_candidate(key, row, actors):
    name = normalized(row["actor_name" if key == "DOC_P_15" else "transgress_name"])
    return row.get("ban") in actors or any(stem in name for stem in actors.values())


def verify_download(directory, key, dataset, actors):
    path = directory / (key + (".zip" if "member" in dataset else ".csv"))
    payload = path.read_bytes()
    check(len(payload) == dataset["bytes"] and
          hashlib.sha256(payload).hexdigest() == dataset["source"]["sha256"],
          f"{key} changed. Retain as a new version for review.")
    if "member" in dataset:
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            payload = archive.read(dataset["member"])
    selected = {entry["row"]: entry["fields"] for entry in dataset["selected"]}
    parsed = csv.DictReader(io.StringIO(payload.decode("utf-8-sig"), newline=""))
    dates, found = [], set()
    for i, row in enumerate(parsed, 1):
        if key in ("DOC_P_15", "EMS_P_46"):
            dates.append(row["penalty_date"])
            check(is_candidate(key, row, actors) == (i in selected), (key, i, "candidate"))
        if i in selected:
            check(all(row[k] == v for k, v in selected[i].items()), (key, i, "fields"))
            found.add(i)
    check(i == dataset["rows"] and found == selected.keys(), f"{key} record count")
    if dates:
        check(dataset["penaltyDateBounds"] == [min(dates), max(dates)], f"{key} date bounds")


def run(directory=None):
    datasets = read("env-sources.json")["datasets"]
    cases = {case["id"]: case for case in read("incidents/env.json")}
    issuers = {e["code"]: e for e in read("entities.json")}
    actors = {a["businessId"]: normalized(a["nameZh"]).removesuffix("股份有限公司")
              for e in issuers.values() for a in [e, *e["subsidiaries"]]}
    check(len(actors) == 23, "actor population")
    selected = {k: {e["row"]: e["fields"] for e in v["selected"]} for k, v in datasets.items()}
    check(set(selected) == {"EIA_P_03", "EIA_P_10", "EIA_P_13", "EIA_P_14",
                            "DOC_P_15", "EMS_P_46", "MOEA_6569"}, "research corpus")
    if directory:
        for k, dataset in datasets.items():
            verify_download(directory, k, dataset, actors)

    # A project index identifies a developer. It cannot set a milestone or bind a branch approval.
    proposal = json.loads((ROOT / "cases/board/environment.json").read_text(encoding="utf-8"))
    developer = issuers["1101"]
    project = selected["EIA_P_13"][368]
    branch = selected["MOEA_6569"][95274]
    check(project["docno"] == "1090013P" and project["developer"] == developer["nameZh"]
          and "和平水泥廠" in project["title"] and "和平水泥廠" in proposal["site"]
          and proposal["entity"] == developer["businessId"] == "11913502"
          and branch["統一編號"] == "70749465" and "和平分公司" in branch["工廠名稱"], "Hoping")
    later = selected["EIA_P_03"][9]
    check(later["docno"] == "1140013P" and later["examconc"] == "審查中", "pending review")
    joint = selected["EIA_P_10"][543]
    check(joint["docno"] == "1060811A"
          and joint["developer"] == issuers["6505"]["nameZh"] + "等15家公司", "Mailiao boundary")
    for table, number, doc, code in (("EIA_P_10", 448, "1080051F", "2330"),
                                     ("EIA_P_14", 111, "1130034F", "2330"),
                                     ("EIA_P_14", 309, "1110504A", "6505")):
        item = selected[table][number]
        check(item["docno"] == doc and item["developer"] == issuers[code]["nameZh"], doc)

    # Link related proceedings without collapsing distinct dispositions or dropping a reversal.
    rows = {65: "env-ash-reversed", 97: "env-ash-followup", 156: "env-sampling"}
    check(set(cases) == set(rows.values()) | {"env-steel", "env-mailiao"}, "register population")
    check(selected["DOC_P_15"].keys() == set(rows) | {103} and
          selected["DOC_P_15"][103]["actor_name"] != issuers["6505"]["nameZh"], "unresolved short name")
    for number, key in rows.items():
        record, case = selected["DOC_P_15"][number], cases[key]
        check(case["order"] is None and record["control_id"] == "P5805146"
              and record["actor_name"] == case["entity"] == issuers["6505"]["nameZh"]
              and record["penalty_date"] == case["penaltyDate"].replace("-", "")
              and int(record["fine"]) == case["penalty"]["amount"]
              and case["sources"][0]["sha256"] == datasets["DOC_P_15"]["source"]["sha256"]
              and record["is_improve"] in case["remediation"], key)
    check(cases[rows[65]]["reversal"] == selected["DOC_P_15"][65]["appeal_results"] == "原處分撤銷"
          and cases[rows[97]]["related"] == rows[65] and cases[rows[65]]["related"] == rows[97]
          and cases[rows[97]]["reversal"] is None, "reversal boundary")
    record, case = selected["EMS_P_46"][594], cases["env-steel"]
    check(record["ban"] == issuers["2002"]["businessId"]
          and record["transgress_name"] == case["entity"] == issuers["2002"]["nameZh"]
          and record["document_no"] == case["order"] and record["penalty_date"] == case["penaltyDate"]
          and record["transgress_date"] == case["conduct"]
          and record["paymentstate"] == case["payment"] and record["is_improve"] in case["remediation"]
          and int(record["penalty_money"]) == case["penalty"]["amount"]
          and record["improve_deadline"] in case["remediation"]
          and case["sources"][0]["sha256"] == datasets["EMS_P_46"]["source"]["sha256"]
          and "環境教育法第23條第2款" in record["gist_define"], "Kaohsiung order")
    check(all(c["penalty"]["currency"] == "TWD" and c["demonstratedAvoidedLoss"] is None
              for c in cases.values()), "financial boundary")
    mode = "original downloads and projections" if directory else "retained projections only"
    print(f"Verified environmental joins across {len(datasets)} datasets and {len(cases)} cases ({mode}).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Directory of seven original downloads named as in env.md")
    run(parser.parse_args().archive)
