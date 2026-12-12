"""Recompute the held advice comparison, paired checks and sensitivity ledger."""
import json

from wse.decision import assess, record
from wse.portfolio import require
from wse.records import ROOT, digest, index_unique, load
from wse.retrospective import LOSS
from wse.rollout import compare
from .experiment.run import BASE, drafts, supplement

REVISION = BASE.parent / "revision"
ARMS = {"public": ["37","16"], "assisted": ["21","09"]}


def advice():
    rubric, marks = load(BASE.parent/"rubric.json"), load(BASE/"marks.json")
    require((BASE/"supplement.txt").read_text() == supplement()+"\n", "Prompt drift")
    require(set(marks) == set(sum(ARMS.values(), [])), "Missing response")
    totals = {}
    for label, agents in ARMS.items():
        rows = {}
        for agent in agents:
            rows[agent] = {}
            for case, spec in rubric["cases"].items():
                cell = marks[agent][case]
                checks = spec["checks"]
                require(set(cell) == set(checks) | {"errors"} and len(checks) == 5, "Rubric drift")
                require(all(cell[k][0] in (0,1) and cell[k][1] for k in checks), "Missing mark")
                rows[agent][case] = dict(earned=sum(cell[k][0] for k in checks), errors=cell["errors"])
        totals[label] = dict(scores=rows, earned=sum(x["earned"] for a in rows.values() for x in a.values()), possible=30)
    return totals


def revision():
    result = compare(load(REVISION/"ledger.json"))
    key = load(REVISION/"key.json")
    details = {}
    for method, rows in [("agent",load(REVISION/"response.json")), ("wse",result["summary"])]:
        require(rows.keys()==key.keys() and len(key)==6, "Changed tool set")
        earned = 0
        for k,(before,after,keys) in key.items():
            a,b,actual = rows[k]
            earned += int(a==before)+int(b==after)+int(sorted(keys)==sorted(actual))
        details[method] = dict(earned=earned, possible=18, answers=rows)
    return details


def historical():
    sources = index_unique(load(BASE.parent/"acceptance-sources.json")["sources"],"source")
    mailiao = load(ROOT/"research/replay/mailiao/sources.json")["sources"]
    umc = load(ROOT/"research/board/incidents/rights.json")[0]
    receipts = {k:(x["date"], x["sha256"]) for k,x in sources.items()}
    receipts.update({k:(mailiao[k]["knownBy"],mailiao[k]["sha256"]) for k in ("pre95","issuer23","pre96","ministry")})
    for i,day in [(0,umc["publication"]),(3,"2016-05-25")]:
        receipts[f"rights-umc:{i}"] = (day,umc["sources"][i]["sha256"])
    require("2,596,046 thousand" in sources["tsmc-loss"]["observation"] and
            "TWD 300,000" in mailiao["ministry"]["observations"], "Reconcile stated units")
    # Later sources describe the incident, admitted use or missed trials. These are not release records.
    outcomes = {
        "A": ("tsmc-revision","tsmc-loss",LOSS,"cost of revenue","isolate"),
        "B": ("rights-umc:0","rights-umc:0",umc["penalty"]["amount"],"fine imposed","rights"),
        "C": ("ministry","ministry",300_000,"fine imposed",None),
    }
    cases = {}
    for key,d in drafts():
        design = load(BASE/"design.json")["cases"][key]
        review = assess(d)
        later, money_ref, severity, kind, challenged = outcomes[key]
        require(all(receipts[k][0] <= d["cutoff"] for k in design["public"]), "Hindsight in inputs")
        require(all(receipts[k][0] > d["date"] for k in (later, money_ref)), "Outcome seal failed")
        # Explicitly synthetic intervention test. It never becomes a historical fact.
        if challenged:
            no = record(dict(draft=d, key=challenged, state="no", ref="Synthetic failed review", recorded=d["cutoff"]))
            stress = assess(dict(d, records=[no["record"]]))
            stress = dict(check=challenged, status=stress["status"])
        else:
            stress = None  # Later refusal cannot be linked safely to July's request.
        net = {}
        for bps in (0,100,1000,10000):
            # All-in scenario price already includes delay. No amounts in the earlier assessment.
            model = assess(dict(d, exposure=severity, cost=design["price"], delayDays=0,
                                lowBps=bps, highBps=bps))
            require(model["status"] == review["status"], "Money overrode a gate")
            net[str(bps)] = model["money"]["netLow"]
        cases[key] = dict(
            before=dict(cutoff=d["cutoff"], sources={k:list(receipts[k]) for k in design["public"]},
                        status=review["status"], checks=review["checks"], digest=review["digest"],
                        net=review["money"]["netLow"]),
            after=dict(observation=later, outcome=money_ref, known=receipts[later][0],
                       amountKnown=receipts[money_ref][0], amount=severity, kind=kind, currency=d["currency"]),
            syntheticFailure=stress, sensitivity=dict(allIn=design["price"], netByBps=net,
                           thresholdPP=model["money"]["breakEvenPct"], feasibility=model["money"]["feasibility"]),
            attributedSavings=None)
    return cases


def result():
    files = [BASE.parent/"rubric.json", BASE.parent/"acceptance-sources.json",
             ROOT/"cases/decision/policy.json",*(BASE/k for k in
             ("packet.txt","design.json","supplement.txt","replies.md","marks.json")),
             *(REVISION/k for k in ("key.json","ledger.json","packet.txt","scoring.txt","response.json"))]
    return dict(sha256={str(p.relative_to(ROOT)):digest(p.read_bytes()) for p in files},
                advice=advice(), historical=historical(), revision=revision())


if __name__ == "__main__":
    print(json.dumps(result(), ensure_ascii=False, indent=2))
