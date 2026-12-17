"""Intersection of selected conditions on one fictional, non-top-up GPU draw.

Keep the established eligibility experiment and its filing obligations intact.
A price test is not credit availability. Only report a specific smaller-amount
agreement against the exact proposal on which the reviewer supplied it.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
import hashlib
from pathlib import Path
import re

from . import draw, wire
from .wire import need, sha

VERSION = "borrowing-file/1"
PROFILE = "request-and-conditions/1"
FLOOR = 100_000_000
RULE = Path(__file__).resolve().parents[2]/"research/commerce/record/minimum.md"
QUESTIONS = {
    "headroom": ("Independent commitment limits", "另核適用的授信限制", "2.01–2.02"),
    "remaining": ("Entire remaining commitments", "全部剩餘承諾額", "2.03(b)"),
    "lesser": ("Specific smaller request agreed", "已同意本次較低金額", "2.03(b)"),
    "received": ("Signed request received", "收到已簽署的申請書", "2.03"),
}
POLICY = {
    "id":PROFILE,"type":"contract-and-internal-review","underlying":"DN-CW40","edition":"2026-03-30",
    "publicFrom":"2026-03-31","authority":draw.CONTRACT,
    "applies":"One noninitial, non-top-up USD borrowing, new GPU equipment only. No fees or other additions. "
              "Fictional New York bank calendar. Use of proceeds, prior funding and all other terms require review.",
    "reading":"Ordinary floor or entire smaller remainder. Narrower amount only on separately confirmed agreement. "
              "Also apply the independent headroom limit and insurance contradiction check.",
    "reserved":"No SOFR or initial funding exception, other extensions, waivers or late acceptance modeled. "
               "Recheck pending orders, allocations, lender commitments, operative document, amendments and conditions.",
    "owner":"Independent loan operations and credit counsel","review":"pending-independent-specialist",
}


def scope(d):
    return sha(dict(version=VERSION,amountMinor=d["amountMinor"],
                    clusters=sorted(d["clusters"],key=lambda c:c["id"]),
                    route=d["route"],title=d["title"],event=draw.DAY))


def _validate(file):
    wire.clean(file)
    wire.exact(file,("version","draw","statements"),"borrowing")
    need(file["version"]==VERSION,"unknown borrowing version")
    screen=draw.review(file["draw"])
    for row in wire.unique(file["statements"],"statement",40).values():
        wire.exact(row,("id","kind","value","known","access","binding"),"statement")
        k=row["kind"]
        need(type(k) is str and k in QUESTIONS,"unknown question")
        need(row["access"] in ("private","review"),"unknown access")
        need(type(row["binding"]) is str and re.fullmatch(r"[a-f0-9]{64}",row["binding"]),"invalid reference")
        need("2026-03-31"<=wire.day(row["known"])<="2026-12-31","statement date")
        v=row["value"]
        if k in ("headroom","remaining"):
            wire.integer(v,"commitment or headroom")
        elif k=="lesser":
            need(type(v) is bool,"agent agreement must be Boolean")
        else:
            need(type(v) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}",v),
                 "expected New York local minute")
            try:
                parsed=datetime.fromisoformat(v)
            except ValueError:
                raise ValueError("invalid local minute") from None
            need(parsed.isoformat(timespec="minutes")==v and "2026-03-31"<=v[:10]<=min(draw.DAY,row["known"]),
                 "invalid minute for this file")
    return screen


def _clock():
    """Only the six preceding open days stipulated in this exercise."""
    d=date.fromisoformat(draw.DAY)
    days=[]
    while len(days)<6:
        d-=timedelta(days=1)
        if d.weekday()<5:
            days.append(d.isoformat())
    return days,days[-1]+"T12:00"


def _one(which,screen,rows,binding):
    prior=screen[which]
    amount=screen["terms"]["amountMinor"]
    when=prior["knownBy"]
    checks={}
    blocked=["screen."+k for k in prior["blocking"]]
    unresolved=["screen."+k for k in prior["open"]]
    for k,(en,zh,clause) in QUESTIONS.items():
        active=[r for r in rows if r["kind"]==k and r["known"]<=when]
        valid=[r for r in active if r["binding"]==binding]
        values={r["value"] for r in valid}
        conflict=len(values)>1
        if conflict:
            blocked.append(k+".conflict")
        checks[k]=dict(id=k,en=en,zh=zh,clause=clause,records=[r["id"] for r in valid],
                       unchecked=[r["id"] for r in active if r["binding"]!=binding],
                       value=next(iter(values)) if len(values)==1 else None,
                       conflict=conflict)
    balance,headroom,agreed,received=(checks[k]["value"] for k in ("remaining","headroom","lesser","received"))
    floor=None if balance is None else min(balance,FLOOR)
    lesser_needed=floor is not None and amount<floor
    for k,c in checks.items():
        c["required"]=k!="lesser" or lesser_needed
        if c["required"] and not c["conflict"] and (c["value"] is None or c["unchecked"]):
            unresolved.append(k)
    if balance is not None and amount>balance:
        blocked.append("remaining.excess")
    if headroom is not None and amount>headroom:
        blocked.append("headroom.excess")
    if lesser_needed and agreed is False:
        blocked.append("minimum")
    days,limit=_clock()
    if received and received>limit:
        blocked.append("late-request")
    # Deemed satisfaction for this purpose cannot settle an inconsistent
    # insurance certification under an independent clause.
    objection=[row["id"] for row in screen["evidence"]
               if row["known"]<=when and row["happened"]<=draw.DAY
               and row["field"]=="coverage" and row["state"]=="no"]
    if objection:
        blocked.append("insurance-conflict")
    lower=upper=gap=extra=ordinary=confirmed=None
    if floor is not None and headroom is not None:
        lower=min(balance,headroom,prior["supportedMinor"])
        upper=min(balance,headroom,prior["possibleMinor"])
        ordinary=upper>=max(floor,1)
        confirmed=lower>=max(floor,1)
        gap=max(0,floor-lower)
        if 0<floor<=headroom:
            extra=max(0,(floor*10+8)//9-prior["confirmedPurchasesMinor"])
    decision="hold-proposal" if blocked else "seek-evidence" if unresolved else "human-review"
    need(prior["handoff"]!="hold-proposal" or decision=="hold-proposal","prior stop")
    need(prior["handoff"]=="human-review" or decision!="human-review","prior gap")
    return dict(handoff=decision,knownBy=when,priceHandoff=prior["handoff"],checks=checks,
                minimumMinor=floor, supportedUpperMinor=lower,possibleUpperMinor=upper,
                floorGapMinor=gap, addedBaseMinor=extra, ordinaryPossible=ordinary,
                ordinarySupported=confirmed,requestedMinor=amount,smallerRequestNeeded=lesser_needed if floor is not None else None,
                specificAgreement=agreed if lesser_needed else None,
                blocking=blocked,open=unresolved,coverageObjections=objection,
                precedingOpenDays=days,requestByNewYork=limit)


def review(file):
    screen=_validate(file)
    binding=scope(file["draw"])
    allowed=sorted((r for r in file["statements"] if r["access"]=="review" and r["known"]<=screen["asOf"]),
                   key=lambda r:r["id"])
    before=_one("original",screen,allowed,binding)
    after=_one("reconstructed",screen,allowed,binding)
    # A coverage objection can change the loan decision even when neither
    # the narrower price screen nor the four request checks change (M47).
    changed=[k for k in QUESTIONS if before["checks"][k]!=after["checks"][k]]
    changed.extend("screen."+k for k in screen["reconsidered"])
    for k in ("coverageObjections","minimumMinor","supportedUpperMinor","possibleUpperMinor",
              "floorGapMinor","addedBaseMinor","ordinaryPossible","ordinarySupported",
              "smallerRequestNeeded","priceHandoff","blocking","open","handoff"):
        if before[k]!=after[k]:
            changed.append(k)
    result=dict(version=PROFILE,policy=POLICY,asOf=screen["asOf"],currency="USD",
                original=before,reconstructed=after,screen=screen,statements=allowed,
                permissions=dict(draw.NO_RIGHT),disclosure=dict(default="withhold",audience="internal-review"),
                scopeSha256=binding,policySha256=hashlib.sha256(RULE.read_bytes()).hexdigest(),
                changed=changed, handoffChanged=before["handoff"]!=after["handoff"],
                changeProfile="request-changes/2", observationUnit="end-of-day",
                limits=dict(en="Only the arithmetic intersection is evaluated. Check actual authorization, consent, "
                               "availability and deadlines independently. A changed amount needs a new, timely request. Same-day evidence may postdate an actual wire.",
                            zh="僅試算指定條件的交集。另查實際權限、同意、可用額度與時限。變更金額須重新申請並符合期限。當日紀錄可能晚於匯款時間。"))
    return wire.clean(dict(result,digest=sha(result)))
