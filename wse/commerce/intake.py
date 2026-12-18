"""Local proposal editor. The reviewer proposes terms. No terms become evidence.

This experiment handles changes to a USD supplier advance in a structured dossier.
Media adaptation happens only in capture.read_bytes for trusted local samples.
"""
from __future__ import annotations

import re
from copy import deepcopy
from hashlib import sha256

from . import schema
from .wire import canonical, clean, exact, integer, need, sha, token

VERSION = "review-draft/1"
CONFIRM = "I checked the originals and confirm only the proposed terms."
UNAVAILABLE = {"approve":False,"authorize":False,"execute":False,"publish":False}
FIELDS = ("amountMinor","beneficiary","account")
NUM = r"(?:[0-9]{1,3}(?:,[0-9]{3})+|[0-9]{1,11})(?:\.[0-9]{1,2})?"
# Require the currency or the English word dollars. Avoid a narrow match
# inside a malformed amount. Amounts in other currencies must stay manual.
AMOUNT = re.compile(r"(?<![a-z0-9$.,+\-])(?:USD\s*|US\$\s*|美金\s*|美元\s*)("+NUM+
                    r")(?![a-z0-9]|[.,][0-9])|(?<![0-9.,+\-])("+NUM+r")\s*美元",re.I)
WORDS = {"fourteen":14,"forty":40,"thirty five":35,"twenty":20,"fifty":50,"sixty":60}
SPOKEN = re.compile(r"\b(fourteen|forty|thirty[ -]five|twenty|fifty|sixty) thousand (?:us )?dollars\b",re.I)
QUALIFIER = re.compile(r"\b(?:not|don['’]t|cannot|stop|never|ignore|cancel(?:led)?|instead of|withdraw|unless|refund|reverse|no|"
                       r"minus|EUR|TWD|NT|SGD|GBP|HKD|AUD|CAD|approx(?:imately)?|hundred|million|billion|"
                       r"between|from|except)\b|[-−]\s*(?:US|美|\$)|[<>]|[勿未否禁]|不[要能得可付]|取消|退回|作廢|台幣|臺幣|歐元|日圓",re.I)
PAYEE = re.compile(r"\b(?:payee|to|pay)\s*[:=]?\s*(?:the\s+)?(?:supplier['’]s\s+)?(affiliate|supplier|seller)\b|"
                   r"(?:改付|收款人|付給|支付給)\s*[:：]?\s*(關係企業|供應商)",re.I)
ACCOUNT = re.compile(r"(?<![a-z0-9_-])ACCOUNT-[0-9]{1,16}(?![a-z0-9_-])",re.I)
TAG = re.compile(r"(?:USD|US\$|美元|美金|dollars?|\$|英鎊|歐元|人民幣|日元)",re.I)
NUMBER = re.compile(r"\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|"
                    r"fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|"
                    r"seventy|eighty|ninety|thousand|cents?)\b|[0-9]",re.I)


def source(raw, kind):
    """Trusted local bytes only. Caller must hold permission to inspect them."""
    from . import capture
    return dict(kind=kind,sha256=sha256(raw).hexdigest(),passages=capture.read_bytes(raw,kind))


def text_sources(texts):
    need(type(texts) is list and 0<len(texts)<=8,"one to eight passages required")
    result=[]
    for t in texts:
        need(type(t) is str and 0<len(t)<=8192,"bounded transcript required")
        result.append(source(t.encode("utf-8"),"text"))
    return result


def _cents(s):
    whole,_,cents=s.replace(",","").partition(".")
    return 100*int(whole)+int(cents.ljust(2,"0"))


def _extract(text,entities,old):
    for m in AMOUNT.finditer(text):
        yield "amountMinor",_cents(m[1] or m[2]),m
    for m in SPOKEN.finditer(text):
        yield "amountMinor",WORDS[m[1].lower().replace("-"," ")]*100000,m
    for m in PAYEE.finditer(text):
        ref=(m[1] or m[2]).casefold()
        # 'affiliate' denotes one deliberately named role in the example file
        # and remains a candidate even when its registry record is present.
        target="affiliate" if ref in ("affiliate","關係企業") else old["roles"]["seller"]
        yield "beneficiary",target if target in entities else None,m
    for m in ACCOUNT.finditer(text):
        yield "account",m[0].upper(),m


def originals(request):
    q=request["proposal"]
    return dict(amountMinor=q["amountMinor"],beneficiary=q["roles"]["beneficiary"],account=q["account"])


def draft(request, records):
    """Normalize observations, preserve competing hypotheses and return no decision."""
    schema.validate(request)
    need(request["action"]=="advance","intake currently handles supplier advances only")
    clean(records)
    need(type(records) is list and 0<len(records)<=8,"one to eight source captures required")
    need(len(canonical(records))<=512000,"capture exceeds the intake limit")
    old=request["proposal"]
    entities={e["id"] for e in request["entities"]}
    candidates=[]
    concerns=[]
    values={k:[] for k in FIELDS}
    for i,r in enumerate(records):
        exact(r,("kind","sha256","passages"),"source")
        need(type(r["sha256"]) is str and re.fullmatch("[0-9a-f]{64}",r["sha256"]),"invalid receipt")
        need(r["kind"] in ("pdf","image","audio","video","text") and type(r["passages"]) is list
             and 0<len(r["passages"])<=8,"invalid capture")
        for j,s in enumerate(r["passages"]):
            exact(s,("text","method","machine","locator"),"passage")
            token(s["method"],"capture method")
            need(type(s["machine"]) is bool and type(s["locator"]) is str and
                 0<len(s["locator"])<=120 and type(s["text"]) is str and s["text"].strip(),"empty excerpt")
            t=s["text"]
            where=dict(source=i,passage=j)
            if QUALIFIER.search(t):
                concerns.append(dict(**where,reason="negation-qualification-or-unhandled-currency"))
            observations=list(_extract(t,entities,old))
            need(len(observations)<=96,"split the source before review")
            if not observations:
                concerns.append(dict(**where,reason="no-supported-terms"))
            money=[m for field,v,m in observations if field=="amountMinor"]
            if any(not any(m.start()<=hit.start()<m.end() for m in money) for hit in TAG.finditer(t)):
                concerns.append(dict(**where,reason="unknown-monetary-expression"))
            # A clipped/extra number could be an alternate amount, cents or
            # an instruction to use a different account. Never guess the scope.
            spans=[m for field,v,m in observations]
            if any(not any(m.start()<=hit.start()<m.end() for m in spans) for hit in NUMBER.finditer(t)):
                concerns.append(dict(**where,reason="unassigned-number"))
            for key,value,hit in observations:
                if value is None or (key=="amountMinor" and not 0<value<=10**12):
                    concerns.append(dict(**where,reason="unknown-entity-or-amount"))
                    continue
                if value not in values[key]:
                    values[key].append(value)
                candidates.append(dict(**where,field=key,value=value,start=hit.start(),end=hit.end(),
                                       excerpt=hit[0],kind="interpretation",verified=False))
                need(len(candidates)<=96,"too many interpretations, split the source")
    now=originals(request)
    out=dict(version=VERSION,requestSha256=sha(request),sources=deepcopy(records),observed=candidates,
             options=values,current=now,disagreements=[k for k in FIELDS if len(values[k])>1],
             concerns=concerns,requiresOriginalReview=True,confirmed=False,
             decision=None,permissions=dict(UNAVAILABLE),evidenceAdded=0,
             state="manual-restatement" if concerns else "awaiting-confirmation",
             offsetBasis="Unicode code points in the normalized passage. End exclusive.")
    clean(out)
    out["digest"]=sha(out)
    return out


def confirm(request, proposed, resolution):
    """Accept an explicit statement about proposed terms, never a checkbox default."""
    clean(proposed)
    clean(resolution)
    need(type(proposed) is dict and "sources" in proposed and
         canonical(proposed)==canonical(draft(request,proposed["sources"])),"draft changed since inspection")
    need(not proposed["concerns"],"restatement required. Keep the original for qualified review")
    exact(resolution,("digest","checked","reason","terms"),"confirmation")
    need(resolution["digest"]==proposed["digest"] and resolution["checked"]==CONFIRM,
         "review the original sources and confirm this revision")
    reason=resolution["reason"]
    need(type(reason) is str and 8<=len(reason.strip())<=400,"record a specific reason for the chosen terms")
    terms=resolution["terms"]
    exact(terms,FIELDS,"chosen fields")
    integer(terms["amountMinor"],"amount",1)
    token(terms["beneficiary"],"beneficiary")
    token(terms["account"],"account")
    for k in FIELDS:
        need(terms[k]==proposed["current"][k] or terms[k] in proposed["options"][k],
             "a new term needs a new source or separate structured revision")
    changed=[k for k in FIELDS if terms[k]!=proposed["current"][k]]
    need(changed,"no revision to submit")
    updated=deepcopy(request)
    new=updated["proposal"]
    new["revision"]+=1
    new["amountMinor"]=terms["amountMinor"]
    new["roles"]["beneficiary"]=terms["beneficiary"]
    new["account"]=terms["account"]
    schema.validate(updated)
    need(sha(updated["evidence"])==sha(request["evidence"]),"evidence was changed by intake")
    return dict(draftDigest=proposed["digest"],resolution=deepcopy(resolution),confirmedIntent=True,
                adjusted=changed,request=updated,requestSha256=sha(updated),evidenceAdded=0,decision=None,
                authority="proposed-terms-only",permissions=dict(UNAVAILABLE))
