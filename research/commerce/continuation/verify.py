"""Rebuild the locked Lean model, validate proofs, then challenge the adapter.

Run from the repository root. No credentials, downloads or actual workloads.
"""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT))
from wse.commerce import continuation, continuation_examples, service, wire  # noqa:E402

GOALS="occurrence confirms adverse residual decoupled between continuation incompatible".split()
REV="797c613eb9b6d4ec95db23e3e00af9ac6657f24b"
CODE={"y":"present","n":"absent","?":"unknown"}
FIELDS=["launchAccess","opening","launches","attachments","other","closing"]


def check(value,why):
    if not value:
        raise ValueError(why)


def build(area):
    freeze=(HERE/"frozen.sha256").read_bytes()
    check(sha256(freeze).hexdigest()==continuation.LOCK,"check the original trace freeze")
    hashes={row.split()[1]:row.split()[0] for row in freeze.decode().splitlines()}
    check(set(hashes)=={"PoolModel.lean","PoolTargets.lean"},"unexpected lock")
    for name in ("Model","Targets","Proofs","Audit","Runtime"):
        f=HERE/("Pool"+name+".lean")
        if f.name in hashes:
            check(sha256(f.read_bytes()).hexdigest()==hashes[f.name],str(f))
        shutil.copyfile(f,area/f.name)
    lean=Path(shutil.which("lean"))
    env={key:v for key,v in os.environ.items() if not key.startswith("LEAN_")}
    env.update(LEAN_PATH=str(area),TMPDIR=str(area))
    def call(*args,data=b"",rc=0):
        p=subprocess.run(args,cwd=area,env=env,capture_output=True,input=data,timeout=120)
        check(p.returncode==rc and (rc!=0 or not p.stderr),(args,p.stdout[:1000],p.stderr[:1000]))
        return p.stdout if rc==0 else p.stderr
    def compile_one(what,native=False):
        extra=("-c",what+".c") if native else ()
        check(not call(lean,"-o",what+".olean",*extra,what+".lean"),"unexpected compiler output "+what)
    check(REV in call(lean,"--version").decode(),"Lean version changed")
    compile_one("PoolModel",True)
    compile_one("PoolTargets")
    compile_one("PoolProofs")
    compile_one("PoolRuntime",True)
    proof=json.loads(call(lean,"--run","PoolAudit.lean"))
    check([t["name"] for t in proof["targets"]]==GOALS and
          all(set(t["axioms"])<={"propext"} for t in proof["targets"]),"proof mismatch")
    call(lean.with_name("leanc"),"-O1","-o","pool","PoolModel.c","PoolRuntime.c")
    inputs=sorted("".join(bits) for bits in product("yn?",repeat=6))
    bad=["","yynnn","yynnnyy","xnnnnn","Ynnnnn","ynnnn ","nnn1nn"]
    data=("\n".join(inputs+bad)+"\n").encode()
    a=call(lean,"--run","PoolRuntime.lean",data=data)
    b=call(area/"pool",data=data)
    rows=a.decode().splitlines()
    check(a==b and len(rows)==len(inputs)+len(bad) and rows[-len(bad):]==["invalid"]*len(bad),"runtime mismatch")
    # Recheck a deliberately valid theorem with the wrong type, in a temporary copy.
    source=area/"PoolProofs.lean"
    source.write_text(source.read_text().split("theorem incompatible :")[0]+
                      "theorem incompatible : True := True.intro\nend PoolProofs\n")
    compile_one("PoolProofs")
    refusal=call(lean,"--run","PoolAudit.lean",rc=2)
    check(b"wrong theorem type incompatible" in refusal,"substitution undetected")
    proof.update(substitution="rejected",invalidRuntime=len(bad),nativeMatchesInterpreter=len(inputs))
    return proof,dict(zip(inputs,rows))


def worlds():
    # Enumerate real state paths up to length 4. Three distinct admissions
    # plus clearing are enough to witness each attainable complete report.
    facts={}
    for n in range(5):
        for enabled,start in product((False,True),repeat=2):
            for seq in product("LAMCX",repeat=n):
                active=start
                ever=active
                for item in seq:
                    if item=="C":
                        active=False
                    elif item!="X":
                        active=True
                    ever=ever or active
                values=(enabled,start,"L" in seq,"A" in seq,"M" in seq,active)
                row="".join("y" if v else "n" for v in values)
                check(facts.get(row,ever)==ever,"ambiguous complete history")
                facts[row]=ever
    check(len(facts)==62,"wrong projection")
    return facts


def worksheet(key):
    if "y" in key[1:]:
        return "exception"
    if key[1:5].count("n")==4:
        return "confirmed"
    return "unknown"


def vectors(compiled):
    facts=worlds()
    result=Counter()
    answers=Counter()
    ablations=defaultdict(Counter)
    access_policy=Counter()
    for key,res in compiled.items():
        r={name:CODE[x] for name,x in zip(FIELDS,key,strict=True)}
        possibilities={serve for row,serve in facts.items() if
                       all(i=="?" or i==j for i,j in zip(key,row,strict=True))}
        ground={frozenset({True}):"exception",frozenset({False}):"confirmed",
                frozenset({False,True}):"unknown",frozenset():"conflict"}[frozenset(possibilities)]
        expected="exception" if ground=="conflict" else ground
        check(continuation.assess(r)==res==expected==worksheet(key),f"mismatch {key}")
        result[ground]+=1
        answers[expected]+=1
        for idx,name in enumerate(FIELDS):
            without=key[:idx]+"?"+key[idx+1:]
            new=compiled[without]
            if new!=expected:
                ablations[name][expected+"->"+new]+=1
        if key[0]=="n":
            access_policy[ground]+=1
    # The two weak heuristics act directly on complete observations. The
    # "technically permitted" subset excludes a new launch without access.
    subset={k:v for k,v in facts.items() if k[0]=="y" or k[2]=="n"}
    heuristics={}
    for name,test in {
        "launchPermissionRemoved":lambda k:k[0]=="n",
        "alsoNoNewLaunch":lambda k:k[0]=="n" and k[2]=="n",
        "noFreshLaunchAndQuietEndpoints":lambda k:k[1]==k[2]==k[5]=="n",
        "samePlusNoLaunchPermission":lambda k:k[0]==k[1]==k[2]==k[5]=="n",
        "allAdmissionsClosedAndQuietOpening":lambda k:k[1:5]=="nnnn",
    }.items():
        selected=[served for key,served in subset.items() if test(key)]
        heuristics[name]=dict(selected=len(selected),outside=sum(selected))
    return dict(complete=len(facts),reports=len(compiled),states=result,answers=answers,
                coverageContribution={k:ablations[k] for k in FIELDS},removalOnly=access_policy,
                completeWithNoUnpermittedNewLaunch=len(subset),heuristics=heuristics)


def privacy():
    # Authorized synthetic binary days only. Assess what a whole view,
    # rather than a single response, could distinguish.
    n=8
    full=[(0,8)]
    groups={"one":full,"repeatSame":full*8,"twoHalves":[(0,4),(4,8)],
            "rollingFour":[(i,i+4) for i in range(5)],"daily":[(i,i+1) for i in range(8)]}
    results={}
    for label,masks in groups.items():
        cells=defaultdict(list)
        for values in product((0,1),repeat=n):
            signature=tuple(any(values[l:r]) for l,r in masks)
            cells[signature].append(values)
        fixed=sum(len(histories)*sum(len(set(col))==1 for col in zip(*histories))
                  for histories in cells.values())
        results[label]=dict(distinctReplies=len(cells),identifiedHistories=sum(len(g)==1 for g in cells.values()),
                            determinedDayBits=fixed,overallBits=n*(2**n))
    check(results["one"]==results["repeatSame"],"repeating the same query should preserve this partition")
    return results


def workbench():
    rows={}
    for name in continuation_examples.CASES:
        packet=continuation_examples.example(name)
        response=continuation.review(packet)
        check(not any(response["permissions"].values()),"permission")
        # Independently create the smaller input from origin labels.
        r=packet["service"]
        prior=list(r["attestations"])
        for a in packet["observations"]:
            v={k:a[k] for k in ("id","binding","role","issuer","roots","from","through","known","expires","access")}
            query="".join({"present":"y","unknown":"?","absent":"n"}[a[k]] for k in FIELDS)
            prior.append({**v,"topic":"service","finding":worksheet(query)})
        collapsed=service.review({**r,"attestations":prior})
        check(response["review"]==collapsed,"projection mismatch")
        rows[name]=dict(handoff=response["handoff"],rights=collapsed["topics"]["rights"]["state"],
                        service=collapsed["topics"]["service"]["state"],sha256=response["digest"])
    return rows


def main():
    with TemporaryDirectory() as d:
        proof,compiled=build(Path(d))
    record=dict(lean=proof,comparison=vectors(compiled),disclosures=privacy(),workbench=workbench())
    text=json.dumps(record,ensure_ascii=False,indent=2,sort_keys=True)+"\n"
    if sys.argv[1:]==["--check"]:
        check(text==(HERE/"results.json").read_text(),"comparison changed")
    else:
        check(len(sys.argv)==1,"expected --check or no argument")
    print(text,end="")


if __name__=="__main__":
    main()
