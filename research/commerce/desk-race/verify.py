"""Re-score the unmodified captures, preserving expected assessor errors. No live submissions."""
import json
from hashlib import sha256
from pathlib import Path
import sys

from pinned import HOME
from run import LOCK
from statistics_check import detail, require
from challenge import check

REVISION = "f77cc853ef74195d57ad7c6ae4ecc891541816f1"


def compare():
    for row in (HOME/"sha256.txt").read_text().splitlines():
        digest,name = row.split(maxsplit=1)
        require(sha256((HOME/name).read_bytes()).hexdigest()==digest, "modified artifact "+name)
    key = (HOME/"lock.json").read_bytes()
    require(sha256(key).hexdigest()==LOCK,"bad key")
    check(key)
    from stimuli import listing
    frozen = json.loads(key)
    files = dict(listing())
    require(len(files)==32 and sum(len(g["decisions"]) for g in frozen["groups"].values())==43,
            "wrong denominator")
    journal = []
    for stem,expected,loss,adapter in [
            ("first",(52,34,7),25,"collector.py"),("replay",(51,35,7),26,"collector2.py")]:
        capture=(HOME/(stem+".jsonl")).read_bytes()
        rows=[json.loads(line) for line in capture.splitlines()]
        header=rows[0][-1]
        require(header["lock"]==LOCK and header["revision"]==REVISION,"changed experiment")
        require(header["collector"]==sha256((HOME/adapter).read_bytes()).hexdigest(),"wrong adapter")
        result=detail(rows,frozen,files)
        journal.append({name:record["audit"]["entries"] for sec,name,record in rows if sec=="groups"})
        outcomes=tuple(result["ordered"][k] for k in ("human-review","hold-proposal","seek-evidence"))
        require(result["candidate"]==result["ordered"] and outcomes==expected,"order or decisions")
        metrics=result["metrics"]
        criteria={"calls":113,"repeats":20,"unique":93,"complete order":32,"waves":9,"overlap":9,
                  "stale changes":loss, "human-review -> hold-proposal":loss-1,
                  "seek-evidence -> hold-proposal":1}
        for col in ("key","sequence","handoff","individualHandoff","pending","debit"):
            criteria[col]=93
        for name,value in criteria.items():
            require(metrics[name]==value,name)
        require(result["invalidRefusals"]==15 and
                result["staleDockets"]==dict(over=11,neither=11,identity=9,both=1),"stale comparison")
        require(result["contestStale"]["over"]=={"units":800,"cents":400_000_000},"stale totals")
        payoff=result["conditionalUSD"]
        require(payoff["large-first"][1:]==[600,750] and payoff["sample-first"][1:]==[1350,0],
                "payoff comparison")
        ops=rows[-1][-1]
        require(ops["interrupted"]["interrupted"] and ops["lostReply"]["exit"]==37,"worker test")
        require(ops["refused"]["reinitialize"]["error"]=="FileExistsError","exception class")
        if stem=="first":
            errors=result["errors"]
            require(errors[:-1]==[[k,"audit replay"] for k in journal[0]] and
                    errors[-1][0]=="integrity" and errors[-1][1]["error"]=="TypeError","first scorer errors lost")
            require(len(ops["refused"])==8 and result["integrityRefusals"]==7,"first probe count")
        else:
            require(result["errors"]==[["integrity","reinitialize",ops["refused"]["reinitialize"]]]
                    and result["integrityRefusals"]==10 and result["fingerprint"]["sqlite"]=="ok",
                    "recheck errors changed")
        print(stem, outcomes, metrics["handoff"],"matched, stale changes",loss,
              "contested",payoff["contested"],"strict exceptions",
              result["integrityRefusals"],"/",len(ops["refused"]))
    different = sorted(k for k in journal[0] if journal[0][k]!=journal[1][k])
    require(different==["contested","endpoint"],"unexpected differences between captures")
    probe=json.loads((HOME/"diagnosis.json").read_bytes())
    require(set(probe)==set(files) and all(x=={"exactReplay":True,"flags":[False,True],
                "changes":["externallyCompared"]} for x in probe.values()),"first audit diagnosis")
    print("First assessor errors retained. Reopening an existing path is safely refused but fails the strict error-class test.")
    print("Verified stored evidence only. No transaction authority, predicted benefit or speed advantage.")


if __name__=="__main__":
    sys.path.insert(0,str(Path.cwd()))
    compare()
