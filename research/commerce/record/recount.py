"""Recount the retained atlas and confirm the boundary of the incremental branch.
Run at the repository root with python -m research.commerce.record.recount [--git].
"""
from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess

from wse import atlas, coverage
from wse.commerce import requirements
from wse.commerce.wire import need

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = json.loads((HERE / "baseline.json").read_text())
PERMITTED = {
    "ARCHITECTURE.md", "COVERAGE.md", "README.md", "README.zh-Hant.md", "STATUS.md",
    "apps/atlas/build.py", "docs/TREASURY-FLOW.md", "docs/atlas/README.md",
    "docs/atlas/README.zh-Hant.md", "lakefile.toml", "wse/coverage.py",
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def counts():
    catalog = atlas.catalog()
    registry = coverage.load_validated()
    domains = {}
    for name in sorted(registry["domains"]):
        selected = {k:v for k,v in catalog.items() if v["domain"] == name}
        by_rule = sorted(key for key, r in registry["rules"].items() if name in r["domains"])
        domains[name] = dict(entries=len(selected), questions=len(atlas.review_checks(selected)),
                             questionEntries=sum(bool(v.get("checks")) for v in selected.values()),
                             ruleIds=by_rule)
    need(sum(d["entries"] for d in domains.values()) == len(catalog), "missing domain")
    return dict(entries=len(catalog), questions=len(atlas.review_checks(catalog)),
                rules=len(registry["rules"]), domains=domains,
                trade={k:len(v.get("checks",[])) for k,v in catalog.items()
                       if v["domain"] == "trade-export-sanctions"})


def main():
    ap = ArgumentParser()
    ap.add_argument("--git", action="store_true", help="Also require development history and a clean tracked tree")
    args = ap.parse_args()
    facts = counts()
    need(facts == BASE["atlas"], "inherited catalog, question counts or rule-to-domain links changed")
    report = {k:facts[k] for k in ("entries", "questions", "rules")}
    report.update(domains=len(facts["domains"]), trade=facts["domains"]["trade-export-sanctions"])
    local = requirements.registry()
    report.update(separateVersion=local["version"], separateSources=len(local["sources"]),
                  professionalReview=local["review"])
    if args.git:
        old = BASE["application"]
        base = old["sha"]
        need(git("rev-parse", base+"^{tree}") == old["tree"], "old tree mismatch")
        need(len(git("ls-tree","-r","--name-only",base).splitlines()) == old["files"], "file count")
        git("merge-base","--is-ancestor",base,"HEAD")
        need(not git("status","--porcelain","--untracked-files=no"), "dirty tracked files")
        rows = git("diff","--no-renames","--name-status","--diff-filter=a",base,"HEAD").splitlines()
        changed = set()
        for row in rows:
            flag, name = row.split("\t",1)
            need(flag == "M" and name in PERMITTED, f"unexpected change to retained asset {row}")
            changed.add(name)
        report["base"] = base
        report["changedExisting"] = sorted(changed)
        report["unchangedExisting"] = old["files"] - len(changed)
    print(json.dumps(report,ensure_ascii=False,sort_keys=True))


if __name__ == "__main__":
    main()
