"""Regrade the original 88 under the old key. Retain the extra hold."""
from argparse import ArgumentParser
from copy import deepcopy
from hashlib import sha256
import json
import lzma
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PANEL=HERE.parent/"rights-test"
FROZEN=HERE/"raw-fc8d7ce.xz"
sys.path.insert(0,str(ROOT))
from wse.commerce import service


def require(ok,why):
    if not ok:
        raise ValueError(why)


def grade(*args):
    return json.loads(subprocess.check_output(
        [sys.executable,"-B",PANEL/"score.py",*args],cwd=ROOT))


def measured():
    files=[json.loads(b) for b in lzma.open(PANEL/"cases.jsonl.xz")]
    evidence=json.loads(next(r["request"] for r in files if r["id"]=="E08"))
    tests={}
    def check(name,expected,drop=(),change=None):
        p=deepcopy(evidence)
        p["attestations"]=[r for r in p["attestations"] if r["id"] not in drop]
        if change:
            handle,fields=change
            next(r for r in p["attestations"] if r["id"]==handle).update(fields)
        r=service.review(p)
        require(r["handoff"]==expected and not any(r["permissions"].values()),name)
        tests[name]=dict(handoff=r["handoff"],disputed=r["operatorRoleDisputes"],
            rights=r["topics"]["rights"]["state"],service=r["topics"]["service"]["state"],
            adverse={v["id"]:v["admission"] for v in r["records"] if v["finding"]=="exception"})
    stop,refer="hold-proposal","human-review"
    check("as-filed",stop)
    check("known-operator-only",stop,("ev6",))
    check("unrecognized-operator-only",refer,("ev5",))
    check("neither",refer,("ev5","ev6"))
    check("known-role-corrected",stop,("ev6",),("ev5",dict(role="operator")))
    check("issuer-corrected",stop,("ev5",),("ev6",dict(issuer="operator")))
    check("private",refer,("ev6",),("ev5",dict(access="private")))
    check("other-obligation",refer,("ev6",),("ev5",dict(binding="e"*64)))
    check("adverse-on-closing-day",refer,("ev6",),("ev5",dict(known="2026-12-03")))
    require(tests["as-filed"]["disputed"]==["ev5"],"specific disputed issuer")
    return tests


def check(args):
    require(__debug__,"requires an unoptimized interpreter")
    require(sha256(FROZEN.read_bytes()).hexdigest()=="1d1a12ff0898b6800f40281dfc3deccb125c97f16a0e5421e60428de233b2eb8","response lock")
    original=grade("--archive",PANEL/"raw-first.jsonl.xz")
    require(original==json.loads((PANEL/"first.json").read_bytes()),"first panel changed")
    latest=grade("--archive",FROZEN)
    require(latest==json.loads((HERE/"current.json").read_bytes()),"new scores changed")
    require(original["worksheet"]==latest["worksheet"],"worksheet changed")
    require(not latest["candidate"]["protocolErrors"],"transport")
    expected=deepcopy(original["candidate"])
    result=expected["afterAdjudication"]
    require(result["correctRoutes"]==len(result["routes"])==88,"initial cases")
    mismatch=[["handoff","human-review","hold-proposal"],["rights","state","supported","conflict"]]
    expected["firstKeyDisagreements"]["E08"]=mismatch
    result["errors"]["E08"]=mismatch
    result.update(correctRoutes=87,excessHolds=1,deferredSupported=1)
    row=next(r for r in result["routes"] if r[0]=="E08")
    require(row[1:]==["human-review","human-review"],"first expectation")
    row[2]="hold-proposal"
    require(expected==latest["candidate"],"unexpected second disagreement")
    print("Original 88 of 88. Preserved replay 87 of 88. Extra hold E08.")
    require(measured()==json.loads((HERE/"isolations.json").read_bytes()),"isolations")
    if args.live:
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/"latest.xz"
            require(grade("--root",ROOT,"--save",out)==latest,"further score changes")
            require(lzma.decompress(out.read_bytes())==lzma.decompress(FROZEN.read_bytes()),
                    "current interface differs from preserved replay")
        print("Live replies matched the 107 retained responses.")
    print("E08 expected human-review observed hold-proposal")
    if args.require_pass:
        require(args.live,"strict comparison requires the current interface")
        return int(bool(result["errors"]))
    return 0


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--live",action="store_true")
    parser.add_argument("--require-pass",action="store_true")
    raise SystemExit(check(parser.parse_args()))
