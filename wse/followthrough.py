"""Reproducible deliberation and after-action observations. No external action channel."""
from copy import deepcopy
from datetime import date

from .board import fields, text
from .board_history import _diff, _findings
from .commitment import assess, example, evidence
from .portfolio import day, require
from .records import canonical, digest, index_unique

EVENTS = {
    "create":"proposal", "revise":"proposal reason", "challenge":"target kind author text",
    "resolve":"option body state text condition owner due", "fulfill":"ref recorded",
    "observe":"ref recorded delivered spent",
}


def _event(doc, event):
    kind = event["type"]
    require(kind in EVENTS and (kind=="create")==bool(not doc["versions"]), "Start a history exactly once")
    fields(event, ["type",*EVENTS[kind].split()], kind)
    prior = doc["versions"][-1] if doc["versions"] else None
    decision = doc["decision"]
    if kind in ("create","revise"):
        p = event["proposal"]
        if prior:
            text(event["reason"])
            old = prior["proposal"]
            require(p["id"]==old["id"] and p["entity"]==old["entity"],"Start a new file for a different proposal or actor")
            earlier = old["records"]
            require(canonical(p["records"][:len(earlier)])==canonical(earlier), "Append to the prior ledger")
            require(p["cutoff"]>=doc["asOf"] and
                    all(r["recorded"]>=doc["asOf"] for r in p["records"][len(earlier):]),
                    "A revision cannot backdate new knowledge")
        require(all(r["recorded"]<=p["cutoff"] for r in p["records"]), "Keep future records outside this packet")
        a = assess(p,decision["state"] if decision else "none")
        require(a["executionAuthorized"] is False,"Execution unavailable")
        # Keep portable semantic receipts in the history. Host builds belong in run manifests.
        for key in ("binarySha256","evidenceBinarySha256"):
            a["execution"].pop(key)
        doc["asOf"] = p["cutoff"]
        v = dict(version=len(doc["versions"])+1,proposal=p,assessment=a,
                 reason=event.get("reason",""),**_diff(prior,p,a))
        doc["versions"].append(v)
        if decision:
            # Reconcile against the exact resolution, even after multiple revisions.
            original = doc["versions"][decision["version"]-1]
            changes = _diff(original,p,a)["changes"]
            doc["reopen"] = sorted({c["option"]+"/"+c["ruleId"] for c in changes
                                    if c["option"]==decision["option"]})
            doc["needsReview"] = True
        return

    p,a = prior["proposal"],prior["assessment"]
    stamp = dict(version=prior["version"],decisionId=a["decisionId"],asOf=doc["asOf"])
    if kind=="challenge":
        text(event["text"])
        text(event["author"])
        require(event["kind"] in ("fact","interpretation","preference","dissent","question"),"Unknown challenge")
        require(event["target"] in {"proposal"} | {"/".join(k) for k in _findings(a)},"Challenge a specific issue")
        doc["challenges"].append(dict(event,**stamp))
        if decision:
            doc["needsReview"] = True
        return
    if kind=="resolve":
        for k in ("text","owner","condition"):
            text(event[k])
        option,body = event["option"],event["body"]
        require(doc["asOf"]<=day(event["due"])<=p["date"],"Condition must be due by commitment")
        require(body==p["route"] and body!="unknown","The proposed body must match the reviewed version")
        require(event["state"]=="conditional","Record a conditional simulation only")
        findings = _findings(a)
        require((option,"governance") in findings and findings[option,"governance"]["evaluation"]=="satisfied",
                "Obtain a scoped route review before recording the exercise")
        row = index_unique(a["alternatives"],"plan")[option]
        require(row["status"]!="blocked-under-assessed-rules","Revise the blocked plan first")
        require(not decision or (decision["version"]<prior["version"] and decision["receipt"]),
                "Complete the prior follow-up and submit a new version before recording another choice")
        voted = assess(p,event["state"])
        require(voted["decisionId"]==a["decisionId"] and voted["executionAuthorized"] is False,
                "Decision does not match the simulated assessment")
        doc["decision"] = dict(event,**stamp,receipt=None,consideredHead=doc["head"],
                               permissionInput=voted["execution"]["evidenceInputSha256"],
                               openAtMeeting=[f["ruleId"] for f in row["findings"]
                                              if f["evaluation"] not in ("satisfied","not-applicable")])
        doc["resolutions"].append(doc["decision"])
        doc["reopen"] = []
        doc["needsReview"] = bool(doc["decision"]["openAtMeeting"])
        return

    require(decision is not None,"Record the simulated choice first")
    text(event["ref"])
    require(day(event["recorded"])>=doc["asOf"],"Cannot backdate the receipt")
    doc["asOf"] = event["recorded"]
    if kind=="fulfill":
        require(not decision["receipt"],"Condition already recorded")
        decision["receipt"] = dict(event,late=event["recorded"]>decision["due"])
        if decision["receipt"]["late"]:
            doc["needsReview"] = True
        return

    require(decision["receipt"] and not decision["receipt"]["late"] and not doc["needsReview"],
            "Reconsider changed or open terms before simulating delivery")
    selected = decision["option"]
    old = doc["versions"][decision["version"]-1]
    plan = index_unique(old["assessment"]["alternatives"],"plan")[selected]
    require(selected in old["assessment"]["recommendation"]["eligibleIds"],"Open prerequisites at the meeting")
    option = index_unique(old["proposal"]["options"],"plan")[selected]
    spent = event["spent"]
    require(type(spent) is int and 0<=spent<=10**15,"Expected whole TWD")
    require(decision["receipt"]["recorded"]<=p["date"]<=day(event["delivered"])<=doc["asOf"],
            "Check condition, start, delivery and observation dates")
    require(not doc["observations"],"First-lot closeout already recorded")
    def slip(target):
        return (date.fromisoformat(event["delivered"])-date.fromisoformat(target)).days
    observed = dict(event,version=decision["version"],option=selected,
                    aboveHigh=spent-option["high"],vsTarget=slip(plan["target"]),vsPlan=slip(plan["finish"]))
    doc["observations"].append(observed)
    if observed["vsPlan"]>0:
        doc["reopen"].append(selected+"/delivery")
    if observed["aboveHigh"]>0:
        doc["reopen"].append(selected+"/funding")
    doc["needsReview"] = bool(doc["reopen"])


def _apply(doc, event):
    require(len(doc["events"])<48, "This research packet supports up to 48 events")
    _event(doc,event)
    doc["events"].append(event)
    doc["head"] = digest(canonical([doc["head"],event,doc["versions"][-1]["assessment"]["decisionId"]]))


def _blank():
    return dict(model="followthrough/1",events=[],head=None,versions=[],challenges=[],decision=None,
                resolutions=[],observations=[],reopen=[],needsReview=False,executionAuthorized=False)


def start(p):
    doc = _blank()
    _apply(doc,dict(type="create",proposal=deepcopy(p)))
    return doc


def reopen(doc, expected_head=None):
    require(isinstance(doc,dict) and isinstance(doc.get("events"),list) and doc["events"],"Expected event history")
    replay = _blank()
    for event in doc["events"]:
        _apply(replay,deepcopy(event))
    require(canonical(replay)==canonical(doc),"History failed replay")
    require(expected_head is None or expected_head==replay["head"],"Head differs from the retained receipt")
    return replay


def step(doc,event):
    copy = reopen(doc)
    _apply(copy,deepcopy(event))
    return copy


def journey():
    """The last two snapshots are alternative continuations of the same meeting."""
    p = example()
    d = start(p)
    d = step(d,dict(type="challenge",target="relay/delivery",kind="dissent",author="Finance / 財務",
                    text="One day of slack cannot absorb a failed retest. Negotiate a later window before spending. / 緩衝僅一天，無法承受複測失敗。支出前應協商延後交貨。"))
    yield d
    p["cutoff"] = "2026-12-14"
    p["records"].append(evidence(p,"relay","customer","yes","SIM/Buyer/rider-12"))
    reviewed = step(d,dict(type="revise",proposal=p,reason="Buyer accepts the partner plan / 客戶接受協力方案"))
    yield reviewed
    meeting = step(reviewed,dict(type="resolve",option="relay",body="board",state="conditional",
                   text="Reserve the partner line up to TWD 710m subject to retest cover. / 有複測備援始得預留協力產線，上限新臺幣 7.1 億元。",
                   condition="Confirm a backup test slot / 確認備援測試時段",owner="Process lead / 製程主管",due="2027-01-10"))
    yield meeting
    p["cutoff"] = "2026-12-20"
    p["records"].append(evidence(p,"relay","environment.agency","withdrawn","SIM/Agency/withdraw-4"))
    yield step(meeting,dict(type="revise",proposal=p,reason="Agency support withdrawn / 環評主管機關核准佐證撤回"))
    follow = step(meeting,dict(type="fulfill",ref="SIM/test-slot/8",recorded="2027-01-06"))
    yield step(follow,dict(type="observe",ref="SIM/receiving+ledger/17",recorded="2027-02-20",
                           delivered="2027-02-08",spent=742000000))

