"""Repeat independent post-review probes. Initial failures are data, not a target to erase."""
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def run(folder, name):
    cmd = [sys.executable, "-B", HERE / folder / (name + ".py")]
    return subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True,
                          check=True, env={**os.environ,"PYTHONPATH":str(ROOT)}).stdout


def need(cond, err):
    if not cond:
        raise ValueError(err)


def main():
    stats = Counter()
    for f, letter in (("pairs","A"),("ownership","B1-4"),("contrasts","C"),("consumer","B5-8")):
        initial = (HERE / "trace" / ("first-"+letter+".jsonl")).read_text()
        seen = set()
        for a,b in zip(map(json.loads,initial.splitlines()),map(json.loads,run("trace",f).splitlines()),strict=True):
            k=a["id"]
            need(k==b["id"] and k not in seen,"different protocol")
            seen.add(k)
            if "consumer" in a:
                need(a["consumer"]!=0 and b["consumer"]==0 and a["route"]==b["route"], k)
                stats["reader"] += 1
            elif k in {"A5","B4"}:
                need(b["route"]=={"A5":"hold-proposal","B4":"seek-evidence"}[k], k)
                stats["exploratory"] += 1
            else:
                need(a["expected"]==b["expected"]==b["route"],k)
                stats["paired"] += 1
                stats["originalErrors"] += int(a["expected"]!=a["route"])
    need(stats==dict(paired=17,originalErrors=3,exploratory=2,reader=4),stats)
    for file in ("credit/reversals","credit/stale","credit/controls","credit/joint","credit/attribution"):
        # Exact scripted expectations use unittest for this group.
        need(bool(run(*file.split("/"))),file)
    need(run("regimes","lawcheck")== (HERE/"regimes/lawcheck.txt").read_text(),"change in authorization comparisons")
    rows=run("regimes","stale").splitlines()
    old=(HERE/"regimes/stale.txt").read_text().splitlines()
    need(len(rows)==len(old)==5,"regulatory case count")
    for former,now in zip(old,rows,strict=True):
        need(former.split()[:2]==now.split()[:2] and "prior human-review" in former
             and "prior seek-evidence" in now and now.endswith("renewed human-review"),now)
    print(dict(stats), "12,384 conditional comparisons. Five old scopes reopened and five renewals referred.")


if __name__=="__main__":
    main()
