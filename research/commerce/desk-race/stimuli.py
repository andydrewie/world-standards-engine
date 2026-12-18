"""Synthetic stimuli only. No decisions are obtained from the fixture builders."""
from copy import deepcopy
from hashlib import sha256
import json

from wse.commerce.allocations import example
from wse.commerce.examples import document

SEED = example("alone")


def stamp(obj):
    s = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return sha256(s.encode()).hexdigest()


def seal(key, data):
    return dict(key=key, packet=data, receipt={"version": "holder-receipt/1", "digest": stamp(data)})


def order(letter, units, start=None, *, issue=None, uses=None):
    """Full order. A unique interval unless explicitly tested."""
    if start is None:
        start = 40000 + (ord(letter[0]) - 65)*1000
    r = deepcopy(SEED["orders"][0])
    p = r["proposal"]
    for k, prefix in (("id", "CAS"), ("order", "PO"), ("invoice", "BIL"), ("shipment", "MOV"), ("lot", "LOT")):
        p[k] = prefix + "-" + (uses or {}).get(k, letter)
    p.update(quantity=units, amountMinor=units * 500_000)
    if issue == "prior":
        p["shipment"] = "MOVE-17"
    if issue == "scope":
        p["site"] = "FAB-2"
    if issue == "refused":
        r["regulatory"]["licenseDenied"] = True
    if issue == "short":
        r["regulatory"]["licenseThrough"] = "2026-12-14"
    r["terms"].update(asset=p["invoice"], faceMinor=p["amountMinor"])
    c = r["custody"]
    c.update(serialFirst=start, serialLast=start + units - 1)
    for event in c["events"]:
        event.update(lot=p["lot"], quantity=units, serialFirst=start, serialLast=start + units - 1,
                     seal="PIN-" + letter)
    if issue == "seal":
        c["events"][-1]["seal"] = "PIN-broken"
    document(r)
    op = next(e for e in r["evidence"] if e["link"] == "end-use" and e["role"] == "verifier")
    if issue == "unheard":
        op["recordedOn"] = "2026-12-16"
    if issue == "private":
        op["access"] = "private"
    if issue == "expired":
        op["validThrough"] = "2026-12-14"
    if issue == "cutoff":
        op.update(validThrough="2026-12-15", recordedOn="2026-12-15")
    return r


def sheet(*lots, values=None, price="reviewed", measure="reviewed"):
    data = deepcopy(SEED)
    data.update(orders=list(lots), valuation=price, unitReview=measure)
    data["schedule"]["batch"] = [
        {"move": p["shipment"], "units": p["quantity"],
         "cents": p["amountMinor"] if values is None else values[i]}
        for i, p in enumerate(r["proposal"] for r in lots)]
    return data


def docket(bills, plan, *, room=(800, 400_000_000), internal=None, history=None, stale=False, payoff=None):
    """Waves are serialized. Within a wave all callers run in distinct OS processes."""
    manifest = []
    for key, packet in bills.items():
        s = packet["schedule"]
        s["limits"] = [dict(key=k, units=n+400, cents=c+200_000_000)
                       for k, (n, c) in (("grant", room), ("internal", internal or room)) if k == "grant" or internal]
        s["current"] = not stale
        if history in {"converted", "released", "returned"}:
            s["entries"] = example(history)["schedule"]["entries"]
        if history in {"copied", "conflict"}:
            s["entries"][0]["proof"] = history
        manifest.append(seal(key, packet))
    return dict(items=manifest, plan=[wave.split() for wave in plan], payoff=payoff)


def listing():
    def contest(waves):
        return docket({"stock":sheet(order("A",800)), "sample":sheet(order("B",1)),
                       "series":sheet(order("C",799))}, waves,
                      payoff={"stock":600, "sample":450, "series":900})

    yield "large-first", contest(["stock", "sample", "series", "stock"])
    yield "sample-first", contest(["sample", "stock", "series", "sample", "stock"])
    yield "contested", contest(["stock sample", "series", "sample stock"])
    yield "retry-storm", contest(["stock sample sample series stock", "series"])
    yield "both-exact", docket({
        "A":sheet(order("A",277,5000), values=[99_000_013]),
        "B":sheet(order("B",523,5277), values=[300_999_987])}, ["B A A", "A B"])
    yield "unit-only", docket({
        "near":sheet(order("A",791),values=[221_000_000]),
        "ten":sheet(order("B",10),values=[179_000_000]),
        "nine":sheet(order("C",9),values=[179_000_000])}, ["near","ten","nine"])
    yield "cent-only", docket({
        "A":sheet(order("A",320),values=[119_999_983]),
        "high":sheet(order("B",480),values=[280_000_018]),
        "fit":sheet(order("C",480),values=[280_000_017])}, ["A","high","fit"])
    yield "internal-money", docket({
        "A":sheet(order("A",501)), "B":sheet(order("B",299)),
        "C":sheet(order("C",299),values=[149_499_999])}, ["A","B","C"],
        internal=(1100,399_999_999))
    yield "internal-units", docket({
        "Q":sheet(order("Q",3), measure="unknown"), "full":sheet(order("B",4)),
        "tail":sheet(order("C",1)), "unknown":sheet(order("D",1), price="invoice-only")},
        ["Q","full","unknown","tail"], internal=(4,500_000_000))
    yield "none-left", docket({"A":sheet(order("A",1))},["A","A"],room=(0,0))
    # Distinct legal identifiers except for one independent column in each collision.
    for field in ("id", "order", "shipment", "invoice"):
        yield "repeat-"+field, docket({
            "base":sheet(order("A",7)),
            "alias":sheet(order("B",6,uses={field:"A"})),
            "retry":sheet(order("B",6))},["base","alias","retry","alias"])
    yield "endpoint", docket({
        "first":sheet(order("A",11,1000)), "touch":sheet(order("B",3,1010)),
        "inside":sheet(order("C",4,1004)), "before":sheet(order("D",1,999)),
        "after":sheet(order("E",3,1011))}, ["first", "touch inside", "before after"])
    yield "enclosing", docket({
        "small":sheet(order("F",1,24000)), "large":sheet(order("G",40,23981)),
        "fresh":sheet(order("G",40,24001))}, ["small","large","fresh"])
    yield "simultaneous-overlap", docket({
        "first":sheet(order("A",3,60000)), "last":sheet(order("B",5,60002))},
        ["first last","first last"])
    yield "invoice-in-batch", docket({
        "paired":sheet(order("H",2), order("I",3,uses={"invoice":"H"})),
        "released":sheet(order("H",2),order("I",3))}, ["paired","released"])
    yield "batch-last-repeats", docket({
        "prior":sheet(order("C",1)),
        "joined":sheet(order("A",1),order("B",1),order("D",1,uses={"order":"C"})),
        "repair":sheet(order("A",1),order("B",1),order("D",1))},
        ["prior","joined","repair"], room=(5,3_000_000))
    yield "batch-last-ineligible", docket({
        "denied":sheet(order("I",3), order("J",2), order("K",7,issue="refused")),
        "short":sheet(order("I",3), order("J",2), order("K",7,issue="short")),
        "question":sheet(order("I",3), order("J",2), order("K",7,issue="private")),
        "exact":sheet(order("I",3), order("J",2), order("K",7,issue="cutoff"))},
        ["denied","short","question","exact"],room=(12,6_000_000))
    yield "material", docket({
        "wrong-site":sheet(order("B",1), order("C",1,issue="scope")),
        "broken":sheet(order("W",1,issue="seal")),
        "prior-move":sheet(order("R",1,issue="prior")),
        "good":sheet(order("B",1),order("C",1))},["wrong-site","broken","prior-move","good"])
    yield "temporal", docket({
        "future":sheet(order("X",1,issue="unheard")),
        "past":sheet(order("X",1,issue="expired")),
        "today":sheet(order("X",1,issue="cutoff"))},["future","past","today","past"])
    yield "book-stale", docket({"A":sheet(order("A",3))},["A"],stale=True)
    for mode in ("copied", "conflict", "converted", "released", "returned"):
        yield "books-"+mode, docket({"A":sheet(order("A",800)), "B":sheet(order("B",1))},
                                     ["A","B"],history=mode)
    yield "ninth", docket({c:sheet(order(c,1)) for c in "ABCDEFGHI"}, list("ABCDEFGHI"),room=(9,4_500_000))
    yield "two-complete", docket({"pair":sheet(order("C",11,500),order("D",13,511)),
                                   "touch":sheet(order("F",1,523)),
                                   "solo":sheet(order("G",1,524))},["pair","touch","solo"])
    yield "eight-at-once", docket({"octet":sheet(*[order(c,100) for c in "ABCDEFGH"]),
                                    "extra":sheet(order("J",1))},["octet","extra"])
    yield "rekey", docket({"first":sheet(order("Q",2)), "newkey":sheet(order("Q",2))},
                           ["first","newkey","first"])


def defects():
    """Each bad creation has an independently resealed second input unless testing its seal."""
    base = seal("ok", sheet(order("X", 1)))
    alt = seal("next", sheet(order("Y", 2)))
    yield "no-item", []
    yield "over-limit", [seal("K"+str(k),sheet(order("A",1))) for k in range(25)]
    yield "duplicate-key", [base, dict(alt, key="ok")]
    yield "bad-key", [dict(base,key="A B")]
    yield "false-receipt", [base, dict(alt,receipt=base["receipt"])]
    for field in ("holder","examiner","receipt","line","units","entries","asOf","empty","future","boolean"):
        packet = deepcopy(alt["packet"])
        s = packet["schedule"]
        if field in ("holder","examiner","receipt"):
            packet[field] += "-other"
        elif field == "line":
            packet["line"]["site"] = "FAB-B"
        elif field == "units":
            s["limits"][0]["units"] += 1
        elif field == "entries":
            s["entries"][0]["cents"] += 1
        elif field == "asOf":
            s["asOf"] = "2026-12-14"
            packet["orders"][0].update(asOf=s["asOf"],actionDate=s["asOf"])
        elif field == "empty":
            packet["orders"].clear()
        elif field == "future":
            s["entries"][0]["known"] = "2026-12-16"
        elif field == "boolean":
            s["batch"][0]["units"] = True
        yield field, [base, seal("next",packet)]
