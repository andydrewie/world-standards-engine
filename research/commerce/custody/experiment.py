"""Private two-office experiment. No source or transaction files accepted."""
from __future__ import annotations

from collections import Counter
from dataclasses import replace
import json
from multiprocessing import get_context
from pathlib import Path
from secrets import token_hex
from shutil import copyfile
import sqlite3
from tempfile import TemporaryDirectory
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
if __name__=="__main__":
    sys.path.insert(0,str(ROOT))

from wse.commerce import custody as c, objection as o, objection_examples as cases, wire

VISIBLE,EMPTY=cases.example("visible")[0]["current"],cases.example("empty")[0]["current"]
H,Q,R="hold-proposal","seek-evidence","human-review"


def check(condition,why):
    if not condition:
        raise ValueError(why)


def rejected(job,reason):
    try:
        job()
    except ValueError:
        return
    raise ValueError("must refuse "+reason)


def fresh(root,tag):
    p=root/tag
    p.mkdir(mode=0o700)
    a=cases.example("empty")[1]
    book=c.install(p,a)
    return p,c.Grant(book,a["on"],a["through"],True)


def stored(folder,which):
    with c._lock(folder/which) as (_,row):
        return row


def record(grant,act,n,*,ticket=None,scope=None,target=None,request=None):
    who=getattr(grant.book,o.ROLES[act])
    return c.Entry(request or token_hex(16),n,grant.on,who,act,ticket or token_hex(16),target,scope)


def confirm(folder,grant,handoff,state,*,current=EMPTY):
    r=c.assess(folder,current,grant)
    check((r["handoff"],r["history"]["state"])==(handoff,state),"unexpected combined result")
    check(not any(r["permissions"].values()),"operating authority")
    check(set(r["history"])=={"state","stop"} and not r["disclosure"]["onward"],"data leakage")
    return r


def baseline():
    order,a=cases.example("visible")
    one=o.open_ticket(order,a)
    order["journal"]["events"].append(one)
    a.update(digest=wire.sha(order["journal"]))
    two=o.open_ticket(order,a)
    check(one["ticket"]!=two["ticket"],"expected distinct proposals")
    order["journal"]["events"].append(two)
    scope=cases.example("resolved")[0]["journal"]["events"][-1]["binding"]
    for seq,act,who,target in [(3,"resolve","reviewer",None),(4,"accept","owner",3)]:
        order["journal"]["events"].append(dict(seq=seq,act=act,actor=a[who],day=a["on"],target=target,
                                                ticket=one["ticket"],binding=scope))
    a.update(digest=wire.sha(order["journal"]))
    order["current"]=EMPTY
    report=o.review(order,a)
    check(report["handoff"]==H,"earlier extra objection was silently released")
    return {"proposalCount":2,"afterFirstDisposition":report["handoff"]}


def control(root):
    p,g=fresh(root,"control")
    original=confirm(p,g,R,"clear")
    denied=confirm(p,None,Q,"unavailable")
    event=record(g,"object",0)
    rejected(lambda:c.submit(p,EMPTY,g,event),"opening absent objection")
    rejected(lambda:c.submit(p,VISIBLE,replace(g,permit=False),event),"unauthorized intake")
    check(c.submit(p,VISIBLE,g,event)=="recorded","issue")
    paused=confirm(p,g,H,"outstanding")
    check(original["reproducibility"]["currentReviewSha256"]==
          paused["reproducibility"]["currentReviewSha256"],"current order differed")
    rejected(lambda:c.submit(p,VISIBLE,g,replace(event,ticket=token_hex(16))),"changed alias")
    rejected(lambda:c.submit(p,VISIBLE,g,replace(event,actor=g.book.owner)),"different recorder")
    check(c.submit(p,VISIBLE,g,event)=="already-recorded","retry")
    check(c.submit(p,EMPTY,g,event)=="already-recorded","retry after lost inspection")
    scope=cases.example("resolved")[0]["journal"]["events"][-1]["binding"]
    opinion=record(g,"resolve",1,ticket=event.ticket,scope=scope)
    rejected(lambda:c.submit(p,EMPTY,g,replace(opinion,binding="a"*64)),"wrong scope")
    rejected(lambda:c.submit(p,EMPTY,g,replace(opinion,actor=g.book.owner)),"wrong signatory")
    check(c.submit(p,EMPTY,g,opinion)=="recorded","disposition")
    confirm(p,g,H,"outstanding")
    accept=record(g,"accept",2,ticket=event.ticket,scope=scope,target=2)
    rejected(lambda:c.submit(p,EMPTY,g,replace(accept,target=1)),"unrelated disposition")
    rejected(lambda:c.submit(p,EMPTY,g,replace(accept,actor=g.book.reviewer)),"self acceptance")
    check(c.submit(p,EMPTY,g,accept)=="recorded","acceptance")
    check(confirm(p,g,R,"clear")==original,"old outcome revealed to order desk")
    confirm(p,g,H,"clear",current=VISIBLE)
    check(c.submit(p,EMPTY,g,accept)=="already-recorded","duplicate acceptance")
    revoked=record(g,"challenge",3,ticket=event.ticket)
    c.submit(p,EMPTY,g,revoked)
    check(c.submit(p,EMPTY,g,accept)=="already-recorded","old receipt after new challenge")
    check(confirm(p,g,H,"outstanding")==paused,"late challenge ignored")
    for off in (replace(g,through=g.on),replace(g,permit=False),replace(g,on="2026-12-13"),
                replace(g,book=replace(g.book,order="unrelated-order"))):
        check(confirm(p,off,Q,"unavailable")==denied,"unavailable journal leaked a fact")
        confirm(p,off,H,"unavailable",current=VISIBLE)
    local,office=stored(p,c.LOCAL),stored(p,c.WITNESS)
    check(len(local["requests"])==office["n"]==4 and office["digest"]==wire.sha(local),"generation")
    check(set(office)=={"installation","n","digest","pending"},"witness fields")
    check(set(local)=={"installation","requests","journal"},"local fields")
    # Inspect necessary positive structure *and* selected negative markers.
    check(all(set(row)==set(o.HISTORY_FIELDS) for row in local["journal"]["events"]),"excess fields")
    check(all(token not in b"".join(path.read_bytes() for path in p.iterdir())
              for token in (b"PO-800",b"coverage-operator",b"assurance",b"operatorRoleDisputes",
                            b"allocation-reviewer",b"launchAccess",b"principal-file",b"service-file")),
          "order or source terms retained")
    return dict(generation=office["n"],sameIdResubmissions=4,
                localBytes=len(wire.canonical(local)),witnessBytes=len(wire.canonical(office)),
                opening=H,correction=H,accepted=R,freshObjectionAfterAcceptance=H,challenge=H,
                noGrantVariants=4)


def crash(root):
    answers=[]
    for cut,route,state in [("before",R,"clear"),("intent",Q,"unavailable"),
                            ("local",Q,"unavailable"),("reply",H,"outstanding")]:
        p,g=fresh(root,cut)
        event=record(g,"object",0)
        try:
            c.submit(p,VISIBLE,g,event,fault=cut)
        except c.Interrupted:
            pass
        else:
            raise ValueError("fault was missed")
        before=confirm(p,g,route,state)
        confirm(p,g,H,state,current=VISIBLE)
        if cut in ("intent","local"):
            rejected(lambda:c.submit(p,VISIBLE,g,replace(event,request=token_hex(16))),"other retry")
            check(before==c.assess(p,EMPTY,g),"rejected retry changed outcome")
        result=c.submit(p,VISIBLE,g,event)
        confirm(p,g,H,"outstanding")
        check(c.submit(p,VISIBLE,g,event)=="already-recorded","third submission")
        check(stored(p,c.WITNESS)["n"]==len(stored(p,c.LOCAL)["requests"])==1,"retry duplicated")
        answers.append(dict(fault=cut,freshOnly=route,visibleStillHeld=True,retry=result,
                            afterRetry=H,registered=1))
    return answers


def dispositions(root):
    """A lost response after a closure is as consequential as after opening."""
    results=[]
    for step,act in enumerate(("object","resolve","accept","challenge")):
        if step==0:
            continue  # Opening and resumption after the source disappears are tested in crash().
        for cut in ("before","intent","local","reply"):
            p,g=fresh(root,act+"-"+cut)
            key=token_hex(16)
            scope=cases.example("resolved")[0]["journal"]["events"][-1]["binding"]
            events=[record(g,"object",0,ticket=key),
                    record(g,"resolve",1,ticket=key,scope=scope),
                    record(g,"accept",2,ticket=key,scope=scope,target=2),
                    record(g,"challenge",3,ticket=key)]
            for i,message in enumerate(events[:step]):
                c.submit(p,VISIBLE if i==0 else EMPTY,g,message)
            msg=events[step]
            try:
                c.submit(p,EMPTY,g,msg,fault=cut)
            except c.Interrupted:
                pass
            else:
                raise ValueError("missing act interruption")
            expected_before=(R,"clear") if act=="challenge" else (H,"outstanding")
            expected_after=(R,"clear") if act=="accept" else (H,"outstanding")
            during={"before":expected_before,"reply":expected_after}.get(cut,(Q,"unavailable"))
            confirm(p,g,*during)
            confirm(p,g,H,during[1],current=VISIBLE)
            if cut in ("intent","local"):
                rejected(lambda:c.submit(p,EMPTY,g,events[0]),"earlier act cannot finish another intent")
                rejected(lambda:c.submit(p,EMPTY,g,replace(msg,request=token_hex(16))),"alternative intent")
                confirm(p,g,*during)
            retried=c.submit(p,EMPTY,g,msg)
            check(retried==("already-recorded" if cut=="reply" else "recorded"),"receipt differed")
            check(c.submit(p,EMPTY,g,msg)=="already-recorded","lost disposition")
            confirm(p,g,*expected_after)
            check(stored(p,c.WITNESS)["n"]==step+1,"duplicate after interruption")
            results.append(dict(fault=cut,act=act,during=during[0],after=expected_after[0]))
    return results


def damaged(root):
    """Absence, invalid data, and a corrupt store may not act as an empty docket."""
    outcomes=[]
    for which in (c.LOCAL,c.WITNESS):
        for defect in ("missing slot","broken representation","unreadable"):
            p,g=fresh(root,"damaged-"+str(len(outcomes)))
            c.submit(p,VISIBLE,g,record(g,"object",0))
            if defect=="unreadable":
                (p/which).write_bytes(b"invalid SQLite database")
            else:
                with sqlite3.connect(p/which) as db:
                    if defect=="missing slot":
                        db.execute("DELETE FROM state")
                    else:
                        db.execute("UPDATE state SET value=?",(b"invalid",))
                db.close()
            confirm(p,g,Q,"unavailable")
            confirm(p,g,H,"unavailable",current=VISIBLE)
            outcomes.append([which,defect,Q,H])
    return outcomes


def restores(root):
    event_count=Counter()
    for restore,route in (("journal",Q),("office",Q),("both",R)):
        p,g=fresh(root,"restore-"+restore)
        copyfile(p/c.LOCAL,root/"initial-local")
        copyfile(p/c.WITNESS,root/"initial-witness")
        c.submit(p,VISIBLE,g,record(g,"object",0))
        confirm(p,g,H,"outstanding")
        if restore in ("journal","both"):
            copyfile(root/"initial-local",p/c.LOCAL)
        if restore in ("office","both"):
            copyfile(root/"initial-witness",p/c.WITNESS)
        r=confirm(p,g,route,"unavailable" if route==Q else "clear")
        if route==Q:
            rejected(lambda:c.submit(p,VISIBLE,g,record(g,"object",0)),"unreconciled rollback")
        event_count[restore]=r["handoff"]
    for i,key in enumerate((c.LOCAL,c.WITNESS)):
        p,g=fresh(root,f"lost-{i}")
        _,other=fresh(root,f"other-{i}")
        c.submit(p,VISIBLE,g,record(g,"object",0))
        confirm(p,other,Q,"unavailable")
        (p/key).rename(root/f"offline-{i}")
        confirm(p,g,Q,"unavailable")
        check(not (p/key).exists(),"replacement register created silently")
    p,g=fresh(root,"tamper")
    c.submit(p,VISIBLE,g,record(g,"object",0))
    with c._lock(p/c.LOCAL) as (db,local):
        local["journal"]["events"][0]["ticket"]=token_hex(16)
        c._save(db,local)
    confirm(p,g,Q,"unavailable")
    rejected(lambda:c.submit(p,VISIBLE,g,record(g,"object",1)),"tampered store")
    return dict(restored=dict(event_count),missingFiles=2,foreignChecks=2,alteredTicket=Q)


def worker(folder,grant,event,barrier,replies):
    barrier.wait(timeout=60)
    try:
        result=c.submit(folder,VISIBLE,grant,event)
    except ValueError as ex:
        result=str(ex)
    replies.put((result,event.request))


def race(root,same):
    p,g=fresh(root,"same" if same else "different")
    first=record(g,"object",0)
    second=first if same else record(g,"object",0)
    env=get_context("spawn")
    start,replies=env.Barrier(2),env.Queue()
    children=[env.Process(target=worker,args=(p,g,e,start,replies)) for e in (first,second)]
    for child in children:
        child.start()
    for child in children:
        child.join(timeout=120)
        check(child.exitcode==0,"worker failed")
    results=[replies.get(timeout=10) for _ in children]
    replies.close()
    outcomes=sorted(k for k,_ in results)
    confirm(p,g,H,"outstanding")
    check(stored(p,c.WITNESS)["n"]==1,"concurrency lost a generation")
    check(len(stored(p,c.LOCAL)["requests"])==1,"concurrent insert count")
    if same:
        check(outcomes==["already-recorded","recorded"],outcomes)
    else:
        check(outcomes in (["different intent outstanding","recorded"],["recorded","stale parent"]),outcomes)
        retry=next(x for x in (first,second) if x.request==next(key for k,key in results if k!="recorded"))
        check(c.submit(p,VISIBLE,g,replace(retry,parent=1))=="recorded","reconcile second act")
        check(stored(p,c.WITNESS)["n"]==2,"split IDs example")
        confirm(p,g,H,"outstanding")
    return {"recorded":1,"retried":int(same),"competing":int(not same),
            "entriesAfterReconciliation":stored(p,c.WITNESS)["n"]}


def run():
    with TemporaryDirectory(prefix="synthetic-register-") as folder:
        p=Path(folder)
        return dict(previous=baseline(),control=control(p),interrupted=crash(p),recovery=restores(p),
                    sameKey=race(p,True),differentKeys=race(p,False),
                    laterInterruptions=dispositions(p),damaged=damaged(p))


if __name__=="__main__":
    observed=json.dumps(run(),sort_keys=True,indent=2)+"\n"
    if sys.argv[1:]==["--check"]:
        check(observed==(HERE/"results.json").read_text(),"measurements changed")
        print("Two-office control, deliberate interruptions, recovery failures and process races reproduced.")
    elif sys.argv[1:]:
        raise SystemExit("use experiment.py [--check]")
    else:
        print(observed,end="")
