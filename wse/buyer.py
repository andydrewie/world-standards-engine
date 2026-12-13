"""Customer offer sensitivities. Same quantity and horizon, no inferred award or brand value."""
from decimal import Decimal, ROUND_CEILING, localcontext
import re

from .review_errors import require

BAD = ("Check the offer amounts, probabilities and electricity quantities.", "請核對報價、機率與用電量。")
COSTS = ("price", "unitCost", "extraCost", "premium", "investment")
LIMIT = 9_007_199_254_740_991


def integer(n, lower=0, upper=LIMIT):
    require(n is None or type(n) is int and lower <= n <= upper, BAD)


def validate(d):
    bid, energy = d["bid"], d["energy"]
    require(isinstance(bid,dict) and set(bid)=={*COSTS,"units","baseBps","offerBps","basis"}, BAD)
    require(isinstance(energy,dict) and set(energy)=={"coveredKwh","qualifiedKwh"}, BAD)
    for n in energy.values():
        integer(n)
    integer(bid["units"],1)
    for k in ("baseBps","offerBps"):
        integer(bid[k],0,10000)
    for k in COSTS:
        n = bid[k]
        require(n is None or isinstance(n,str) and re.fullmatch(r"[0-9]{1,16}(?:\.[0-9]{1,4})?",n), BAD)
    source = bid["basis"]
    require(source is None or isinstance(source,str) and source.strip() and source.isprintable()
            and len(source)<=400, BAD)


def energy_balance(e):
    covered, qualified = e["coveredKwh"], e["qualifiedKwh"]
    if not covered or qualified is None:
        return dict(**e,gapKwh=None,fit="unknown")
    gap = max(0, covered-qualified)
    return dict(**e,gapKwh=gap,fit="shortfall" if gap else "matched")


def economics(b):
    # Never infer either probability or a sales premium from the state of the evidence.
    def calc(fn, *values):
        return None if None in values else fn(*values)

    def threshold(n, divisor, quantum):
        if n is None or divisor is None or divisor <= 0:
            return None
        return max(Decimal(0), n/divisor).quantize(Decimal(quantum),rounding=ROUND_CEILING)

    with localcontext() as ctx:
        ctx.prec = 100
        price, unit, extra, premium, spend = (calc(Decimal,b[k]) for k in COSTS)
        qty = b["units"]
        old, new = (calc(lambda n:Decimal(n)/10000,b[k]) for k in ("baseBps","offerBps"))
        base = calc(lambda p,c,q:(p-c)*q,price,unit,qty)
        parity = calc(lambda total,x,q:total-x*q,base,extra,qty)
        offer = calc(lambda total,u,q:total+u*q,parity,premium,qty)
        expected = calc(lambda p,x:p*x,old,base)
        hurdle = calc(lambda a,b:a+b,expected,spend)
        headroom = calc(lambda p,x,y:p*x-y,new,offer,expected)
        shortfall = calc(lambda h,p,x:h-p*x,hurdle,new,parity)
        result = dict(baseContribution=base, offerContribution=offer, maxSpend=headroom,
                      incrementalNet=calc(lambda h,c:h-c,headroom,spend),
                      parityNet=calc(lambda x:-x,shortfall),
                      requiredPremium=threshold(shortfall,calc(lambda n,q:n*q,new,qty),"0.0001"),
                      requiredWinPct=threshold(calc(lambda n:100*n,hurdle),offer,"0.000001"))
        return {k:None if n is None else format(n or Decimal(0),"f") for k,n in result.items()}


def impact(d, claims, balance):
    bid = d["bid"]
    cost = bid["investment"]
    return dict(energy=balance, bid=dict(**economics(bid), ifLost=None if cost is None else
                                        format(-Decimal(cost) or Decimal(0),"f")),
                accountability=dict(owner=d["owner"],publicReleaseAuthorized=False,
                                    buyerAcceptance=None,verifiedPricePremium=None,reputationValue=None,
                                    revisit=[k for k,c in claims.items() if c["state"]!="yes"]))
