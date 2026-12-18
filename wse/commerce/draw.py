"""Selected documentary checks on one invented purchase of GPU equipment.

The historical form is not a borrowing record. No pricing or general right to
fund, independent adverse-event analysis, default finding or operational power.
See research/commerce/record/borrowing.md for the predeclared test.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta
import re

from . import wire
from .wire import need

VERSION = "cluster-draw/1"
SCREEN = "cluster-review/1"
DAY = "2026-06-04"
ID = re.compile("[A-Z][A-Z0-9]{0,19}")
CONTRACT = "https://www.sec.gov/Archives/edgar/data/1769628/000176962826000129/ex1011.htm"
RELIANCE = "1.01 DC Funding Conditions"
COMMON = {"title": RELIANCE+" (a)", "insurance-file": "4.02(e)", "installation-certificate":"4.02(s)"}
DIRECT = {"delivery": RELIANCE+" (b)", "power": RELIANCE+" (c)(i)",
          "power-contract": RELIANCE+" (c)(ii)", "coverage": RELIANCE+" (c)(iii)",
          "independent-d": RELIANCE+" (d)"}
TEST = {"testing-certificate": RELIANCE+" final paragraph (2)"}
AFTER = {"report": (30,"5.29(1)"), "completion": (30,"5.29(2)"), "rack": (60,"5.22(a)")}
NO_RIGHT = dict(approve=False, authorize=False, execute=False, publish=False)
LIMIT = dict(
    en="A conditional arithmetic limit on the selected purchase basis only. Check all remaining terms, "
       "redactions and authority independently. No loan availability, default, extension or right to act is established.",
    zh="僅按所選採購基礎試算上限。其餘條款、遮蔽內容及權限均須獨立覆核。"
       "本結果無法認定實際可貸額、違約、展延或行動權限。")
PROFILE = dict(
    id="one-purchased-tranche/1", type="contract-reading", edition="2026-03-30",
    publicFrom="2026-03-31", source="DN-CW40", url=CONTRACT, jurisdiction="New York · 9.07",
    standard="One fictional noninitial, non-top-up draw. Purchased nonexempt equipment, single external seller, "
             "USD, zero fees, no other purchases or adjustments. All facts stipulated.",
    interpretation="Count affirmed accepted purchases only on the specified reliance path. Conflicts pause the "
                   "selection. Treat all commercial actions and filings separately.",
    clauses=["1.01", "1.04", "1.05", "4.02(e),(j),(m)(ii),(s)", "5.22(a)", "5.29"],
    exceptions="Other terms, waivers, extensions, future or transferred assets, pricing, fees, testing details, "
               "tax arrangements, timing and eligibility require independent review.",
    review="pending-independent-specialist", owner="Credit counsel and loan operations",
    reserved=["Authenticated complete current agreement and consents", "All other 4.02 conditions, including (i), "
              "(k), (l), (t)–(w)", "All commitments, cumulative draws, allocation, title and security interests",
              "Responsible officer notices, follow-up requests, amendments and remedies",
              "Export authorization and identity of actual operators and users"],
    permission="Synthetic holder training file only. Withhold by default.")


def _validate(packet):
    wire.clean(packet)
    wire.exact(packet, ("version","asOf","route","title","amountMinor","clusters","drawn","evidence"),"draw")
    need(packet["version"]==VERSION, "unsupported draw version")
    need(DAY <= wire.day(packet["asOf"]) <= "2026-08-31", "outside example review period")
    need(packet["route"] in ("accepted","ordinary"), "invalid reliance path")
    need(packet["title"] in ("credit-party","tax-holder"), "invalid title treatment")
    need(type(packet["drawn"]) is bool, "state whether a draw occurred")
    wire.integer(packet["amountMinor"], "USD cents", 1)
    clusters = wire.unique(packet["clusters"],"cluster",12)
    need(clusters, "supply at least one cluster")
    for k, row in clusters.items():
        wire.exact(row, ("id","priceMinor"), "cluster")
        need(ID.fullmatch(k), "invalid cluster reference")
        wire.integer(row["priceMinor"], "purchase cents", 1)
    allowed = set(COMMON) | set(DIRECT) | set(TEST) | set(AFTER) | {"lien"}
    allowed.update("acceptance."+key for key in clusters)
    for k, row in wire.unique(packet["evidence"],"source",160).items():
        wire.exact(row, ("id","field","state","happened","known","access"), "source")
        need(ID.fullmatch(k), "invalid record reference")
        need(type(row["field"]) is str and row["field"] in allowed, "unrecognized review item")
        need(row["access"] in ("review","private") and row["state"] in ("yes","no"), "invalid record state")
        start = DAY if row["field"] in AFTER else "2026-03-31"
        need(start <= wire.day(row["happened"]) <= wire.day(row["known"]) <= "2026-12-31",
             "invalid source dates")


def _condition(field, clause, rows):
    states = {row["state"] for row in rows}
    if states == {"yes","no"}:
        state = "conflict"
    elif "no" in states:
        state = "block"
    else:
        state = "supported" if states else "open"
    return dict(id=field, clause=clause, state=state, evidence=sorted(row["id"] for row in rows))


def _screen(packet, received, cutoff):
    """Evidence about the event then. Later conditions cannot confer retroactive support."""
    rows = defaultdict(list)
    for row in received:
        if row["happened"] <= DAY and row["known"] <= cutoff:
            rows[row["field"]].append(row)
    fields = dict(COMMON)
    if packet["title"] == "tax-holder":
        fields["lien"] = RELIANCE+" (a)(ii)"
    via_acceptance = packet["route"] == "accepted"
    fields.update(TEST if via_acceptance else DIRECT)
    checks = [_condition(field, clause, rows[field]) for field, clause in fields.items()]
    stops = [v["id"] for v in checks if v["state"] in ("block","conflict")]
    gaps = [v["id"] for v in checks if v["state"] == "open"]
    supported = possible = 0
    counted = []
    for item in sorted(packet["clusters"], key=lambda c:c["id"]):
        key = "acceptance."+item["id"]
        condition = (_condition(key, RELIANCE+" final paragraph (1)", rows[key]) if via_acceptance else None)
        state = condition["state"] if condition else "supported"
        confirmed, potential = state == "supported", state != "block"
        price = item["priceMinor"]
        if confirmed:
            supported += price
        if potential:
            possible += price
        if state == "conflict":
            stops.append(key)
        counted.append(dict(**item, included=confirmed, possible=potential, acceptance=condition))
    # The greatest whole cents satisfying 10 × request <= 9 × eligible purchase cents.
    low, high = (n*9//10 for n in (supported,possible))
    amount = packet["amountMinor"]
    if amount > high:
        status = "block"
        stops.append("amount")
    elif amount > low:
        status = "open"
        gaps.append("amount")
    else:
        status = "supported"
    checks.append(dict(id="amount", clause="1.01 Funding Date GPU Amount · 4.02(j)", state=status,
                       evidence=sorted(e for c in counted if c["acceptance"] for e in c["acceptance"]["evidence"])))
    return dict(knownBy=cutoff, blocking=stops, open=gaps, checks=checks, purchases=counted,
                confirmedPurchasesMinor=supported, possiblePurchasesMinor=possible,
                supportedMinor=low, possibleMinor=high, possibleExcessMinor=max(0,amount-low),
                certainExcessMinor=max(0,amount-high),
                handoff="hold-proposal" if stops else "seek-evidence" if gaps else "human-review")


def _filing(key, received, cutoff):
    """The two nominal due days and the one roll are fixed by this exercise."""
    days, clause = AFTER[key]
    nominal = date.fromisoformat(DAY)+timedelta(days=days)
    deadline = nominal
    while deadline.weekday() > 4:
        deadline += timedelta(days=1)
    due = deadline.isoformat()
    confirmations = []
    testimony = defaultdict(set)
    ids = []
    for row in received:
        if row["field"] != key:
            continue
        ids.append(row["id"])
        testimony[row["happened"]].add(row["state"])
        if row["state"] == "yes":
            confirmations.append((row["happened"],row["known"]))
    actual = known = None
    if any(len(states)>1 for states in testimony.values()):
        state = "conflict"
    elif confirmations:
        actual, known = min(confirmations)
        state = "timely" if actual <= due else "late"
    else:
        state = "overdue" if cutoff > due else "due" if cutoff == due else "pending"
    return dict(id=key, clause=clause, nominalOn=nominal.isoformat(), dueOn=due, evidence=sorted(ids),
                state=state, deliveredOn=actual, knownOn=known,
                knownAfterDue=(known>due if known else None), owner="Loan operations")


def review(packet):
    """Only the visible projection influences this private advisory report."""
    _validate(packet)
    received = [row for row in packet["evidence"] if row["access"]=="review" and row["known"]<=packet["asOf"]
                and (row["field"] not in AFTER or packet["drawn"])]
    received.sort(key=lambda row:row["id"])
    original = _screen(packet,received,DAY)
    current = _screen(packet,received,packet["asOf"])
    filings = [_filing(key,received,packet["asOf"]) for key in AFTER
               if packet["drawn"] and (key=="rack" or packet["route"]=="accepted")]
    def index(items):
        return {i["id"]:i for i in items["checks"]+[c["acceptance"] for c in items["purchases"] if c["acceptance"]]}
    left, right = map(index,[original,current])
    terms = {k:v for k,v in packet.items() if k not in ("version","evidence")}
    terms["clusters"] = sorted(terms["clusters"],key=lambda c:c["id"])
    result = dict(version=SCREEN, profile=PROFILE, currency="USD", asOf=packet["asOf"], reviewDay=DAY,
                  terms=terms, original=original, reconstructed=current, filings=filings,
                  reconsidered=[k for k in left if left[k]!=right[k]],
                  evidence=received, sourceBasis="Stipulated independent reviews, illustrative only",
                  projectionSha256=wire.sha([VERSION,terms,received]), limits=LIMIT, permissions=dict(NO_RIGHT))
    return wire.clean(dict(result, digest=wire.sha(result)))
