"""Serialize a finite set of pending *reviews*, entirely inside a private simulation.

The desk accepts synthetic export-batch packets and separate holder receipts.
One database represents one cutoff, one opening and one ordered desk. No
permission to transact, inventory reservation, release or external write.
The trusted custodian keeps the initial anchor and latest head separately.
"""
from __future__ import annotations

from contextlib import contextmanager
from hashlib import sha256
from hmac import compare_digest
import os
from pathlib import Path
import re
import sqlite3

from . import allocations, balance, engine, kernel, wire
from .wire import exact, need, sha

VERSION = "pending-desk/1"
TAG = 0x57534532
MAX = 24
EMPTY = {"units":0, "cents":0}
RIGHTS = dict(approve=False, authorize=False, execute=False, publish=False)
POLICY = dict(id=VERSION, kind="internal-research", authority="Synthetic holder and independent reviewer",
              edition="2026-12-15", scope="Single trusted local file and cutoff, one opening, no releases",
              exceptions="No substitutions or automatic priority. Rebuild afresh when evidence changes.",
              owner="Grant administrator", review="pending-independent-specialist",
              effect="Simulated pending arithmetic only. No external allocation or reservation.")
DDL = {
    "manifest": "CREATE TABLE manifest (token TEXT PRIMARY KEY NOT NULL, body BLOB NOT NULL) STRICT",
    "history": "CREATE TABLE history (seq INTEGER PRIMARY KEY, token TEXT UNIQUE NOT NULL, body BLOB NOT NULL) STRICT",
}
INDEX_KEYS = ("id","order","shipment","invoice")


def _eq(value, expected):
    return type(value) is str and bool(re.fullmatch("[0-9a-f]{64}",value)) and compare_digest(value,expected)


def _inputs(item):
    exact(item,("key","packet","receipt"),"desk submission")
    key=wire.token(item["key"],"submission")
    # Copy through the bounded decoder to prevent later edits inside a client.
    packet=wire.decode(wire.canonical(item["packet"]))
    receipt=wire.decode(wire.canonical(item["receipt"]))
    allocations._validate(packet,receipt)
    return dict(key=key,packet=packet,receipt=receipt)


def _opening(p):
    return sha({**{k:p[k] for k in ("version","line","holder","examiner","receipt")},
                "schedule":{k:v for k,v in p["schedule"].items() if k!="batch"}})


def _anchor(items):
    need(1<=len(items)<=MAX, "expected one to 24 applications")
    openings={_opening(row["packet"]) for row in items.values()}
    need(len(openings)==1, "different opening or holder")
    digests=[(key,sha(items[key])) for key in sorted(items)]
    home=Path(__file__).parent
    code={name:sha256((home/name).read_bytes()).hexdigest() for name in ("pending.py","allocations.py","balance.py")}
    return sha([POLICY,code,kernel.PIN,engine.source_manifest(),digests])


def _attach(path):
    path=Path(path)
    need(path.is_file() and not path.is_symlink(), "expected a private desk file")
    db=sqlite3.connect(path.resolve().as_uri()+"?mode=rw",uri=True,isolation_level=None,timeout=45)
    try:
        db.execute("PRAGMA trusted_schema = OFF")
        db.execute("PRAGMA synchronous = FULL")
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,wire.MAX_BYTES + 4096)
        return db
    except BaseException:
        db.close()
        raise


@contextmanager
def _session(path, writing):
    db=_attach(path)
    try:
        db.execute("BEGIN IMMEDIATE" if writing else "BEGIN")
        yield db
        db.execute("COMMIT")
    finally:
        # Closing before a successful commit rolls back the entire attempt.
        db.close()


def create(path, requests):
    """Custodian only. Exclusively create a private manifest. Return its digest."""
    need(type(requests) is list and 1<=len(requests)<=MAX,"expected one to 24 applications")
    items={i["key"]:i for i in map(_inputs,requests)}
    need(len(items)==len(requests),"duplicate application")
    anchor=_anchor(items)
    fd=os.open(path,os.O_CREAT | os.O_EXCL | os.O_WRONLY,0o600)
    os.close(fd)
    with _session(path,True) as db:
        db.execute("PRAGMA application_id = "+str(TAG))
        for text in DDL.values():
            db.execute(text)
        db.executemany("INSERT INTO manifest VALUES(?,?)",
                       ((key,wire.canonical(items[key])) for key in sorted(items)))
    return anchor


def _read(db,anchor):
    need(db.execute("PRAGMA application_id").fetchone()==(TAG,), "unknown desk")
    definitions=db.execute("SELECT name,sql FROM sqlite_schema WHERE sql IS NOT NULL LIMIT 3").fetchall()
    need(dict(definitions)==DDL, "altered desk schema")
    items={}
    for key, body in db.execute("SELECT token,body FROM manifest LIMIT ?",(MAX+1,)):
        # Input body can include two million bytes of packet plus a small header.
        need(type(key) is str and type(body) is bytes and len(body)<=wire.MAX_BYTES+1024, "invalid manifest")
        import json
        entry=json.loads(body.decode("utf-8"),object_pairs_hook=wire._object,
                         parse_float=wire._bad_number,parse_constant=wire._bad_number)
        item=_inputs(entry)
        need(body==wire.canonical(item) and key==item["key"] and key not in items,"manifest differs")
        items[key]=item
    need(_eq(anchor,_anchor(items)), "desk anchor mismatch")
    return items


def _order_keys(portfolio):
    for row in portfolio["packet"]["orders"]:
        yield row["proposal"],row["custody"]


def _collisions(previous,item):
    reasons=set()
    prior=[(p,c) for entry in previous for p,c in _order_keys(entry)]
    current=list(_order_keys(item))
    for p,c in current:
        for a,b in prior:
            reasons.update("duplicate."+k for k in INDEX_KEYS if p[k]==a[k])
            if (c and b and c["serialFirst"]<=b["serialLast"] and b["serialFirst"]<=c["serialLast"]):
                reasons.add("duplicate.serial")
        prior.append((p,c))
    return sorted(reasons)


def _step(item, head, before, prior, seq):
    report=allocations.review(item["packet"],item["receipt"])
    need(not any(report["permissions"].values()), "a batch cannot grant authority")
    calc=report["balance"]
    requested=calc["requested"]
    limits=[]
    blocked=list(report["blocking"])+_collisions(prior,item)
    missing=list(report["open"])
    for lim in calc["limits"]:
        available={k:lim[k]["before"]-before[k] for k in balance.COLUMNS}
        diff={k:available[k]-requested[k] for k in balance.COLUMNS}
        blocked.extend("joint."+lim["key"]+"."+k for k in balance.COLUMNS if diff[k]<0)
        limits.append(dict(key=lim["key"],available=available,ifIncluded=diff))
    outcome,rights=kernel.route([dict(state="block" if blocked else "open" if missing else "supported")],False)
    need(not any(rights.values()),"no operational authority")
    admit=outcome=="human-review"
    need(not admit or report["handoff"]=="human-review", "standalone condition bypass")
    debit=requested if admit else dict(EMPTY)
    after={k:before[k]+debit[k] for k in balance.COLUMNS}
    record=dict(version=VERSION,key=item["key"],sequence=seq,previous=head,policy=POLICY,
                handoff=outcome,individualHandoff=report["handoff"],requestDigest=sha(item),
                batchDigest=report["digest"],limits=limits,requested=requested,
                blocking=sorted(set(blocked)),open=sorted(set(missing)),debit=debit,
                pending=after,permissions=dict(RIGHTS),operationalReservation=False,
                admittedForReview=admit,disclosure=dict(default="withhold",audience="internal-review"))
    return wire.clean(dict(record,digest=sha(record)))


def _replay(db, anchor, expected):
    items=_read(db,anchor)
    head,amount=anchor,dict(EMPTY)
    history,admitted={},[]
    cursor=db.execute("SELECT seq,token,body FROM history ORDER BY seq LIMIT ?",(MAX+1,))
    for i,(seq,key,body) in enumerate(cursor,1):
        need(seq==i and key in items and key not in history,"broken sequence")
        step=_step(items[key],head,amount,admitted,i)
        need(body==wire.canonical(step),"changed decision or prior record")
        history[key]=step
        if step["admittedForReview"]:
            admitted.append(items[key])
        head,amount=step["digest"],step["pending"]
    if expected is not None:
        need(_eq(expected,head),"desk has changed or rolled back")
    return items,history,admitted,head,amount


def submit(path,anchor,item,*,expected_head=None):
    """Atomically append one simulated review, or return its unchanged first entry."""
    # Filter the submitted data before taking the writer lock. Re-verify the
    # custodian's copy and the decision chain while holding the lock.
    checked=_inputs(item)
    key=checked["key"]
    with _session(path,True) as db:
        items,history,admitted,head,amount=_replay(db,anchor,expected_head)
        need(key in items and wire.canonical(checked)==wire.canonical(items[key]),"unregistered request")
        if key in history:
            return history[key]
        step=_step(items[key],head,amount,admitted,len(history)+1)
        db.execute("INSERT INTO history VALUES(?,?,?)",(step["sequence"],key,wire.canonical(step)))
        return step


def audit(path,anchor,expected_head=None):
    """Recompute every decision. Supply an independently kept head to check freshness."""
    with _session(path,False) as db:
        _,history,_,head,amount=_replay(db,anchor,expected_head)
    return dict(version=VERSION,anchor=anchor,head=head,entries=list(history.values()),pending=amount,
                externallyCompared=expected_head is not None,permissions=dict(RIGHTS),
                operationalReservation=False)
