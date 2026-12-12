"""Versioned proposal intake, executable legal tests and assembly of the meeting record."""
import argparse
from pathlib import Path
import re
import subprocess

from .board_history import step, reopen
from .board_money import compare_money
from .board_rules import ACTORS, AS_OF, BANKS, BIND, FIELDS, LIMITS, NAMES, inferred, plan
from .portfolio import require, day, bilingual
from .records import ROOT, canonical, decode_json, digest, index_unique, load
from .service import evaluate, _binary_digest, EngineUnavailable

RESEARCH = ROOT / "research/board"
CASES = ROOT / "cases/board"
BIN = ROOT / ".lake/build/bin/wse-evidence"
DOMAINS = {"labor":"labor-human-rights", "environment":"sustainability-environment",
           "bank":"privacy-data", "treasury":"corporate-governance", "rights":"contracts-ip-competition"}
VERSIONS = "board/1.0"
BINDING = ("entity", "site", "period", "scope")
WIRE = (*BINDING, "state", "recorded")
KEYS = "id family entity site jurisdiction action date cutoff objectives owner route preference currency priceDate capBps options records".split()
CLAIMS = ("exactSupport", "withdrawalRemovesSupport", "opposingClaimsConflict",
          "futureDoesNotRewriteHistory", "scopedPermission")


def fields(obj, keys, context):
    require(isinstance(obj, dict) and set(obj)==set(keys), f"Missing or unexpected fields in {context}")


def label(s):
    if isinstance(s,list):
        bilingual(s)
        for v in s:
            text(v)
    else:
        text(s)


def text(s):
    require(isinstance(s, str) and s.strip() and len(s)<=1500, "Expected 1–1500 characters")


def ident(v):
    require(isinstance(v,str) and re.fullmatch(r"[A-Za-z0-9-]{1,64}",v), "Invalid identifier")


def check(p, inherited=0):
    fields(p, KEYS, "proposal")
    ident(p["id"])
    family = p["family"]
    require(isinstance(family,str) and family in FIELDS,"Unsupported decision family")
    require(p["currency"]=="TWD","Expected whole TWD")
    require(p["preference"] in ("speed","cost","open"), "Choose speed, cost or open")
    require(day(p["priceDate"]) <= day(p["cutoff"]), "Estimate after evidence cutoff")
    day(p["date"])
    require(p["capBps"] is None or type(p["capBps"]) is int and 0<=p["capBps"]<=10000, "Invalid asset fraction")
    for k in ("entity","site","jurisdiction"):
        text(p[k])
    require(re.fullmatch("[0-9]{8}",p["entity"]), "Use the eight digit actor identifier")
    for k in ("action","owner","route","objectives"):
        label(p[k])
    require(isinstance(p["options"],list) and 1<=len(p["options"])<=4,"Supply 1–4 plans")
    for opt in p["options"]:
        fields(opt,"id label days low high inputs".split(),"option")
        ident(opt["id"])
        label(opt["label"])
        for k in ("days","low","high"):
            v = opt[k]
            require(v is None or type(v) is int and 0<=v<=10**15,"Expected nonnegative whole amounts or null")
        require((opt["low"] is None and opt["high"] is None) or
                (None not in (opt["low"],opt["high"]) and opt["low"]<=opt["high"]),"Incomplete or reversed interval")
        fields(opt["inputs"],FIELDS[family],"model inputs")
        for k,(kind,*_) in FIELDS[family].items():
            value = opt["inputs"][k]
            if value is None:
                continue
            if kind=="date":
                day(value)
            elif kind=="text":
                text(value)
            elif kind=="int":
                require(type(value) is int and 0<=value<=10**9, f"Expected a nonnegative integer for {k}")
            else:
                require(type(value) is bool,f"Expected a boolean for {k}")
    options=index_unique(p["options"],"plan")
    require(isinstance(p["records"],list) and len(p["records"])<=256,"At most 256 evidence events")
    for pos,record in enumerate(p["records"]):
        fields(record,(*WIRE,"option","key","ref"),"evidence")
        for k in record:
            text(record[k])
        ident(record["option"])
        require(pos < inherited or record["option"] in options,"Evidence references an unknown plan")
        day(record["recorded"])
        day(record["period"])
        require(record["key"] in BIND[family] and record["state"] in ("yes","no","unknown","conflict","withdrawn"),
                "Unknown evidence stream or state")


def binding(p, o, key):
    dependencies = BIND[p["family"]][key].split()
    scope = [VERSIONS, p["id"], p["family"], p["jurisdiction"], p["action"], o["id"], o["label"], key,
             {k:o["inputs"][k] for k in dependencies}]
    if p["family"]=="bank" and key=="delegation":
        # The mandate attests this route, responsible officer and commitment band.
        scope.extend([p["owner"], p["route"], o["low"], o["high"], p["currency"]])
    return dict(entity=p["entity"], site=p["site"], period=p["date"], scope=digest(canonical(scope)))


def evidence(p, option, key, state, ref, recorded=None):
    """Construct a new native evidence entry. Existing observations are never rebound on revision."""
    opts = index_unique(p["options"], "option")
    require(option in opts and key in BIND[p["family"]],"Unknown option or evidence key")
    return dict(option=option, key=key, **binding(p,opts[option],key), recorded=recorded or p["cutoff"],
                state=state, ref=ref)


def resolve(p, vote):
    groups, support = [], {}
    for o in p["options"]:
        for key in BIND[p["family"]]:
            name = o["id"]+"/"+key
            records = [r for r in p["records"] if (r["option"],r["key"])==(o["id"],key)]
            expected = binding(p,o,key)
            groups.append({"id":name, **expected,"records":[{k:r[k] for k in WIRE} for r in records]})
            support[name] = {"key":key,"expected":expected,"records":records}
    return resolve_groups(p["cutoff"],vote,groups,support)


def resolve_groups(cutoff, vote, groups, support):
    """Run the same pinned evidence resolver for single and joint proposals."""
    raw = canonical({"cutoff":cutoff,"decision":vote,"groups":groups})
    try:
        out = decode_json(subprocess.run([str(BIN)],input=raw,capture_output=True,check=True,timeout=12).stdout)
        st = BIN.stat()
        binary = _binary_digest(BIN,(st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns))
    except (OSError,subprocess.SubprocessError) as exc:
        raise EngineUnavailable("Cannot execute the pinned evidence checker") from exc
    matched = index_unique(out["groups"],"evidence group")
    require(out["executionAuthorized"] is False and matched.keys()==support.keys(), "Invalid resolver response")
    for k,v in support.items():
        v.update(state=matched[k]["state"],fit=matched[k]["fit"])
    return support, {"evidenceInputSha256":digest(raw),"evidenceBinarySha256":binary}, out["executionAuthorized"]


def trusted(path):
    data = path.read_bytes()
    pins = load(RESEARCH/"pins.json")
    require(pins.get(str(path.relative_to(ROOT)))==digest(data), "Suspended pending source review: "+path.name)
    return decode_json(data)


def materials(family, definitions):
    lane = {"bank":"banks","treasury":"banks","environment":"env"}.get(family,family)
    items = trusted(RESEARCH / "authorities" / (lane+".json"))
    index = index_unique(items,"authority")
    required = sorted({k for r in definitions for k in r["authority"]})
    require(all(k in index for k in required),"Missing governing instrument")
    return {k:index[k] for k in required}


def actor(entity):
    for issuer in trusted(RESEARCH/"entities.json"):
        for a in [issuer,*issuer["subsidiaries"]]:
            if a["businessId"]==entity:
                return {"name":[a["name"],a["nameZh"]],"code":issuer["code"],"businessId":entity,
                        "relationship":"issuer" if issuer==a else "bank-subsidiary","source":issuer["source"],
                        "unit":a.get("obuCode"),"references":a.get("fscReferences",[])}
    return {"name":[entity,entity],"businessId":entity,"relationship":"unverified","code":None}


def dependencies(expr):
    if expr["op"]=="fact":
        return {expr["key"]}
    if expr["op"]=="not":
        return dependencies(expr["arg"])
    return set().union(*(dependencies(x) for x in expr["args"]))


def assess(p, decision="none", *, _inherited=0):
    check(p,_inherited)
    # Future reports cannot supply earlier assessments or even perturb their semantic IDs.
    p = {**p,"records":[r for r in p["records"] if r["recorded"]<=p["cutoff"]]}
    family = p["family"]
    definitions = plan(family)
    sources = materials(family,definitions)
    org = actor(p["entity"])
    if p["entity"] in ACTORS[family]:
        require(org["code"] == ACTORS[family][p["entity"]], "Actor registry drift")
    support, receipt, permission = resolve(p,decision)
    rules = [{"id":r["id"], "interpretationId":"board."+family+"."+r["id"]+".v1", "profiles":["TW"],
              "domains":[DOMAINS[family]], "applies":r["when"], "requires":r["needs"], "effect":r["effect"]}
             for r in definitions]
    alternatives = []
    for opt in p["options"]:
        name = opt["id"]
        facts = inferred(p,opt)
        facts.update({k:support[name+"/"+k]["state"] for k in BIND[family]})
        if family=="labor" and opt["inputs"]["filed"] and facts["filing"]=="yes":
            receipt_day=max(r["recorded"] for r in support[name+"/filing"]["records"])
            if receipt_day < opt["inputs"]["filed"] and facts["timely"]=="yes":
                facts["timely"]="unknown"
        alternatives.append({"id":name,"label":opt["label"] if isinstance(opt["label"],str) else opt["label"][0],
                             "facts":facts,"costs":[]})
    balance = compare_money(p,[])[1]["assets"]
    material = {"mapping":VERSIONS,"proposal":p,"rules":rules,"instruments":sources,"organization":org,
                "basis":balance,"alternatives":alternatives}
    payload = {"schemaVersion":"1.0.0","decisionId":"Board-"+digest(canonical(material)),
               "profile":"TW","actionDate":p["date"],"knowledgeDate":p["cutoff"],"coverageGaps":[],
               "proposedAlternativeId":alternatives[0]["id"],"rules":rules,"alternatives":alternatives}
    result, execution = evaluate(payload)
    # Wire sorts identifiers. Join by stable ID, then restore proposal order.
    rows = index_unique(result["alternatives"],"evaluated option")
    require(rows.keys()=={o["id"] for o in p["options"]},"Option identity drift")
    result["alternatives"]=[rows[o["id"]] for o in p["options"]]
    specs = index_unique(definitions,"test")
    for i,(alt,opt) in enumerate(zip(result["alternatives"],p["options"],strict=True)):
        alt["label"] = opt["label"]
        for finding in alt["findings"]:
            spec=specs[finding["ruleId"]]
            affected = dependencies(spec["needs"]) | dependencies(spec["when"])
            keys = sorted(affected.intersection(BIND[family]))
            finding.update({k:spec[k] for k in ("title","authority","next","owner")})
            finding["observed"] = {k:opt["inputs"][k] for k in spec["observes"]}
            if spec["id"]=="boundary":
                finding["observed"].update({k:opt["inputs"][k] for k in opt["inputs"]
                    if k in ("domestic","ordinary","soleOwner","tradeSecret","policyVersion","previous","candidate","major")})
                finding["observed"].update(entity=p["entity"],site=p["site"],date=p["date"],jurisdiction=p["jurisdiction"])
            finding["support"]=[support[opt["id"]+"/"+k] for k in keys]
            if family=="labor" and spec["id"] in ("roster","filing"):
                key="consistent" if spec["id"]=="roster" else "timely"
                finding["observed"][key]=alternatives[i]["facts"][key]
            if spec["id"]=="deadline":
                v=opt["inputs"]
                states = [s["state"] for s in finding["support"]]
                attested=alternatives[i]["facts"]
                valid=attested["baseline"]=="yes" and attested["inScope"]=="yes" and v["deadline"]
                finding["operative"]=(None if not valid else v["deadline"] if not v["revised"] or "no" in states else
                                      v["revised"] if states==["yes","yes"] else None)
    recommendation, finance = compare_money(p,result["recommendation"]["eligibleIds"])
    return {**result,"execution":{**execution,**receipt},"executionAuthorized":permission,
            "model":VERSIONS,"organization":org,"scope":LIMITS[family],"baseline":AS_OF,"sources":sources,
            "reportingEntity":{"scheme":"https://github.com/andydrewie/world-standards-engine/entity/tw-business-number",
                               "identifier":p["entity"]},
            "wire":payload,"recommendation":recommendation,"finance":finance,
            "simulated":True,"review":"machine-research","evidenceTheorems":["Wse.BoardProofs."+c for c in CLAIMS]}


def example(family):
    require(family in FIELDS,"Unknown example")
    p = load(CASES / (family+".json"))
    seed=p.pop("seed")
    for option,values in seed.items():
        for k,state in values.items():
            p["records"].append(evidence(p,option,k,state,"SIM/"+p["id"]+"/"+option+"/"+k))
    check(p)
    return p


def main():
    from .board_brief import brief
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--example", choices=list(NAMES))
    mode.add_argument("--proposal",type=Path)
    mode.add_argument("--resume",type=Path)
    parser.add_argument("--event",type=Path,action="append",default=[])
    parser.add_argument("--save",type=Path)
    parser.add_argument("--brief",type=Path)
    parser.add_argument("--language",choices=["en","zh-Hant"],default="en")
    parser.add_argument("--xbrl",type=Path)
    args=parser.parse_args()
    try:
        if args.resume:
            doc=reopen(load(args.resume))
        else:
            p = load(args.proposal) if args.proposal else example(args.example)
            doc=step(None,{"type":"create","proposal":p})
        for f in args.event:
            doc=step(doc,load(f))
        current=doc["versions"][-1]
        if args.brief:
            args.brief.write_text(brief(doc,args.language),encoding="utf-8")
        if args.xbrl:
            from adapters.board_xbrl import zip_bytes
            args.xbrl.write_bytes(zip_bytes(current["proposal"],current["assessment"]))
        if args.save:
            with args.save.open("xb") as f:
                f.write(canonical(doc)+b"\n")
        print(canonical(current["assessment"]).decode())
    except (ValueError,KeyError,TypeError,OSError,EngineUnavailable) as exc:
        parser.error(str(exc))


if __name__=="__main__":
    main()
