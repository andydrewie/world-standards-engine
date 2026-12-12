"""One commitment, shared options and one Lean evaluation across all material questions."""
from datetime import date, timedelta

from . import board
from .board_money import compare_money
from .board_rules import ACTORS, AS_OF, BIND, HORIZON, LIMITS, inferred, truth
from .commitment_rules import AREAS, EXTRA, FAMILIES, ROUTES, STREAMS, compile_rules
from .portfolio import day, require
from .records import ROOT, canonical, digest, index_unique, load, decode_json
from .service import evaluate

MODEL = "commitment/1.0"
RAMP = ROOT/"cases/commitment/ramp.json"
OPTION_KEYS = "id label days low high".split()


def _inputs(o, family):
    return o[family]


def _projection(p, family):
    q = {k:p[k] for k in board.KEYS if k!="family"}
    q.update(family=family,records=[],options=[
        {**{k:o[k] for k in OPTION_KEYS},"inputs":_inputs(o,family)} for o in p["options"]])
    return q


def _fields(p, o, names):
    return {k:(o[k] if k in o else p[k]) for k in names.split()}


def _binding(p, o, key):
    if key in EXTRA:
        details = _fields(p,o,EXTRA[key])
    else:
        family, field = key.split(".")
        v = _inputs(o,family)
        details = {k:v[k] for k in BIND[family][field].split()}
        if family=="rights":
            details.update(_fields(p,o,"grant transfer days environment"))
    subject = [MODEL,p["id"],p["jurisdiction"],p["action"],o["id"],o["label"],key,details]
    return dict(entity=p["entity"],site=p["site"],period=p["date"],scope=digest(canonical(subject)))


def evidence(p, option, key, state, ref, recorded=None):
    """Explicit new reviewer attestation. A revision never regenerates the ledger."""
    options = index_unique(p["options"],"plan")
    require(key in STREAMS and option in options,"Unknown evidence stream or option")
    return dict(option=option,key=key,state=state,ref=ref,recorded=recorded or p["cutoff"],
                **_binding(p,options[option],key))


def example():
    p = load(RAMP)
    for o in p["options"]:
        keys = [*EXTRA,"labor.roster","labor.unionConsent","labor.announcement","environment.baseline"]
        if o["transfer"]:
            keys.extend("rights."+k for k in BIND["rights"])
        if o["environment"]["revised"]:
            keys.extend(["environment.agency","environment.industry"])
        for k in keys:
            if o["id"]=="relay" and k=="customer":
                continue
            def add(state):
                ref = "/".join(["SIM",o["id"],k,state])
                p["records"].append(evidence(p,o["id"],k,state,ref))
            add("yes")
            if o["id"]=="rush" and k=="utilities":
                add("no")
    return p


def check(p):
    board.fields(p, (set(board.KEYS)-{"family"}) | {"target","basis"}, "commitment")
    require(p["route"] in ROUTES, "Choose the proposed route or unknown")
    if p["basis"] is not None:
        board.text(p["basis"])
    board.day(p["target"])
    require(isinstance(p["options"],list) and 2<=len(p["options"])<=4,"Compare two to four plans")
    for o in p["options"]:
        board.fields(o, [*OPTION_KEYS,"labor","environment","rights","transfer","grant","community"], "plan")
        for key in ("transfer","community"):
            require(o[key] is None or type(o[key]) is bool,"Declare scope or leave it unknown")
        if o["transfer"] is True:
            board.text(o["grant"])
        else:
            require(o["grant"] is None, "Specify transfer scope before identifying a grant")
    for family in FAMILIES:
        board.check(_projection(p,family))
    require(AS_OF <= p["cutoff"] <= p["date"] <= HORIZON and p["jurisdiction"]=="TW",
            "Expected TW and a prospective decision within the coverage window")
    for o in p["options"]:
        require(o["labor"]["flex"] is False and o["labor"]["filed"] is None,
                "Use the ordinary regime for this exercise")
        require(o["days"] is None or o["days"]<=365,"Expected at most 365 calendar days")
    require(isinstance(p["records"],list) and len(p["records"])<=256,"At most 256 evidence entries")
    ids = {o["id"] for o in p["options"]}
    for record in p["records"]:
        board.fields(record, (*board.WIRE,"option","key","ref"),"attestation")
        for value in record.values():
            board.text(value)
        require(record["option"] in ids and record["key"] in STREAMS and
                record["state"] in ("yes","no","unknown","conflict","withdrawn"),"Invalid evidence")
        day(record["recorded"])
        day(record["period"])


def _resolve(p, decision):
    groups, support = [], {}
    for o in p["options"]:
        for key in STREAMS:
            name = o["id"]+"/"+key
            recs = [r for r in p["records"] if (r["option"],r["key"])==(o["id"],key)]
            expected = _binding(p,o,key)
            groups.append({"id":name,**expected,"records":[{k:r[k] for k in board.WIRE} for r in recs]})
            support[name] = dict(key=key,expected=expected,records=recs)
    return board.resolve_groups(p["cutoff"],decision,groups,support)


def timing(p,o):
    """Parallel work. Delivery cannot precede readiness of either dependency."""
    start = date.fromisoformat(p["date"])
    water = o["environment"]["completion"]
    planned = start+timedelta(days=o["days"]) if o["days"] is not None else None
    finish = max(planned,date.fromisoformat(water)) if planned and water and water>=p["date"] else None
    target = date.fromisoformat(p["target"])
    return {"line":planned.isoformat() if planned else None,"water":water,"target":p["target"],
            "finish":finish.isoformat() if finish else None,"slack":(target-finish).days if finish else None,
            "elapsed":(finish-start).days if finish else None}


def _facts(p,o,support,t):
    facts = {k:support[o["id"]+"/"+k]["state"] for k in STREAMS}
    for family in FAMILIES:
        values = inferred({**p,"family":family},{"inputs":_inputs(o,family)})
        facts.update({family+"."+k:v for k,v in values.items()})
    facts.update(always="yes",transfer=truth(o["transfer"]),offsite=truth(o["community"]),
                 priced="yes" if o["high"] is not None else "unknown",community="unknown",
                 routeDeclared="yes" if p["route"]!="unknown" and p["basis"] else "unknown",
                 startOnTime=truth(p["date"]<=t["target"]),
                 lineOnTime=truth(t["line"]<=t["target"] if t["line"] else None),
                 waterOnTime=truth(t["water"]<=t["target"] if t["water"] and t["water"]>=p["date"] else None))
    return facts


def _describe(p,o,f,info,support,t,facts):
    key, family = f["ruleId"], info["family"]
    f.update({k:info[k] for k in ("title","owner","next","authority","area","family")})
    excluded = f["evaluation"]=="not-applicable"
    outside = ((key=="community" and o["community"] is True) or
               (family in FAMILIES and (p["entity"] not in ACTORS[family]
                                        or _inputs(o,family).get("ordinary") is False
                                        or (family=="rights" and False in o["rights"].values()))))
    f["coverage"] = ("excluded" if excluded else
                     "outside" if outside else
                     "conflict" if f["evidence"]=="conflicting" else
                     "missing" if f["evaluation"]=="unresolved" else "assessed")
    if excluded:
        f["why"] = (["No downstream sublicense proposed.","未提議對外再授權。"] if family=="rights" else
                    ["No additional off-site effect declared in this scenario.","本情境聲明無新增廠外影響。"] if key=="community" else
                    ["Ordinary limit selected. No extended regime.","採一般上限，未採彈性延長制度。"] if key in ("labor.cycle","labor.filing") else
                    ["This consent route is inactive under the stated hours and representation.","依所報工時與工會狀態，此同意程序不適用。"])
    obs = {}
    if family in FAMILIES:
        v = _inputs(o,family)
        obs = {k:v[k] for k in info["observes"]}
        if key.endswith(".boundary"):
            obs.update(entity=p["entity"],site=p["site"],start=p["date"],inScope=facts[family+".inScope"])
            obs.update({k:v[k] for k in ("ordinary","domestic","tradeSecret","soleOwner") if k in v})
        if family=="rights":
            obs.update(transfer=o["transfer"],grant=o["grant"])
        if key in ("labor.unionConsent","labor.meetingConsent","labor.announcement"):
            obs.update(extension=facts["labor.extension"])
    elif key in EXTRA:
        obs = _fields(p,o,EXTRA[key])
    else:
        obs = t if key=="delivery" else {"community":o["community"]}
    f.update(observed=obs,support=[] if excluded else [support[o["id"]+"/"+k] for k in info["streams"]])


def route_review(p):
    folder = ROOT/"research/commitment/governance"
    raw = (folder/"sources.json").read_bytes()
    require(digest(raw)=="32d4cbada2c0a981b1a68ea68a4af5a21796539537598868ca4a6700615243f2",
            "Route prompts changed. Recheck the source package.")
    sources = decode_json(raw)
    require(digest((folder/"statutes.json").read_bytes())==sources["projection"]["sha256"],
            "Recheck the governance projection")
    body = p["route"]
    notes = sources["routes"][body]
    issuer = p["entity"]==sources["issuer"]["registration"]
    return dict(body=body,label=ROUTES[body],basis=p["basis"],prompt=notes["prompt"],
                sourceSha256=digest(raw),review=sources["review"],
                references=[k for k in notes["basis"] if issuer or "." in k])


def assess(proposal, decision="none"):
    check(proposal)
    p = {**proposal,"records":[r for r in proposal["records"] if r["recorded"]<=proposal["cutoff"]]}
    rules, metadata, sources = compile_rules()
    support, receipt, permission = _resolve(p,decision)
    org = board.actor(p["entity"])
    timings = {o["id"]:timing(p,o) for o in p["options"]}
    options = index_unique(p["options"],"option")
    alts = [dict(id=k,label=o["label"] if isinstance(o["label"],str) else o["label"][0],
                 facts=_facts(p,o,support,timings[k]),costs=[]) for k,o in options.items()]
    money = {**p,"options":[{**o,"days":timings[k]["elapsed"]} for k,o in options.items()]}
    finance = compare_money(money,[])[1]
    route = route_review(p)
    material = [MODEL,p,org,sources,rules,metadata,alts,route,finance,timings]
    wire = dict(schemaVersion="1.0.0",decisionId="Packet-"+digest(canonical(material)),
                profile="TW",actionDate=p["date"],knowledgeDate=p["cutoff"],coverageGaps=[],
                proposedAlternativeId=alts[0]["id"],rules=rules,alternatives=alts)
    result, execution = evaluate(wire)
    rows = index_unique(result["alternatives"],"evaluated plan")
    require(rows.keys()==options.keys(),"Option identity drift")
    result["alternatives"] = [rows[k] for k in options]
    for raw in alts:
        key = raw["id"]
        o, row = options[key],rows[key]
        row.update(label=o["label"],**timings[key])
        for f in row["findings"]:
            _describe(p,o,f,metadata[f["ruleId"]],support,timings[key],raw["facts"])
    preference, finance = compare_money(money,result["recommendation"]["eligibleIds"])
    return {**result,"model":MODEL,"simulated":True,"executionAuthorized":permission,
            "wire":wire,"execution":{**execution,**receipt},"organization":org,"route":route,
            "areas":AREAS,"sources":sources,"scope":{k:LIMITS[k] for k in FAMILIES},
            "finance":finance,"recommendation":preference,"review":"machine-research",
            "reportingEntity":{"scheme":"https://github.com/andydrewie/world-standards-engine/entity/tw-business-number",
                               "identifier":p["entity"]},
            "evidenceTheorems":["Wse.BoardProofs."+c for c in board.CLAIMS]}
