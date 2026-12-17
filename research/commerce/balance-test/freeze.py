"""Generate the blind casebook to stdout. Python 3.11+, no file or network reads."""
from copy import deepcopy
from datetime import date
import json
import re

H = "hold-proposal"
Q = "seek-evidence"
R = "human-review"
OPEN = "2026-04-01"
CLOSE = "2026-06-30"
NOW = "2026-06-29"


def jday(day):
    return f"2026-06-{day:02d}"


def entry(n, kind, units, cents, *, move="old", proof="independent", day=None, known=None):
    d = jday(day or n)
    return dict(id=f"r{n}", move=move, kind=kind, units=units, cents=cents, day=d,
                proof=proof, known=jday(known) if known else d)


def data(asks, history=(), *, on=NOW, current=True, complete=True,
         caps=((13, 150001), (11, 170000))):
    return dict(asOf=on, effective=OPEN, through=CLOSE, current=current, complete=complete,
                limits=[dict(key=f"L{i}", units=u, cents=c) for i, (u, c) in enumerate(caps, 1)],
                entries=list(history),
                batch=[dict(move=f"new{i}", units=u, cents=c) for i, (u, c) in enumerate(asks, 1)])


def pair_sum(rows):
    return tuple(sum(r[key] for r in rows) for key in ("units", "cents"))


def validate(d):
    when = date.fromisoformat
    assert when(d["effective"]) <= when(d["through"])
    assert type(d["current"]) is type(d["complete"]) is bool
    assert 1 <= len(d["limits"]) <= 4 and len(d["entries"]) <= 128 and 1 <= len(d["batch"]) <= 16
    for group, attr in (("limits", "key"), ("entries", "id"), ("batch", "move")):
        rows = d[group]
        assert len({r[attr] for r in rows}) == len(rows)
        for r in rows:
            for k in ("units", "cents"):
                assert type(r[k]) is int and 0 < r[k] <= 10**12
            for k in ("move", attr):
                if k in r:
                    assert re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9._-]{0,47}", r[k])
            if group == "entries":
                assert when(r["day"]) <= when(r["known"]) <= when(d["asOf"])
                assert r["kind"] in ("reserve", "ship", "cancel", "return")
                assert r["proof"] in ("independent", "copied", "withheld", "conflict")
    assert {r["move"] for r in d["entries"]}.isdisjoint({r["move"] for r in d["batch"]})


cases = []


def add(decision, rationale, d, historical=(0, 0), broken=False):
    # The memo supplies manually reconciled totals, never a transition engine.
    # Where the lifecycle is broken, the amount is deliberately undefined.
    validate(d)
    if broken:
        historical = None
    n = len(cases) + 1
    requested = pair_sum(d["batch"])
    caps = tuple(min(r[k] for r in d["limits"]) for k in ("units", "cents"))
    expired = not d["effective"] <= d["asOf"] <= d["through"]
    conflict = any(e["proof"] == "conflict" for e in d["entries"])
    incomplete = (not d["current"] or not d["complete"]
                  or any(e["proof"] in ("withheld", "copied") for e in d["entries"]))
    stop = expired or conflict or broken
    fallback = Q if incomplete else R
    # Baseline 1 checks the single file and common non-arithmetic gates.
    isolated = H if stop or any(r["units"] > caps[0] or r["cents"] > caps[1]
                                for r in d["batch"]) else fallback
    # Baseline 2 checks each file net of prior use, blind to other new requests.
    separate = H
    balance = after = excess = None
    if historical is not None:
        balance = [c - h for c, h in zip(caps, historical)]
        after = [b - a for b, a in zip(balance, requested)]
        excess = [max(0, -x) for x in after]
        if not stop and all(r["units"] <= balance[0] and r["cents"] <= balance[1] for r in d["batch"]):
            separate = fallback
    # A maintained worksheet checks aggregate submissions, one line, no priority.
    maintained = H if stop or any(excess) else fallback
    assert maintained == decision, (n, rationale, decision, maintained)
    cases.append(dict(id=f"B{n:02d}", data=d, handoff=decision, reason=rationale,
                      worksheet=dict(prior=historical, request=requested, ceiling=caps,
                                     available=balance, signedAfter=after, excess=excess,
                                     isolated=isolated, separate=separate, maintained=maintained)))


# Individually eligible controls, binding dimensions and changes to one instrument term.
add(R, "Both dimensions slack", data([(8, 100000)]))
add(R, "Undertaking units equal, dollars slack", data([(11, 110000)]))
add(R, "Instrument cents equal, units slack", data([(1, 150001)]))
add(H, "Only the tighter undertaking cuts off one unit", data([(12, 120000)]))
add(R, "Only the undertaking quantity changes by one", data([(12, 120000)], caps=((13, 150001), (12, 170000))))
add(H, "Only the first ceiling cuts off one cent", data([(1, 150002)]))
add(R, "Only the first dollar ceiling changes by one cent", data([(1, 150002)], caps=((13, 150002), (11, 170000))))
add(H, "Both tight dimensions exceeded", data([(14, 154000)]))

# Simultaneous submissions. Do not select a winner.
pair = [(6, 72000), (6, 78000)]
three = [(3, 45000), (7, 98000), (1, 7002)]
add(R, "First submitted alone", data(pair[:1]))
add(R, "Second submitted alone", data(pair[1:]))
add(H, "Together one unit over while cents fit", data(pair))
add(H, "Permutation of the same pressure, no priority", dict(data(pair), batch=data(pair)["batch"][::-1]))
add(H, "Any two fit, all three breach cents by one", data(three))
add(R, "Joint equality when the final line costs one cent less", data(three[:2] + [(1, 7001)]))
add(R, "Limits three and four bind on different dimensions", data([(10, 125000), (1, 25001)],
    caps=((14, 170000), (13, 180000), (11, 160000), (12, 150001))))

# Whole histories, with terminal positions computed by hand.
s = entry(2, "ship", 5, 50000)
ret = entry(6, "return", 2, 20000)
add(R, "Prior shipment leaves exactly six units and 100001 cents",
    data([(5, 75000), (1, 25001)], [s]), (5, 50000))
add(H, "Prior use plus both requests breach one cent, each works by itself",
    data([(5, 75000), (1, 25002)], [s]), (5, 50000))
add(H, "A return of two units does not reopen even one unit", data([(7, 70000)], [s, ret]), (5, 50000))
add(R, "Return present but no capacity relies on it", data([(6, 60000)], [s, ret]), (5, 50000))

r = entry(1, "reserve", 8, 96000)
s3 = entry(2, "ship", 3, 36000)
s2 = entry(3, "ship", 2, 24000)
c3 = entry(4, "cancel", 3, 36000)
split = [r, s3, s2]
add(R, "Five used and three still reserved count eight, never thirteen",
    data([(3, 54000)], split), (8, 96000))
add(H, "Dropping the three-unit remainder would make an unsafe pass", data([(4, 48000)], split), (8, 96000))
add(R, "Release only three open units, keep both shipments", data([(6, 90000)], split + [c3]), (5, 60000))
add(R, "Event dates outrank input ordering", data([(6, 90000)], [c3, s2, r, s3]), (5, 60000))
add(H, "The returned part of a split shipment remains consumed",
    data([(7, 84000)], split + [c3, entry(6, "return", 2, 24000)]), (5, 60000))
add(R, "One actual shipment replaces the entire reservation",
    data([(3, 54000)], [r, entry(4, "ship", 8, 96000)]), (8, 96000))
add(R, "Both historical allocations fit with exact residual cents", data([(1, 30001)],
    [r, entry(2, "reserve", 2, 24000, move="old2")]), (10, 120000))

# Same-day records use array order. A complete yet broken history cannot support review.
same_day = [dict(row, day=jday(5), known=jday(5)) for row in [r, s3, s2, c3]]
add(R, "Same-day ordering supports both partial uses then exact release",
    data([(6, 90000)], same_day), (5, 60000))
add(H, "Cancellation in front of the last shipment cannot match the open quantity",
    data([(1, 10000)], same_day[:2] + same_day[2:][::-1]), broken=True)
add(H, "Release must match the entire open remainder even at a correct rate",
    data([(1, 10000)], split + [entry(4, "cancel", 2, 24000)]), broken=True)
add(H, "Matching units alone cannot release an extra cent",
    data([(1, 10000)], [r, entry(2, "cancel", 8, 96001)]), broken=True)
add(H, "Second unreserved shipment cannot reuse a completed movement",
    data([(1, 10000)], [s, entry(3, "ship", 1, 10000)]), broken=True)
add(H, "Reusing a canceled movement fails even with spare room", data([(1, 10000)],
    [r, entry(2, "cancel", 8, 96000), entry(3, "reserve", 1, 12000)]), broken=True)

# Date, evidence and precedence pairs.
late = entry(3, "cancel", 8, 96000, known=7)
add(H, "Cancellation not yet known, reservation still binds", data([(4, 48000)], [r], on=jday(6)), (8, 96000))
add(R, "Earlier cancellation known today and independently confirmed",
    data([(4, 48000)], [r, late], on=jday(7)))
add(H, "A copy cannot relax an existing mandatory hold",
    data([(4, 48000)], [r, dict(late, proof="copied")], on=jday(7)), (8, 96000))
add(Q, "A copy still requires evidence when the request independently fits",
    data([(3, 54000)], [r, dict(late, proof="copied")], on=jday(7)), (8, 96000))
add(Q, "Unknown historical use alone cannot establish a breach",
    data([(4, 48000)], [dict(r, proof="withheld")]))
add(H, "Conflict alone stops", data([(1, 10000)], [dict(r, proof="conflict")]))
add(Q, "Empty but stale register", data([(1, 10000)], current=False))
add(Q, "Current register lacks completeness attestation", data([(1, 10000)], complete=False))
add(H, "Stale and incomplete cannot mask an independent breach",
    data([(4, 48000)], [r], current=False, complete=False), (8, 96000))
add(H, "Not yet effective", data([(1, 10000)], on="2026-03-31"))
add(R, "First covered date", data([(1, 10000)], on=OPEN))
add(R, "Last covered date", data([(1, 10000)], on=CLOSE))
add(H, "One day past expiry", data([(1, 10000)], on="2026-07-01"))

# No algorithm can tell B01 with an omitted event apart from B01 when truly empty.
add(H, "Same as B01 with independently received omitted use", data([(8, 100000)],
    [entry(2, "ship", 4, 48000)]), (4, 48000))
add(Q, "Same as B01 with a copy of the alleged extra use", data([(8, 100000)],
    [entry(2, "ship", 4, 48000, proof="copied")]))
add(R, "128 distinct prior moves and 16 new proposals at equality",
    data([(1, 1)] * 16, [entry(i, "ship", 1, 9999, move=f"prior{i}", day=2)
                         for i in range(1, 129)], caps=((144, 1279888),)), (128, 1279872))

# Price tests at the range boundary. Keep integer cross-products exact.
near = 400000000000
high = ((10**12, 10**12),)
p1 = data([(10**12 - near - 2, 10**12 - near)],
          [entry(1, "reserve", near + 2, near), entry(2, "ship", near // 2 + 1, near // 2)], caps=high)
p2 = data([(1, 1)],
          [entry(1, "reserve", near + 1, near), entry(2, "ship", near, near - 1)], caps=high)
assert (near + 1) * (near - 1) - near**2 == -1
assert near / (near + 1) == (near - 1) / near

add(R, "Large integer unit price equality, no float calculation needed",
    data([(100000000000, 200000000000)], [entry(1, "reserve", near, near*2),
         entry(2, "ship", near-1, 2*(near-1))], caps=high), (near, near*2))
add(H, "One-cent drift within a large reservation", data([(1, 1)],
    [entry(1, "reserve", near, 2*near), entry(2, "ship", near-1, 2*near-1)], caps=high), broken=True)

extensions = [
    ("X01", "Is a fractional cent average allowed for an exact proportional partial use?", R, p1),
    ("X02", "If allowed, a cross-product difference of one rejects a rounded price tie", H, p2),
    ("X03", "Only the missing predecessor could explain this independently reported release",
     Q, data([(1, 12000)], [dict(r, proof="withheld"), late])),
    ("X04", "Return exceeds prior physical shipment but cannot affect capacity",
     H, data([(1, 12000)], [s, entry(3, "return", 6, 60000)])),
    ("X05", "Event within the same line but before the effective window",
     H, data([(1, 12000)], [dict(s, day="2026-03-31")])),
]
for _, _, _, d in extensions:
    validate(d)


def malformed():
    base = data([(1, 12000)], [r])
    for key, description, field, bad in [
        ("M01", "Boolean count", ("batch", 0, "units"), True),
        ("M02", "Fractional cents", ("batch", 0, "cents"), 0.25),
        ("M03", "Impossible cutoff", ("asOf",), "2026-06-31"),
        ("M04", "Missing limits", ("limits",), []),
        ("M05", "Second occurrence of entry ID", ("entries",), [r, r]),
        ("M06", "Unsupported evidence tag", ("entries", 0, "proof"), "internal"),
        ("M07", "Known before event", ("entries", 0, "known"), "2026-05-31"),
        ("M08", "Cents above declared input bound", ("limits", 0, "cents"), 10**12 + 1),
    ]:
        item = deepcopy(base)
        target = item
        for path in field[:-1]:
            target = target[path]
        target[field[-1]] = bad
        try:
            validate(item)
        except (AssertionError, ValueError):
            yield dict(id=key, reason=description, data=item)
        else:
            raise RuntimeError(f"Invalid control accepted by generator {key}")


if __name__ == "__main__":
    assert len(cases) == 50
    assert len({json.dumps(item["data"], sort_keys=True) for item in cases}) == len(cases)
    print(json.dumps(dict(core=cases,
                          extensions=[dict(id=k, reason=t, leaning=out, data=d)
                                      for k, t, out, d in extensions],
                          malformed=list(malformed())),
                     sort_keys=True, separators=(",", ":")))
