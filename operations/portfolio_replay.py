"""Check the five-issuer transfer, recover prior decisions, and emit portable case histories."""
import argparse
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from wse.portfolio import BASE, OPEN, CHANGE, WITHDRAW, assess, require, wire
from wse.portfolio_brief import brief
from wse.records import ROOT, canonical, digest, load, index_unique
from tests.benchmark.portfolio import checked_lock

RESEARCH = ROOT / "research/tw20"
DATES = (OPEN, CHANGE, WITHDRAW)


def correspondence():
    hashes = {}
    for row in (RESEARCH / "interface.sha256").read_text().splitlines():
        sha, name = row.split()
        require(digest((ROOT / name).read_bytes()) == sha, "Repeat transfer after core change to " + name)
        hashes[name] = sha
    return hashes


def sequence(key, base):
    versions = []
    for day in DATES:
        r = assess({"id": key, "knowledge": day}, base)
        basis = {k: r[k] for k in ("mapping", "case", "request", "tests", "control")}
        require(digest(canonical(wire(basis))) == r["execution"]["inputSha256"], "Lean input drift")
        versions.append(r)
    require(len({r["decisionId"] for r in versions}) == 3, "Historical identity collision")
    require(assess({"id": key}, base) == versions[0], "Prior record changed after withdrawal")
    return versions


def controls(versions):
    alternatives = [index_unique(r["alternatives"], "option") for r in versions]
    require(all(x["fallback"] == alternatives[0]["fallback"] for x in alternatives), "Unexpected fallback drift")
    require(all(r["tests"] == versions[0]["tests"] for r in versions), "Unexpected public comparison drift")
    proposals = [{f["ruleId"]: f for f in x["proposal"]["findings"]} for x in alternatives]
    for a, b in zip(proposals, proposals[1:]):
        require(a.keys() == b.keys() and all(a[k] == b[k] for k in a if k != "control"), "Unaffected finding drift")
    require(proposals[0]["control"] != proposals[1]["control"], "Replacement did not change the control finding")
    require(versions[-1]["control"]["fit"] == "withdrawn" and proposals[-1]["control"]["evaluation"] == "unresolved",
            "Withdrawal must remove support")
    return [p["control"]["evaluation"] for p in proposals]


def write_case(out, versions, row):
    key = row["package"]
    out.mkdir(exist_ok=False)
    previous, entries = None, []
    for r in versions:
        payload = {"record": r, "previous": previous}
        previous = digest(canonical(payload))
        entries.append(canonical({**payload, "sha256": previous}) + b"\n")
    (out / "history.jsonl").write_bytes(b"".join(entries))
    lines = ["# " + key, "", "[Decision file](../../../cases/tw20/issuers/" + row["code"] +
             ".json) · [Three full records](history.jsonl) · [All decisions](../README.md)", "",
             "| Evidence through | Proposal | Control |", "| --- | --- | --- |"]
    for r, finding in zip(versions, row["control"], strict=True):
        lines.append(f'| {r["knowledgeDate"]} | {r["status"]} | {finding} |')
    lines += ["", "The fallback, public comparisons and unrelated findings remain unchanged. "
              "The last event withdraws the simulated record.", "",
              "備案、公開資料比較與不相關的查核結果不變。最後一次變動撤回模擬證據。", "",
              "~~~sh", "python -m wse.portfolio --request '" + json.dumps({"id": key, "knowledge": CHANGE}) + "'",
              "~~~", ""]
    for n, r in enumerate(versions):
        for lang in ("en", "zh-Hant"):
            title = ["Initial review", "Reassessment", "Withdrawal"][n] if lang == "en" else ["初審", "重新評估", "撤回"][n]
            lines += ["<details" + (" open" if n == 0 and lang == "en" else "") + ">", "<summary>" + title +
                      " · " + lang + "</summary>", "", brief(r, lang), "</details>", ""]
    (out / "README.md").write_text("\n".join(lines), encoding="utf-8")
    row["journalHead"] = previous


def run(out=None):
    lock = checked_lock()
    freeze = correspondence()
    old = load(RESEARCH / "first-15.json")["records"]
    now = load(BASE / "pins.json")["records"]
    require(set(old) == set(lock["cohort"]) - set(lock["transfer"]) and len(old) == 15, "Incorrect holdout")
    require(set(now) == set(lock["cohort"]) and all(old[c] == now[c] for c in old), "Transfer altered prior mappings")
    if out:
        out.mkdir(parents=True, exist_ok=False)
    rows = []
    with TemporaryDirectory() as wd:
        base = Path(wd)
        (base / "pins.json").write_bytes(canonical({"version": "1.0", "records": old}))
        for part in ("issuers", "public"):
            (base / part).mkdir()
            for code in old:
                f = Path(part) / (code + ".json")
                (base / f).write_bytes((BASE / f).read_bytes())
        for p in lock["packages"]:
            key, code = p["id"], p["code"]
            versions = sequence(key, BASE)
            if code in old:
                require(sequence(key, base) == versions, "Earlier assessment changed on transfer")
            states = controls(versions)
            statuses = [r["status"] for r in versions]
            expected = [p["results"][phase] for phase in ("initial", "changed", "unknown")]
            require(states == [v["control"] for v in expected] and statuses == [v["status"] for v in expected],
                    "Dated outcomes diverge from independent review for " + key)
            case = versions[0]["case"]
            row = {"code": code, "name": case["organization"]["name"], "package": key, "family": p["family"],
                   "title": case["decision"]["title"], "transfer": code not in old, "control": states, "status": statuses,
                   "comparisonCount": len(case["observations"]), "decisionIds": [r["decisionId"] for r in versions],
                   "unchangedFallback": True, "unchangedPublicEvidence": True, "priorReplay": True,
                   "bilingualBriefs": [digest(brief(r, lang).encode()) for r in versions for lang in ("en", "zh-Hant")]}
            if out:
                write_case(out / key, versions, row)
            rows.append(row)
    families = Counter(r["family"] for r in rows)
    result = {"interface": freeze, "dates": DATES, "families": families, "companies": len(now), "packages": len(rows),
              "unchangedPriorAssessments": 3 * sum(not row["transfer"] for row in rows),
              "transferAssessments": 3 * sum(row["transfer"] for row in rows), "matrix": rows}
    if out:
        (out / "matrix.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
        lines = ["# Taiwan 20 · Decision records", "",
                 "Open a question for each of its three dated assessments, English and Traditional Chinese briefs, "
                 "source and replay. Every proposal is hypothetical. Company selection implies no ranking.", "",
                 "各項假設決策均可查看三次評估、中英文摘要、出處及重現方法。名單不代表排名。", "",
                 "[Acceptance matrix](matrix.json) · [Procedure](../../research/tw20/interface.md) · "
                 "[Sources](../../cases/tw20/public/README.md) · [Independent review](../../research/tw20/review.md)", "",
                 "| Issuer | Question | Family | 12 Dec | 19 Dec | 23 Dec |", "| --- | --- | --- | --- | --- | --- |"]
        for row in rows:
            labels = [v.split("-")[0].capitalize() for v in row["status"]]
            lines.append("| " + " | ".join([row["code"] + " " + row["name"],
                         "[" + row["title"][0] + "](" + row["package"] + "/README.md)",
                         row["family"], *labels]) + " |")
        (out / "README.md").write_text("\n".join(lines) + "\n")
    print(len(now), "issuers,", len(rows), "decisions,", dict(families))
    print(result["unchangedPriorAssessments"], "unchanged prior assessments and", result["transferAssessments"],
          "new transfer assessments. All changed controls, historical records and unaffected plans checked.")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="New directory for complete bilingual replay packets")
    run(parser.parse_args().archive)
