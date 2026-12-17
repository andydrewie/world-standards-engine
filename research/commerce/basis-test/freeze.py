"""Independent input cases. Regenerate with python3 -B freeze.py.

Expected decisions are written directly. No product code is used.
Synthetic ticks are UTC minutes, values are USD cents except exportDollars.
"""
from copy import deepcopy
import json

H = "hold-proposal"
Q = "seek-evidence"
R = "human-review"


def stamp(day=15, hm="14:00"):
    return f"2026-12-{day:02d}T{hm}Z"


def history(i, move, kind, count, proof="independent"):
    day = f"2026-12-{i:02d}"
    return dict(id=f"row{i}", move=move, kind=kind, units=count, cents=count * 100000,
                day=day, known=day, proof=proof)


def part(label, n, *, day=15, hm="16:00", carrier="Sky", port="Delta"):
    return dict(move=label, units=n, drawCents=n*100000,
                carrier=carrier, port=port, depart=stamp(day, hm))


def group(label, legs, *, mode="air", due=stamp()):
    count = sum(p["units"] for p in legs)
    return dict(ref="source" + label, proof="independent", known=stamp(14, "11:30"),
                invoiceCents=104200*count, currency="USD", unit="device",
                goodsCents=100000*count, inlandCents=2500*count, overseasCents=1700*count,
                exportDollars=1025*count, licensedCents=100000*count,
                parts=legs, mode=mode, split=len(legs) > 1, due=due,
                receipt=dict(itn="echo" + label, accepted=stamp(hm="13:48"),
                             given=stamp(), known=stamp(hm="14:08"), proof="independent"))


def base(style="single"):
    if style == "single":
        groups = [group("A", [part("one", 10)])]
    elif style == "air":
        groups = [group("A", [part("one", 6), part("two", 4, day=22)])]
    elif style == "vessel":
        groups = [group("V", [part("one", 6, day=16, hm="20:00", carrier="Sea"),
                              part("two", 4, day=17, hm="20:00", carrier="Sea")], mode="vessel")]
    elif style == "distinct":
        groups = [group("A", [part("one", 6)]),
                  group("B", [part("two", 4, day=16, carrier="Wing")], due=stamp(16))]
    else:
        raise ValueError(style)
    requests = [dict(move=p["move"], units=p["units"], cents=p["drawCents"])
                for g in groups for p in g["parts"]]
    schedule = dict(asOf="2026-12-15", effective="2026-01-01", through="2026-12-31",
                    complete=True, current=True, limits=[dict(key="grant", units=100, cents=10000000)],
                    batch=requests, entries=[history(1, "previous", "ship", 90)])
    return dict(at=stamp(hm="14:20"), stage="dispatch", schedule=schedule, priorRefs=["previousRef"],
                groups=groups)


def edit(data, path, value):
    d = deepcopy(data)
    keys = path.split(".")
    target = d
    for key in keys[:-1]:
        target = target[int(key)] if type(target) is list else target[key]
    target[keys[-1]] = value
    return d


def source(data, key, value, position=0):
    return edit(data, f"groups.{position}.{key}", value)


cases = []
invalid = []
probes = []


def add(kind, why, d, outcome=None, pool=cases):
    prefix = "D" if pool is cases else "I" if pool is invalid else "P"
    assert d["at"][:10] == d["schedule"]["asOf"]
    if prefix == "D":
        assert outcome in (H, Q, R)
    item = dict(id=f"{prefix}{len(pool)+1:02d}", family=kind, reason=why,
                expected=outcome, data=deepcopy(d))
    pool.append(item)


single = base()
planning = source(single, "receipt", None)
planning.update(stage="plan", at=stamp(hm="13:00"))
add("phase", "Planning with independent monetary evidence before any filing", planning, R)
add("phase", "Same values, receipt provided at deadline and observed later", single, R)
add("field", "Invoice substituted for rounded export value", source(single, "exportDollars", 10420), H)
add("field", "Port export value put into part draw despite smaller license amount",
    source(single, "parts.0.drawCents", 1025000), H)
add("field", "Invoice omits included inland charges in this stipulated delivered sale",
    source(single, "invoiceCents", 1017000), H)

different = source(source(single, "licensedCents", 1050000), "parts.0.drawCents", 1050000)
different["schedule"]["batch"][0]["cents"] = 1050000
different["schedule"]["limits"][0]["cents"] = 10050000
add("capacity", "Distinct independently valued 10500 dollar draw at exact ceiling", different, R)
add("capacity", "Same draw one cent over. Charging the cheaper invoice would miss it",
    edit(different, "schedule.limits.0.cents", 10049999), H)

for extra, dollars, handoff, reason in [
    (24, 10250, R, "Sum at 49 cents retained below the midpoint"),
    (25, 10251, R, "Two sub-half-dollar components sum to 50 cents and round up once"),
    (25, 10250, H, "Rounding components separately loses the threshold dollar")]:
    d = deepcopy(single)
    g = d["groups"][0]
    g["inlandCents"] += 25
    g["goodsCents"] += extra
    g["invoiceCents"] += 25 + extra
    g["exportDollars"] = dollars
    add("rounding", reason, d, handoff)

air = base("air")
vessel = base("vessel")
distinct = base("distinct")
add("split", "One reviewed air split, two movements and one receipt, exactly 168 hours", air, R)
add("split", "One minute outside internal air interval", source(air, "parts.1.depart", stamp(22, "16:01")), H)
add("split", "Same six and four-unit group by vessel at exactly 24 hours", vessel, R)
add("split", "One minute outside internal vessel interval", source(vessel, "parts.1.depart", stamp(17, "20:01")), H)
add("split", "Different carrier on the second part in a purported single carrier split",
    source(air, "parts.1.carrier", "Wing"), H)
misassigned = source(source(air, "parts.0.drawCents", 600100), "parts.1.drawCents", 399900)
add("join", "Exact group totals mask opposing one-dollar errors on constituent moves", misassigned, H)
add("reference", "Two separate shipment groups, different days, references and confirmations", distinct, R)
add("reference", "Prior filer reference reused independently of ITN", source(single, "ref", "previousRef"), H)
add("reference", "New independent groups reuse a filer reference", source(distinct, "ref", "sourceA", 1), H)
add("reference", "Distinct current groups reuse a single confirmation alias",
    source(distinct, "receipt.itn", "echoA", 1), H)

add("evidence", "No source group despite an apparent arithmetic fit", edit(single, "groups", []), Q)
add("evidence", "Copied group is numerically exact but lacks independent support",
    source(single, "proof", "copied"), Q)
add("evidence", "USD and EUR records with no conversion evidence", source(distinct, "currency", "EUR", 1), Q)
add("evidence", "A carton record cannot be counted as devices without reconciliation",
    source(distinct, "unit", "carton", 1), Q)
add("evidence", "Dispatch lacks receipt even though the values agree", source(single, "receipt", None), Q)
add("evidence", "A copied acknowledgement is insufficient at dispatch",
    source(single, "receipt.proof", "copied"), Q)
delay = source(source(single, "receipt.given", stamp(hm="14:01")), "receipt.known", stamp(hm="14:21"))
add("clock", "No visible confirmation at cutoff, later adverse evidence is unavailable", delay, Q)
add("clock", "Same filing learned one minute later proves late delivery",
    edit(delay, "at", stamp(hm="14:21")), H)
add("clock", "Citation given before acceptance on a purportedly independent receipt",
    source(single, "receipt.given", stamp(hm="13:46")), H)
hidden = source(source(single, "known", stamp(hm="14:21")), "exportDollars", 10420)
add("clock", "Future source may not disclose its inconsistent export amount",
    edit(hidden, "groups.0.receipt", None), Q)
add("clock", "Same mismatch now known overrides missing receipt",
    edit(edit(hidden, "groups.0.receipt", None), "at", stamp(hm="14:21")), H)

release = deepcopy(distinct)
release["schedule"]["entries"] += [history(2, "booking", "reserve", 1), history(3, "booking", "cancel", 1)]
add("register", "Confirmed cancellation leaves room for both independent groups together", release, R)
pending = edit(release, "schedule.entries.2.proof", "copied")
add("register", "Copied cancellation cannot free a unit. Each group separately fits", pending, H)
add("register", "An independent capacity breach survives an unresolved source group",
    source(pending, "proof", "withheld", 1), H)
add("join", "Correct aggregate device count conceals reversed quantities",
    source(source(air, "parts.0.units", 4), "parts.1.units", 6), H)
add("join", "One new physical move is claimed by two groups using different filings",
    source(distinct, "parts.0.move", "one", 1), H)

# Input format failures. None can be a valid hold, question or referral.
for why, d in [
    ("Boolean amount", source(single, "invoiceCents", True)),
    ("Fractional dollar numeral in exportDollars", source(single, "exportDollars", 10250.5)),
    ("Impossible minute", source(single, "receipt.accepted", stamp(hm="13:60"))),
    ("Purported knowledge before a reported event", source(single, "receipt.known", stamp(hm="13:25"))),
    ("Unknown proof code", source(single, "proof", "trustMe")),
    ("Duplicate movement in the authoritative proposal batch", edit(distinct, "schedule.batch.1.move", "one")),
]:
    add("format", why, d, pool=invalid)

# Pre-specified sensitivity only, no credit in the main denominator.
add("privacy", "Future receipt with a different alias and timely event vs D27",
    source(source(delay, "receipt.itn", "futureOnly"), "receipt.given", stamp(hm="13:52")), Q, probes)
add("privacy", "Future source group with different reference and currency vs D30",
    source(source(source(hidden, "receipt", None), "currency", "EUR"), "ref", "deferred"), Q, probes)
chain = deepcopy(air)
chain["groups"][0]["parts"] = [part("one", 6), part("two", 2, day=22), part("three", 2, day=29)]
chain["schedule"]["batch"] = [dict(move=p["move"], units=p["units"], cents=p["drawCents"])
                                for p in chain["groups"][0]["parts"]]
add("split", "Pairwise intervals fit but first to last exceeds the single-group span", chain, H, probes)
reverse = source(air, "parts.1.depart", stamp(22, "16:01"))
reverse["groups"][0]["parts"].reverse()
add("split", "Overlong split entered in reverse sequence", reverse, H, probes)
add("source", "Planning without any source group, independently underspecified evidence",
    edit(planning, "groups", []), Q, probes)
conflicting = source(distinct, "proof", "conflict", 1)
add("source", "Affirmative conflict on one otherwise balanced source", conflicting, H, probes)


def prepare():
    assert len(cases) == 36 and len(invalid) == 6 and len(probes) == 6
    assert len({json.dumps(i["data"], sort_keys=True) for i in cases + probes + invalid}) == 48
    for item in cases + probes:
        d = item["data"]
        for g in d["groups"]:
            if g["receipt"]:
                ack = g["receipt"]
                assert max(ack["accepted"], ack["given"]) <= ack["known"]
            assert all(d["at"] < p["depart"] for p in g["parts"])
        assert all(r["day"] <= r["known"] <= d["schedule"]["asOf"] for r in d["schedule"]["entries"])
    return dict(core=cases, malformed=invalid, probes=probes)


if __name__ == "__main__":
    print(json.dumps(prepare(), sort_keys=True, separators=(",", ":")))
