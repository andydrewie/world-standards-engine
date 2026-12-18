"""What can an order desk infer from the minimum receipt?

The complete grammar and the signature of every comparison live here. No
respondent, actual dispute or actual order. Do not assign probabilities.
"""
from __future__ import annotations

from collections import defaultdict, Counter
from copy import deepcopy
import json
import lzma
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if __name__=="__main__":
    sys.path.insert(0,str(ROOT))
from wse.commerce import continuation, objection, objection_examples, wire

HOLD = "hold-proposal"
ASK = "seek-evidence"
REFER = "human-review"
LABELS = ("a"*32,"b"*32)


def check(condition,why):
    if not condition:
        raise ValueError(why)


def first_journal(current):
    pkt,head = objection_examples.example("empty")
    pkt["current"]=current
    return pkt,head


def replay():
    """Exercise the actual prior comparison and keep no withdrawn copy."""
    archive=HERE.parent/"continuation-test"/"blind.jsonl.xz"
    names=("formerly-visible","private-alarm","ordinary")
    with lzma.open(archive,"rt") as f:
        rows={p["name"]:wire.decode(p["wire"]) for p in map(json.loads,f) if p["name"] in names}
    shown,missing,clean=(rows[key] for key in names)
    now=continuation.review(missing)
    check(continuation.review(clean)==now,"withheld record changed permitted view")
    # The custodian has a separate grant for the status. On withdrawal, omit
    # the raw statement altogether. Keep only the synthetic permitted status.
    p,head=first_journal(shown)
    before=objection.review(p,head)
    check(before["handoff"]==HOLD,"expected visible hold")
    for off in (None,dict(head,permit=False),dict(head,through="2026-12-13")):
        try:
            objection.open_ticket(p,off)
        except ValueError:
            continue
        raise ValueError("retained without separate authority")
    event=objection.open_ticket(p,head)
    check(set(event)==set(objection.HISTORY_FIELDS) and event["binding"] is None and event["target"] is None,
          "unnecessary content")
    wrapped,anchor=first_journal(clean)
    stale=deepcopy(wrapped)
    earlier=anchor.copy()
    wrapped["journal"]["events"].append(event)
    anchor["digest"]=wire.sha(wrapped["journal"])
    with_record=objection.review(wrapped,anchor)
    check(with_record==objection.review(dict(wrapped,current=missing),anchor),"withheld content leak")
    unknown=objection.review(dict(wrapped,journal=None),None)
    before_object=objection.review(stale,anchor)
    after_object=objection.review(wrapped,earlier)
    absent=objection.review(wrapped,dict(anchor,permit=False))
    check(before_object==after_object==absent==unknown,"denied bytes")
    check(unknown["handoff"]==ASK and with_record["handoff"]==HOLD,"handoff after withdrawal")
    # Both files were restored. An omission approved by the custodian is
    # equally undetectable. These are adverse counterexamples.
    rollback=objection.review(stale,earlier)
    check(rollback["handoff"]==now["handoff"]==REFER,"expected rollback weakness")
    check(all(atom not in wire.canonical(with_record) for atom in
              (event["ticket"].encode(),anchor["digest"].encode(),b"canary",head["case"].encode())),
          "source or journal information exposed")
    return dict(original=before["handoff"],current=now["handoff"],history=with_record["handoff"],
                unavailable=unknown["handoff"],recordRestoredAlone=before_object["handoff"],
                checkpointRestoredAlone=after_object["handoff"],restoredTogether=rollback["handoff"],
                unauthorizedRetentionRefused=3,rawRecordNeededAfterWithdrawal=False,
                withdrawnSourceIncludedInReply=False,normalizedSubsetSha256=wire.sha(
                    {key:wire.sha(rows[key]) for key in names}))


# At most one new record per observation. An observation may also have no
# new event. Each of at most two tickets has a single claimant. No alias reuse.
MOVES = {
    "none": (("object","open"),),
    "open": (("resolve","sent"),),
    "sent": (("accept","closed"),("challenge","open")),
    "closed": (("challenge","open"),),
}


def histories(n):
    """Describe possible real changes independently of recorded wording."""
    def generate(answers,trace,states):
        if len(trace)==n:
            yield trace,answers,states
            return
        nexts=[(None,states)]
        for i,mode in enumerate(states):
            for word,next_mode in MOVES[mode]:
                nexts.append(((i,word),states[:i]+(next_mode,)+states[i+1:]))
        for event,after in nexts:
            need_pause=any(x in ("open","sent") for x in after)
            yield from generate(answers+(need_pause,),trace+(event,),after)
    yield from generate((),(),("none","none"))


def make(trace,scope,checkpoint):
    rows=[]
    targets={}
    for event in trace:
        if event is None:
            continue
        i,word=event
        key=LABELS[i]
        seq=len(rows)+1
        if word=="resolve":
            targets[i]=seq
        who={"object":"recorder","challenge":"recorder","resolve":"reviewer","accept":"owner"}[word]
        rows.append(dict(actor=checkpoint[who],seq=seq,day=checkpoint["on"],ticket=key,act=word,
                         target=targets[i] if word=="accept" else None,
                         binding=scope if word in ("resolve","accept") else None))
    log={"case":checkpoint["case"],"events":rows}
    return log,dict(checkpoint,digest=wire.sha(log))


def infer(rows,schedule):
    groups=defaultdict(list)
    for profile in rows:
        signature=tuple(profile["answers"][t] for t in schedule)
        groups[signature].append(profile)
    result=Counter(dict(everObjectKnown=0,everObjectKnownTrue=0,
                        everAcceptedKnown=0,everAcceptedKnownTrue=0,
                        everChallengedKnown=0,everChallengedKnownTrue=0,
                        twoTicketsKnown=0,twoTicketsKnownTrue=0,outstandingCountKnown=0))
    for same in groups.values():
        size=len(same)
        result["historiesUnique"]+=int(size==1)
        for key in ("everObject","everAccepted","everChallenged","twoTickets","outstandingCount"):
            vals={p[key] for p in same}
            if len(vals)==1:
                result[key+"Known"]+=size
                if key!="outstandingCount":
                    result[key+"KnownTrue"]+=size*int(vals.pop())
        for col in zip(*(p["answers"] for p in same)):
            result["pauseSlotsKnown"]+=size*int(len(set(col))==1)
    return dict(groups=len(groups),**{k:result[k] for k in sorted(result)})


def census(n=6):
    p,anchor=objection_examples.example("empty")
    current=continuation.review(p["current"])["review"]
    scope=current["reproducibility"]["binding"]
    profiles=[]
    seen=set()
    live={}
    index=Counter()
    for trace,answers,states in histories(n):
        check(trace not in seen,"duplicate trace")
        seen.add(trace)
        events=[x[1] for x in trace if x]
        known="object" in events
        record=dict(answers=answers,everObject=known,everAccepted="accept" in events,
                    everChallenged="challenge" in events,twoTickets=events.count("object")==2,
                    outstandingCount=sum(state in ("open","sent") for state in states))
        profiles.append(record)
        for t,expected in enumerate(answers):
            seq=trace[:t+1]
            if seq in live:
                check(live[seq]==expected,"history depends on later acts")
                continue
            journal,a=make(seq,scope,anchor)
            objection._validate_journal(journal)
            obstruction=objection._state(journal,a,current)
            check(obstruction==dict(state="outstanding" if expected else "clear",stop=expected),
                  "register does not match the two-ticket trace")
            withheld=objection._state(journal,dict(a,permit=False),current)
            check(withheld==dict(state="unavailable",stop=False),"unauthorized status")
            live[seq]=obstruction["stop"]
        index["mustHold"]+=int(answers[-1])
        index["mustRefer"]+=int(not answers[-1])
        index["neverCloseFalseHold"]+=int(known and not answers[-1])
        index["noRegisterWrongReferral"]+=int(answers[-1])
        index["alreadyClosedBeforeFinalOpen"]+=int(record["everAccepted"] and answers[-1])
    return dict(histories=len(profiles),prefixes=len(live),deniedPrefixes=len(live),
                steps=n,historySlots=n*len(profiles),decisions=dict(index),
                views={label:infer(profiles,schedule) for label,schedule in (
                    ("noReceipt",()),("lastOnly",(n-1,)),("lastRepeated", (n-1,)*n),
                    ("middleAndLast",(n//2-1,n-1)),("everyStep",tuple(range(n))))})


def measure():
    return dict(withdrawal=replay(),singleOrder=census())


if __name__=="__main__":
    output=json.dumps(measure(),indent=2,sort_keys=True)+"\n"
    if sys.argv[1:]==["--check"]:
        check(output==(HERE/"results.json").read_text(encoding="utf-8"),"result changed")
        print("Earlier comparison, independent trace grammar, disclosure and rollback results reproduced.")
    elif not sys.argv[1:]:
        print(output,end="")
    else:
        raise SystemExit("Usage: study.py [--check]")
