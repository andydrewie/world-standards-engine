"""Research-only custody of a minimal objection status across local retries.

Two independent transactional stores are simulated in one temporary folder.
This module never opens an order source, transmits data, decides authority, or
changes the frozen classifier. It receives authorized synthetic inputs only.
"""
from __future__ import annotations

from contextlib import closing, contextmanager
from dataclasses import dataclass
import secrets
import sqlite3

from . import continuation, objection, wire

LOCAL = "intake.sqlite"
WITNESS = "continuity.sqlite"


class Interrupted(Exception):
    """Deliberate fault between durable writes in the private experiment."""


def _save(db, value):
    written=db.execute("UPDATE state SET value=? WHERE slot=1",(wire.canonical(value),))
    wire.need(written.rowcount==1,"missing register slot")


@contextmanager
def _lock(path):
    """Only install can create a database. No implicit empty status on restore."""
    with closing(sqlite3.connect(path.resolve().as_uri()+"?mode=rw",uri=True,timeout=20)) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA synchronous=FULL")
        db.execute("BEGIN IMMEDIATE")
        try:
            row=db.execute("SELECT value FROM state WHERE slot=1").fetchone()
            wire.need(row is not None,"missing register")
            yield db,wire.decode(row[0])
            db.commit()
        except BaseException:
            db.rollback()
            raise


def _create(path,state):
    # A new, private simulation directory. Never adopt a preexisting file.
    with path.open("xb"):
        pass
    with closing(sqlite3.connect(path)) as db:
        db.execute("PRAGMA synchronous=FULL")
        db.execute("CREATE TABLE state(slot INTEGER PRIMARY KEY CHECK(slot=1),value BLOB NOT NULL)")
        db.execute("INSERT INTO state VALUES(1,?)",(wire.canonical(state),))
        db.commit()


@dataclass(frozen=True)
class Directory:
    """Independent registration assumptions. The two stores do not contain the order."""
    installation: str
    case: str
    order: str
    recorder: str
    reviewer: str
    owner: str

    def validate(self):
        objection._hex(self.installation,32,"installation")
        objection._hex(self.case,32,"case")
        for v in (self.order,self.recorder,self.reviewer,self.owner):
            wire.token(v,"directory")
        wire.need(len({self.recorder,self.reviewer,self.owner})==3,"distinct offices required")

    def empty(self):
        return dict(installation=self.installation,requests=[],journal=dict(case=self.case,events=[]))


@dataclass(frozen=True)
class Grant:
    """An externally authenticated decision is a premise, never a user preference."""
    book: Directory
    on: str
    through: str
    permit: bool

    def available(self,subject):
        self.book.validate()
        wire.day(self.on)
        wire.day(self.through)
        return (self.permit is True and subject["order"]==self.book.order
                and self.on==subject["asOf"] and max(self.on,subject["actionDate"])<=self.through)

    def anchor(self,journal):
        d=self.book
        return dict(version=objection.ANCHOR,case=d.case,order=d.order,on=self.on,through=self.through,
                    permit=self.permit,digest=wire.sha(journal),recorder=d.recorder,reviewer=d.reviewer,owner=d.owner)


@dataclass(frozen=True)
class Entry:
    """The intake desk must reuse a request alias on a retry. No report fingerprint."""
    request: str
    parent: int
    day: str
    actor: str
    act: str
    ticket: str
    target: int | None = None
    binding: str | None = None

    def record(self):
        objection._hex(self.request,32,"request")
        wire.integer(self.parent,"parent",0,objection.LIMIT-1)
        return dict(seq=self.parent+1,day=self.day,actor=self.actor,act=self.act,
                    ticket=self.ticket,target=self.target,binding=self.binding)


def install(folder,template):
    """Initialize once in an already private, empty test directory."""
    wire.need(not any(folder.iterdir()),"empty private folder required")
    objection._validate_anchor(template)
    book=Directory(secrets.token_hex(16),template["case"],template["order"],
                   template["recorder"],template["reviewer"],template["owner"])
    book.validate()
    state=book.empty()
    wire.need(template["permit"] and template["digest"]==wire.sha(state["journal"])
              and template["through"]>=template["on"],"authorized empty register required")
    _create(folder/LOCAL,state)
    _create(folder/WITNESS,dict(installation=book.installation,n=0,digest=wire.sha(state),pending=None))
    return book


def _consistent(grant,head,local,subject,allow_pending):
    d=grant.book
    wire.exact(head,("installation","n","digest","pending"),"witness")
    wire.exact(local,("installation","journal","requests"),"local state")
    wire.need(d.installation==head["installation"]==local["installation"],"foreign installation")
    pending=head["pending"]
    n=wire.integer(head["n"],"generation",0,objection.LIMIT)
    objection._hex(head["digest"],64,"current digest")
    if pending is not None:
        objection._hex(pending,64,"pending digest")
        wire.need(allow_pending,"unconfirmed generation")
    journal=local["journal"]
    objection._validate_journal(journal)
    wire.need(journal["case"]==d.case,"foreign case")
    ids=local["requests"]
    wire.need(type(ids) is list and len(ids)==len(journal["events"]),"misaligned records")
    for alias in ids:
        objection._hex(alias,32,"request alias")
    wire.need(len(ids)==len(set(ids)),"duplicated request")
    digest=wire.sha(local)
    wire.need((len(ids)==n and digest==head["digest"]) or
              (len(ids)==n+1 and digest==pending),"history does not match current witness")
    wire.need(objection._state(journal,grant.anchor(journal),subject)["state"] in ("outstanding","clear"),
              "unusable history")


def assess(folder,current,grant):
    """Answer as of one serialized read. The result cannot reserve a decision."""
    packet=dict(version=objection.FILE,current=current,journal=None)
    subject=continuation.review(current)["review"]
    if grant is not None and grant.available(subject):
        try:
            # The witness is always acquired first. No fallback to the local
            # copy on an unavailability, divergent root or unfinished update.
            with _lock(folder/WITNESS) as (_,head),_lock(folder/LOCAL) as (_,local):
                _consistent(grant,head,local,subject,False)
                packet["journal"]=local["journal"]
                return objection.review(packet,grant.anchor(local["journal"]))
        except (ValueError,OSError,sqlite3.Error):
            packet["journal"]=None
    return objection.review(packet,None)


def _propose(local,grant,subject,entry):
    """Pure transition. A replay may not reinterpret a prior request."""
    row=entry.record()
    ids=local["requests"]
    rows=local["journal"]["events"]
    if entry.request in ids:
        prior=rows[ids.index(entry.request)]
        wire.need(wire.canonical(row)==wire.canonical(prior),"request reused for a different act")
        return None
    wire.need(entry.parent==len(ids),"stale parent")
    wire.need(entry.day==grant.on,"fresh intake required")
    if entry.act=="object":
        wire.need(subject["handoff"]=="hold-proposal","no observed stop")
    if entry.act in ("resolve","accept"):
        wire.need(entry.binding==subject["reproducibility"]["binding"],"different terms")
    journal=dict(case=local["journal"]["case"],events=[*rows,row])
    objection._validate_journal(journal)
    wire.need(objection._state(journal,grant.anchor(journal),subject)["state"] in ("outstanding","clear"),
              "invalid act or issuer")
    return dict(installation=local["installation"],journal=journal,requests=ids+[entry.request])


def submit(folder,current,grant,entry,*,fault=None):
    """Synthetic three-commit experiment. The receipt is for the custodian only.

    Record intent at the witness, persist the new journal, then confirm the
    matching generation. A pending intent must finish with the same proposal.
    A worker can finish another worker's identical retry.
    """
    wire.need(fault in (None,"before","intent","local","reply"),"unknown fault")
    subject=continuation.review(current)["review"]
    wire.need(grant is not None and grant.available(subject),"no current grant")
    with _lock(folder/WITNESS) as (db,head),_lock(folder/LOCAL) as (_,local):
        _consistent(grant,head,local,subject,True)
        changed=_propose(local,grant,subject,entry)
        if changed is None:
            if head["pending"] is None:
                return "already-recorded"
            # Recovery after the second write. Only the final, exact retry
            # may confirm. An earlier ticket is not a recovery instruction.
            wire.need(entry.parent==head["n"] and head["pending"]==wire.sha(local),
                      "different intent outstanding")
            changed=local
        new=wire.sha(changed)
        wire.need(head["pending"] in (None,new),"different intent outstanding")
        if fault=="before":
            raise Interrupted("before intent")
        if head["pending"] is None:
            _save(db,dict(head,pending=new))
    if fault=="intent":
        raise Interrupted("after intent")

    with _lock(folder/WITNESS) as (db,head),_lock(folder/LOCAL) as (reg,local):
        _consistent(grant,head,local,subject,True)
        if head["pending"] is None:
            wire.need(_propose(local,grant,subject,entry) is None,"previous intent disappeared")
            return "already-recorded"
        wire.need(head["pending"]==new and head["n"]==entry.parent,"intent changed")
        if wire.sha(local)!=new:
            wire.need(wire.sha(local)==head["digest"],"parent lost")
            _save(reg,changed)
        # The nested register commits first. If either commit fails, the
        # already durable intent prevents reliance on an incomplete update.
        _save(db,dict(head,n=entry.parent+1,digest=new,pending=None))
        if fault=="local":
            # Commit only the local side, then abort the witness transaction.
            reg.commit()
            raise Interrupted("after local")
    if fault=="reply":
        raise Interrupted("after witness confirmation")
    return "recorded"
