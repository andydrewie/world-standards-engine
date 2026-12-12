"""Reproduce the independent CELL-18 exercise, preserving the original head."""
from argparse import ArgumentParser
from copy import deepcopy
from pathlib import Path

from wse.commitment import evidence
from wse.followthrough import reopen, start, step
from wse.records import canonical, load

ORIGINAL = "28cbe837cd919d8a1d979b2d5dd827f8d1e46c11336a7269a49a6189814cddf7"


def run():
    p = load(Path(__file__).with_name("cell.json"))
    d = start(p)
    d = step(d,dict(type="challenge",author="Account partner",target="weekday/customer",kind="question",
                    text="Is the weekday schedule acceptable under the buyer qualification process?"))
    for i,state,action in [(2,"yes","reviewed"),(3,"withdrawn","retracted")]:
        p = deepcopy(d["versions"][-1]["proposal"])
        p["cutoff"] = f"2027-02-0{i}"
        p["records"].append(evidence(p,"weekday","customer",state,f"SIM/new-review-{i}"))
        d = step(d,dict(type="revise",proposal=p,reason=f"Account reviewer {action} synthetic written consent"))
        if i==2:
            d = step(d,dict(type="resolve",option="weekday",body="manager",state="conditional",
                            text="Provision weekday only under TWD 40m if testing reservation is retained.",
                            condition="Hold the backup cell through day 19",owner="Technician lead",due="2027-03-05"))
    return reopen(d,ORIGINAL)


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--save",type=Path)
    args = parser.parse_args()
    history = run()
    for v in history["versions"]:
        print(v["proposal"]["cutoff"],v["assessment"]["recommendation"]["alternativeId"],v["unchangedFindings"])
    if args.save:
        with args.save.open("xb") as f:
            f.write(canonical(history)+b"\n")
    print(history["head"])
