"""Explicit synthetic counterfactuals. No issuer is a party to this order."""
from copy import deepcopy
from wse import chain, freight

BASE = dict(feed="Recycled cobalt lot L8", processor="Processor P1", equipment="Line 7",
            pack="US carton v1", adhesive="A1", route="Ocean 7", service="US return program v1")
CASE = dict(entity="example:works", buyer="example:retailer", item="Handset 9 · 256 GB",
            site="TW-41", market="US · retail program A", order="RFQ 21", terms="Fictional contract 6 · qualified line · Apple specifications by analogy",
            date="2027-02-15", commitments=["material","delivery","footprint","fiber"], current=BASE, example=True)


def event(k, state="yes", recorded="2027-01-04", ref=None):
    return dict(check=k, state=state, recorded=recorded, ref=ref or f"Fictional · {k} review · {recorded}")


def baseline():
    shipping = deepcopy(freight.EXAMPLE)
    shipping["proposal"] = deepcopy(shipping["current"])
    return dict(proposal=deepcopy(BASE), cutoff="2027-01-04", mode="auto", extra=[], freight=shipping,
                add=[event(k) for k in chain.CHECKS if k not in ("figures","collection","tool")])


def change(name):
    step = dict(baseline(), cutoff="2027-01-11", add=[])
    if name in ("source", "combined"):
        step["proposal"]["processor"] = "Processor P2"
    if name in ("air", "combined"):
        step["proposal"]["route"] = "Air 4"
        step["freight"] = deepcopy(freight.EXAMPLE)
    if name == "glue":
        step["proposal"]["adhesive"] = "A2"
    if name == "withdraw":
        step["add"] = [event("processor","withdrawn",step["cutoff"],"Fictional · processor record withdrawn")]
    return step


def cases():
    initial = chain.start(CASE, baseline())
    results = {"base": initial}
    for name in ("source","air","combined","glue","withdraw"):
        results[name] = chain.review(initial["packet"], change(name))
    new = change("glue")
    new["cutoff"] = "2027-01-12"
    new["add"] = [event(k, recorded=new["cutoff"]) for k in ("test","formula","notice","claim")]
    results["tested"] = chain.review(results["glue"]["packet"], new)
    for key, status in (("refused","no"),("written","yes")):
        step = dict(new, cutoff="2027-01-13", add=[event("consent",status,"2027-01-13")])
        results[key] = chain.review(results["tested"]["packet"], step)
    return results
