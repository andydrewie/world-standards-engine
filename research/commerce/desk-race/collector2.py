"""Exercise the public pending API. All mutable data are disposable simulations."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from time import monotonic_ns
import json
import multiprocessing as mp
import os
import sqlite3
import tempfile
import traceback

from wse.commerce import pending
from stimuli import defects, listing, order, sheet, seal, stamp

# Freeze whole-response equality with a fingerprint. Save only the compact decision fields.
RECEIPT = ("key","sequence","handoff","individualHandoff","digest","debit","pending",
           "permissions","blocking","open")


def receipt(result):
    return {**{k:result.get(k) for k in RECEIPT}, "whole":stamp(result)}


def audited(path, anchor, expected_head=None):
    response = pending.audit(path,anchor,expected_head=expected_head)
    # Verification is a new action. Its yes/no marker should change.
    # Require both values, then compare everything else, including every receipt.
    if response.get("externallyCompared") is not (expected_head is not None):
        raise AssertionError("wrong comparison flag")
    if response.get("anchor") != anchor or response.get("operationalReservation") is not False:
        raise AssertionError("wrong opening or power")
    head = anchor
    for record in response["entries"]:
        if record.get("previous") != head or record.get("operationalReservation") is not False:
            raise AssertionError("chain or power")
        if record["digest"] != stamp({k:v for k,v in record.items() if k!="digest"}):
            raise AssertionError("receipt content")
        if record["admittedForReview"] is not (record["handoff"]=="human-review"):
            raise AssertionError("status mismatch")
        head = record["digest"]
    if response.get("head") != head or (expected_head is not None and head != expected_head):
        raise AssertionError("head mismatch")
    return {k:v for k,v in response.items() if k!="externallyCompared"}


def journal(result):
    return dict(head=result.get("head"), pending=result.get("pending"),
                permissions=result.get("permissions"),
                entries=[receipt(row) for row in result["entries"]], whole=stamp(result))


def brief_failure(exc):
    return dict(error=type(exc).__name__, refusal=isinstance(exc,(RuntimeError,ValueError)),
                message=str(exc)[:190])


def recorded(path, anchor, item, offset):
    start = monotonic_ns()
    try:
        result = pending.submit(path,anchor,deepcopy(item))
        end = monotonic_ns()
        row = receipt(result)
    except Exception as exc:
        end = monotonic_ns()
        row = brief_failure(exc)
    return dict(key=item["key"], start_ns=start-offset, end_ns=end-offset, result=row)


def worker(pipe, gate, path, anchor, item, offset, drop_reply):
    pipe.send(os.getpid())
    if not gate.wait(60):
        os._exit(88)
    if drop_reply == "uncommitted":
        pipe.send("enter")
    if drop_reply == "committed":
        try:
            pending.submit(path,anchor,deepcopy(item))
        except Exception:
            os._exit(87)
        os._exit(37)   # No receipt reaches the caller.
    pipe.send(recorded(path,anchor,item,offset))
    pipe.close()


def process_group(path, anchor, items, drop_reply=None):
    ctx = mp.get_context("fork")
    gate = ctx.Event()
    processes = []
    offset = monotonic_ns()
    try:
        for item in items:
            parent, child = ctx.Pipe(duplex=False)
            p = ctx.Process(target=worker,args=(child,gate,path,anchor,item,offset,drop_reply))
            p.start()
            child.close()
            processes.append((p,parent))
        pids = []
        for _, pipe in processes:
            if not pipe.poll(45):
                raise RuntimeError("process did not reach barrier")
            pids.append(pipe.recv())
        count = len(set(pids))
        if drop_reply == "uncommitted":
            # Open only after the fork. Children cannot inherit the blocking lock.
            conn = sqlite3.connect(path, timeout=2)
            try:
                conn.execute("BEGIN IMMEDIATE")
                gate.set()
                p, pipe = processes[0]
                if not pipe.poll(5) or pipe.recv() != "enter":
                    raise RuntimeError("writer did not enter")
                p.join(1.1)
                interrupted = p.is_alive()
                if interrupted:
                    p.terminate()
                    p.join(5)
            finally:
                conn.rollback()
                conn.close()
            return dict(interrupted=interrupted,exit=p.exitcode)
        gate_time = monotonic_ns()-offset
        gate.set()
        if drop_reply == "committed":
            p, _ = processes[0]
            p.join(90)
            return dict(exit=p.exitcode)
        calls = []
        for p, pipe in processes:
            if not pipe.poll(120):
                raise RuntimeError("worker did not answer")
            row = pipe.recv()
            p.join(10)
            row["exit"] = p.exitcode
            calls.append(row)
        return dict(processes=count, gate_ns=gate_time, calls=calls)
    finally:
        for p, pipe in processes:
            if p.is_alive():
                p.terminate()
                p.join(10)
            pipe.close()


def creation(path, items):
    return pending.create(path,deepcopy(items))


def run_one(path, file, log):
    items = {x["key"]:x for x in file["items"]}
    anchor = creation(path,file["items"])
    log.update(anchor=anchor,waves=[])
    for wave in file["plan"]:
        if len(wave) > 1:
            row = process_group(path,anchor,[items[k] for k in wave])
        else:
            row = dict(processes=1, gate_ns=0, calls=[recorded(path,anchor,items[wave[0]],monotonic_ns())])
        log["waves"].append(row)
    log["audit"] = journal(audited(path,anchor))
    verified = audited(path,anchor,expected_head=log["audit"]["head"])
    log["rechecked"] = stamp(verified)


def refusal(fn, *args, **kwargs):
    try:
        value = fn(*args, **kwargs)
        if isinstance(value,dict) and "entries" in value:
            value = journal(value)
        elif isinstance(value,dict):
            value = receipt(value)
        return {"unexpected":value}
    except Exception as exc:
        return brief_failure(exc)


def other(h):
    return ("a" if h[0] != "a" else "b") + h[1:]


def restore(from_, to):
    src, dest = sqlite3.connect(from_), sqlite3.connect(to)
    try:
        src.backup(dest)
    finally:
        dest.close()
        src.close()


def attack_copy(path, candidates):
    # SQLite pages are copied only inside a fresh temporary directory.
    image = path.read_bytes()
    for name,digest in candidates:
        pos = image.find(digest.encode())
        if pos >= 0:
            path.write_bytes(image[:pos]+other(digest).encode()+image[pos+len(digest):])
            with sqlite3.connect(path) as check:
                status = check.execute("PRAGMA integrity_check").fetchone()[0]
            check.close()
            return dict(changed=name, sqlite=status)
    return dict(changed=None)


def integrity(path,log):
    file = next(g for name,g in listing() if name == "sample-first")
    items = file["items"]
    stock, sample, series = items
    anchor = creation(path,items)
    log["anchor"] = anchor
    log["empty"] = journal(audited(path,anchor))
    log["interrupted"] = process_group(path,anchor,[sample],"uncommitted")
    log["recovered"] = journal(audited(path,anchor))
    log["lostReply"] = process_group(path,anchor,[sample],"committed")
    current = audited(path,anchor)
    log["once"] = journal(current)
    log["retried"] = receipt(pending.submit(path,anchor,deepcopy(sample)))
    log["afterRetry"] = journal(audited(path,anchor))

    changed = deepcopy(series["packet"])
    changed["schedule"]["batch"][0]["cents"] -= 1
    altered = deepcopy(sample["packet"])
    altered["schedule"]["batch"][0]["cents"] += 1
    attempts = {
        "new-key":(anchor,seal("extra",sheet(order("N",3)))),
        "substitute":(anchor,dict(series,key="stock")),
        "stale-seal":(anchor,dict(series,packet=changed)),
        "resealed":(anchor,seal(series["key"],changed)),
        "other-reference":(other(anchor),series),
        "mutated-retry":(anchor,seal(sample["key"],altered)),
    }
    log["refused"] = refuse = {}
    for k,(a,item) in attempts.items():
        refuse[k] = refusal(pending.submit,path,a,deepcopy(item))
    refuse["reinitialize"] = refusal(creation,path,[stock])
    refuse["other-audit"] = refusal(pending.audit,path,other(anchor))
    log["afterRefusal"] = journal(audited(path,anchor,expected_head=current["head"]))

    old, altered_copy = path.with_name("old.sqlite"), path.with_name("edited.sqlite")
    restore(path,old)
    log["second"] = receipt(pending.submit(path,anchor,deepcopy(series)))
    new = audited(path,anchor)
    log["two"] = journal(new)
    log["unpinned"] = journal(audited(old,anchor))
    refuse["old-head"] = refusal(pending.audit,old,anchor,expected_head=new["head"])
    restore(path,altered_copy)
    log["tamper"] = attack_copy(altered_copy,[("head",new["head"]),
                                  ("receipt",new["entries"][0]["digest"])])
    if log["tamper"]["changed"]:
        refuse["altered-audit"] = refusal(pending.audit,altered_copy,anchor)
        refuse["altered-submit"] = refusal(pending.submit,altered_copy,anchor,deepcopy(stock))
    log["intact"] = journal(audited(path,anchor,expected_head=new["head"]))


def collect(dest):
    for name,file in listing():
        log = {}
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            try:
                run_one(Path(tmp)/"pending.sqlite", file, log)
            except Exception as exc:
                log["failure"] = brief_failure(exc)
                log["stage"] = traceback.extract_tb(exc.__traceback__)[0].name
        yield ["groups",name,log]
    for name,items in defects():
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            log = refusal(creation,Path(tmp)/"bad.sqlite",items)
        yield ["invalid",name,log]
    log = {}
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        try:
            integrity(Path(tmp)/"integrity.sqlite",log)
        except Exception as exc:
            log["failure"] = brief_failure(exc)
            log["stage"] = traceback.extract_tb(exc.__traceback__)[1].lineno
    yield ["integrity","probes",log]
