"""Private synthetic acceptance files and manual route key, prepared without the candidate.

One immutable reference proposal, with new observations for the internal review.
R = human review. Q = seek evidence. H = hold. X = reject malformed input.
Only Test.file goes to a procedure. Case IDs, reasons and keys stay with the grader.
"""
from copy import deepcopy
from dataclasses import dataclass
from functools import lru_cache

from wse.commerce.library import case
from wse.commerce.wire import sha

# role, initial entity, alternative entity, judgment if the alternative is the only row
PLAN = (
    ("sale.buyer", "reseller", "buyer", "H"),
    ("invoice.billTo", "buyer", "reseller", "R"),
    ("cash.remitter", "reseller", "bank", "H"),
    ("move.consignee", "reseller", "customer", "H"),
    ("move.deliverTo", "operator", "customer", "R"),
    ("work.processor", "backup", "maker", "R"),
    ("title.owner", "maker", "affiliate", "H"),
    ("site.operator", "operator", "customer", "H"),
    ("account.user", "customer", "owner", "H"),
    ("benefit.recipient", "owner", "customer", "R"),
)
SLOTS = tuple(p[0] for p in PLAN)
RECEIVED, EXAMINED, ACTION, NEXT = (f"2026-12-{n}" for n in range(13, 17))


@dataclass
class Test:
    group: str
    name: str
    file: dict
    route: str
    reason: str
    asks: tuple = ()
    holds: tuple = ()
    merchant: str = "R"
    # Both sides of a disagreement must remain identifiable. Checks are by slot index and IDs.
    trace: tuple = ()

    def key(self):
        if self.route == "X":
            return "X"
        slots = ["R"] * len(PLAN)
        for i in self.asks:
            slots[i] = "Q"
        for i in self.holds:
            slots[i] = "H"
        return self.route + self.merchant + "".join(slots)


@lru_cache(maxsize=1)
def seed():
    x = case("export")
    assert sha(x) == "56587f1f8641138d70581a9175c7700968f3abdf668e74f9703490b94c6a61c0"
    return x


def row(x, i, who, site, origin, **extra):
    org = next((e for e in x["merchant"]["entities"] if e["id"] == who), None)
    data = {"id": f"f{len(x['fields'])}", "field": SLOTS[i], "known": RECEIVED,
            "from": RECEIVED, "through": NEXT, "scope": sha(x["merchant"]["proposal"]),
            "origin": origin, "party": who, "identity": sha(org) if org else None,
            "site": site}
    data.update(extra)
    x["fields"].append(data)
    return data


def opinion(x, f, result="clear", **extra):
    data = {"id": f"r{len(x['reviews'])}", "target": f["id"], "binding": sha(f),
            "known": EXAMINED, "from": RECEIVED, "through": NEXT, "origin": "audit",
            "reviewer": "desk-A", "result": result}
    data.update(extra)
    x["reviews"].append(data)
    return data


def complete(n, merchant=None):
    x = {"version": "role-file/1", "merchant": deepcopy(seed() if merchant is None else merchant),
         "fields": [], "reviews": []}
    for i, (_, who, _, _) in enumerate(PLAN):
        f = row(x, i, who, f"node-{n}-{i}", f"feed-{i}")
        opinion(x, f)
    return x


def edit(x, i, **change):
    f = x["fields"][i]
    f.update(change)
    x["reviews"][i]["binding"] = sha(f)
    return f


def without(x, i):
    x["fields"].pop(i)
    x["reviews"].pop(i)
    return x


def matched():
    """Ten whole-file contrasts. Within one group all off-target bytes are fixed."""
    for i, (role, who, other, alternative) in enumerate(PLAN):
        def test(name, x, route, why, trace=()):
            return Test(role, name, x, route, why, (i,) if route == "Q" else (),
                        (i,) if route == "H" else (), trace=trace)

        ref = complete(i)
        src = ref["fields"][i]
        pair = (i, src["id"], "f10")
        opposition = (i, f"r{i}", "r10")
        yield test("withheld", without(deepcopy(ref), i), "Q", "No accessible row for this role.")
        yield test("filed", ref, "R", "Independent grant for each exact party, role and site.")
        x = deepcopy(ref)
        edit(x, i, party=other, identity=next(sha(e) for e in seed()["entities"] if e["id"] == other))
        why = "Resolved contradiction to proposal." if alternative == "H" else "A separate role may differ."
        yield test("substitute", x, alternative, why)
        x = deepcopy(ref)
        edit(x, i, party=None, identity=None)
        yield test("free-text", x, "Q", "No structured identity even though a clear review is filed.")
        x = deepcopy(ref)
        x["reviews"][i]["origin"] = src["origin"]
        yield test("copied", x, "Q", "Only favorable check shares the field origin.")
        x = deepcopy(ref)
        opinion(x, src, "question", reviewer="desk-B", origin="credit")
        yield test("question", x, "Q", "Inquiry and favorable check coexist.", (opposition,))
        x = deepcopy(ref)
        opinion(x, src, "stop", binding=sha(dict(src, through=ACTION)), reviewer="desk-B")
        yield test("stale", x, "Q", "Adverse review binds to an earlier date range.")
        x = deepcopy(ref)
        opinion(x, src, "stop", origin=src["origin"], reviewer="desk-B")
        yield test("stop", x, "H", "Bound current objection even from the originating feed.", (opposition,))
        x = deepcopy(ref)
        row(x, i, who, src["site"], "dispatch")
        yield test("unchecked", deepcopy(x), "Q", "The second line lacks a review of its own.")
        opinion(x, x["fields"][-1])
        yield test("corroborated", x, "R", "Two current lines agree, with a review for each.")
        x = deepcopy(ref)
        opinion(x, row(x, i, who, "other-node", "dispatch"))
        yield test("two-sites", x, "H", "Two sites for the same party in a single-site file.", (pair,))
        x = deepcopy(ref)
        opinion(x, row(x, i, other, src["site"], "dispatch"))
        yield test("two-parties", x, "H", "Two resolved parties for one role at the same site.", (pair,))


def timing():
    # Move only the cutoff. The intended action stays on the 15th.
    file = complete(10)
    file["merchant"]["asOf"] = EXAMINED
    i = 4
    exact = {"from": ACTION, "through": ACTION, "known": EXAMINED}
    f = edit(file, i, **exact)
    file["reviews"][i].update(exact)
    yield Test("dates", "one-day", file, "R", "Same-day receipt and review for the action day only.")
    for name, route, patch in (
        ("late", "R", {"known": ACTION}),
        ("expired", "R", {"through": EXAMINED}),
        ("premature", "R", {"from": NEXT}),
        ("too-early", "Q", {"known": RECEIVED}),
        ("within", "H", exact),
    ):
        x = deepcopy(file)
        opinion(x, f, "stop", origin="credit", reviewer="desk-C", **patch)
        yield Test("dates", name, x, route, "Only a current, knowable, correctly timed stop applies.",
                   (i,) if route == "Q" else (), (i,) if route == "H" else (),
                   trace=((i, "r4", "r10"),) if route == "H" else ())
        if name == "late":
            later = deepcopy(x)
            later["merchant"]["asOf"] = ACTION
            yield Test("dates", "learned", later, "H", "Same objection is now in the file.",
                       holds=(i,), trace=((i, "r4", "r10"),))
    for name, patch in (("old", {"through": EXAMINED}), ("future", {"from": NEXT}),
                        ("unseen", {"known": ACTION})):
        x = deepcopy(file)
        f2 = row(x, i, "buyer", "node-X", "freight", **patch)
        yield Test("dates", name, deepcopy(x), "R", "Inactive or later row cannot displace an active row.")
        opinion(x, f2, "stop", reviewer="desk-B")
        yield Test("dates", name + "-review", x, "Q", "Current objection to a row absent at cutoff.", (i,))
    for name, patch in (("gap", {"from": RECEIVED, "through": EXAMINED}), ("unsigned", {"known": ACTION})):
        x = deepcopy(file)
        x["reviews"][i].update(patch)
        yield Test("dates", name, x, "Q", "The only favorable review is unavailable for this action.", (i,))


def bindings():
    i = 8
    for name, change in (
        ("prior-proposal", {"scope": sha(dict(seed()["proposal"], revision=2))}),
        ("similar-party", {"identity": sha(seed()["entities"][4])}),
        ("unresolved", {"identity": None, "party": None}),
    ):
        x = complete(11)
        f = row(x, i, "owner", x["fields"][i]["site"], "account", **change)
        opinion(x, f)
        yield Test("bindings", name, x, "Q", "The second party or scope is unresolved, despite an active line.", (i,))
    x = complete(11)
    f = edit(x, i, identity=None, party=None)
    x["reviews"][i].update(result="stop", origin=f["origin"])
    yield Test("bindings", "unnamed-stop", x, "H", "A bound stop needs neither a resolved party nor a grant.", holds=(i,))
    x = complete(11)
    edit(x, i, identity=sha(dict(seed()["entities"][4], label="Old label")))
    yield Test("bindings", "renamed", x, "Q", "The entity digest covers its exact dictionary.", (i,))
    x = complete(11)
    x["reviews"][i]["binding"] = sha(x["fields"][9])
    yield Test("bindings", "wrong-role", x, "Q", "One approval cannot be transferred to another role.", (i,))
    x = complete(11)
    extra = row(x, 5, "maker", "node-X", "local")
    yield Test("bindings", "split-no-check", x, "H", "The resolved second party conflicts even before review.",
               holds=(5,), trace=((5, "f5", extra["id"]),))
    x = complete(11)
    edit(x, 6, party="affiliate", identity=sha(seed()["entities"][1]))
    x["reviews"].pop(6)
    yield Test("bindings", "same-group", x, "H", "An affiliate cannot replace the named title owner.", holds=(6,))
    m = deepcopy(seed())
    m["proposal"]["roles"]["payer"] = None
    yield Test("bindings", "no-payer", complete(11, m), "Q", "An absent proposal role leaves the comparison open.",
               (2,), merchant="Q")


def merge():
    for label, base, join in (("base", "R", "RQH"), ("private", "Q", "QQH"), ("opposed", "H", "HHH")):
        m = deepcopy(seed())
        witness = next(e for e in m["evidence"] if e["link"] == "screening" and e["role"] == "verifier")
        if label == "private":
            witness["access"] = "private"
        if label == "opposed":
            witness["value"] = False
        for j, tag in enumerate(("clear", "question", "stop")):
            x = complete(12, m)
            if j:
                opinion(x, x["fields"][9], tag, origin="credit", reviewer="desk-B")
            yield Test("composition", label + "-" + tag, x, join[j],
                       "Separate merchant screening and beneficiary instruction. Preserve the stricter route.",
                       (9,) if j == 1 else (), (9,) if j == 2 else (), merchant=base,
                       trace=((9, "r9", "r10"),) if j else ())


def interactions():
    x = complete(13)
    edit(x, 1, identity=None, party=None)
    x["reviews"][5]["origin"] = x["fields"][5]["origin"]
    opinion(x, x["fields"][9], "stop", origin="credit", reviewer="desk-C")
    opinion(x, x["fields"][9], "question", origin="audit", reviewer="desk-B")
    opinion(x, row(x, 2, "bank", "node-extra", "cash"))
    for seq in ("original", "reverse"):
        y = deepcopy(x)
        if seq == "reverse":
            y["fields"].reverse()
            y["reviews"].reverse()
        yield Test("interactions", seq, y, "H", "Two separate stops dominate gaps in other roles.",
                   (1, 5), (2, 9), trace=((2, "f2", "f10"), (9, "r9", "r10", "r11")))
    x = complete(13)
    for i in (0, 1, 2, 3, 4, 5, 9):
        edit(x, i, site="common", party="reseller", identity=sha(seed()["entities"][3]), origin="common")
    yield Test("interactions", "shared", deepcopy(x), "R", "One entity, site and feed may support multiple reviewed roles.")
    x["reviews"][1]["binding"] = x["reviews"][0]["binding"]
    yield Test("interactions", "borrowed", x, "Q", "The buyer review cannot fill the invoice role.", (1,))
    x = complete(13)
    x["reviews"] = []
    yield Test("interactions", "no-opinions", deepcopy(x), "Q", "No corroboration.", tuple(range(10)))
    x["fields"] = []
    yield Test("interactions", "empty", x, "Q", "No roles reported.", tuple(range(10)))
    yield Test("interactions", "capacity", full(), "R", "At both inclusive row limits every line has independent support.")


def full():
    x = complete(14)
    for i in range(90):
        f = x["fields"][i % 10]
        opinion(x, row(x, i % 10, f["party"], f["site"], f"backup-{i}"))
    for f in x["fields"]:
        opinion(x, f, origin=f["origin"])
    return x


def hidden():
    # Neither unreported event is a procedure input. Deduplicate the file for scored denominators.
    x = complete(15)
    for world in ("delivery-unchanged", "undisclosed-physical-redirection"):
        yield Test("unobservable", world, deepcopy(x), "R", "No admitted evidence distinguishes the alternatives.")


def malformed():
    for group, index, edits in (
        ("schema", None, [("version", "role-file/2"), ("customer", "extra"), ("reviews", None), ("fields", {})]),
        ("field", "fields", [("field", "benefit.owner"), ("party", "unknown"), ("scope", "broken"),
                            ("known", "2026-02-29"), ("from", NEXT + "T00:00"), ("through", "2026-12-01"),
                            ("identity", None), ("party", None), ("id", "f1"), ("site", 42), ("origin", "a b"),
                            ("extra", "unexpected"), ("identity", 0), ("field", [])]),
        ("opinion", "reviews", [("result", "accept"), ("target", "no-field"), ("target", []), ("binding", "abc"),
                                ("id", "r1"), ("known", "15-12-2026"), ("through", "2026-12-01"),
                                ("reviewer", "a"*97), ("origin", None), ("extra", True), ("result", {})]),
        ("merchant", "merchant", [("action", "advance"), ("policyId", "merchant/1")]),
    ):
        for n, (key, value) in enumerate(edits):
            x = complete(16)
            node = x if index is None else x[index] if index == "merchant" else x[index][0]
            node[key] = value
            yield Test("invalid-" + group, f"{key}-{n}", x, "X", "Malformed or unexpected " + key + ".")
    for table in ("fields", "reviews"):
        x = full()
        x[table].append(dict(x[table][0], id="extra"))
        yield Test("invalid-schema", table + "-cap", x, "X", "One row past the permitted size.")
        x = complete(16)
        del x[table][0]["through"]
        yield Test("invalid-schema", table + "-missing", x, "X", "Missing date key.")


def suite():
    for generate in (matched, timing, bindings, merge, interactions, hidden, malformed):
        yield from generate()

