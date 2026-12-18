"""A second submission cannot silently restore capacity already consumed.

The first reviewer can support a smaller request and still establish a lower
limit than the next request needs. Compare amounts against the same right.
This is a private review rule. It does not decide payment or honor.
"""
from __future__ import annotations

from .wire import get

# (ceiling component, underlying check, premise to reconcile, local continuity)
BALANCES = {
    "invoice-balance": ("unpaid","invoice",("invoice","contract")),
    "presentation-match": ("drawing","undertaking",("instrument",)),
    "capital-cap": ("gross","exposure",("facility","roles.payer")),
    "capital-stress": ("reserve","liquidity",("facility","roles.payer")),
    "commitment-limit": ("mandate","authority",("order","contract")),
    "security-limit": ("security","priority",("facility","invoice","lot")),
}


def limit(report,key):
    if key not in BALANCES:
        return None
    name=BALANCES[key][0]
    values=report["calculations"]
    if name=="drawing":
        return values.get("bank",{}).get("remainingMinor")
    return values.get("ceilingComponents",{}).get(name)


def crossed(previous,current,key):
    if key not in BALANCES:
        return False
    a,b=previous["proposal"],current["proposal"]
    bound=limit(previous,key)
    if bound is None or b["amountMinor"]<=bound:
        return False
    return all(get(a,k)==get(b,k) for k in (*BALANCES[key][2],"currency"))


def unresolved_bounds(older, later, before, after, fresh):
    """An earlier supported premise can be stricter than the new numbers.

    Never use an older amount to expand the new one. Already-blocking amounts
    need no additional reason. The earlier file must actually support the premise.
    """
    for k,(_,link,_) in BALANCES.items():
        if (before.get(k,{}).get("state")!="supported" or
                before.get(link,{}).get("state")!="supported" or
                after.get(k,{}).get("state") not in {"open","supported"}):
            continue
        if not crossed(older,later,k):
            continue
        # A change in the unpaid balance may affect BOTH the invoice and the
        # collateral. Renew each material source, even if one opinion is new.
        if k=="security-limit" and before.get("invoice",{}).get("state")=="supported":
            if (limit(older,"invoice-balance")!=limit(later,"invoice-balance")
                    and not fresh("invoice")):
                yield k
                continue
        if not fresh(link):
            yield k


def stop_keys(older,later,pending):
    """Recover the safety decision from a comparison without seeing the packets."""
    return [k for k in pending if k in older["blocking"] or crossed(older,later,k)]


def past_due(previous,current,fresh):
    """A past expense can leave the ladder only after reconciliation."""
    old, new = previous["asOf"],current["asOf"]
    visible={e["id"]:e for e in current["finance"]["ladder"] if e["recordedOn"]<=new}
    for v in previous["finance"]["ladder"]:
        if v["recordedOn"]>old or v["kind"]!="outflow" or v["on"]<min(old,previous["actionDate"]):
            continue
        rolled = v["on"] < min(new,current["actionDate"])
        if (rolled or visible.get(v["id"])!=v) and not fresh("liquidity", v["on"] if rolled else ""):
            return True
    return False


def rewritten_leg(previous, current):
    """There is no implicit correction operation for physical receipts."""
    def admitted(q):
        return {e["id"]:e for e in (q.get("custody") or {}).get("events",[])
                if e["access"]=="review" and e["recordedOn"]<=q["asOf"] and e["observedOn"]<=q["actionDate"]}
    if previous["proposal"]["lot"]!=current["proposal"]["lot"]:
        return False
    later = admitted(current)
    return any(later.get(k)!=e for k,e in admitted(previous).items()
               if e["observedOn"]<=current["actionDate"])
