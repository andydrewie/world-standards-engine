"""Synthetic, internal role and principal packets. No review engine in this module."""
import hashlib
import json

# The columns below follow the fixed business form. A letter names a column,
# the digit following it a record, e.g. F0 and F1 can both describe production.
COLUMNS = {
    "A": "sale.buyer", "B": "invoice.billTo", "C": "cash.remitter", "D": "move.consignee",
    "E": "move.deliverTo", "F": "work.processor", "G": "title.owner", "H": "site.operator",
    "I": "account.user", "J": "benefit.recipient",
}
ORDINARY = dict(zip(COLUMNS, "reseller clean reseller reseller clean clean maker operator customer clean".split()))
START, END, CUT, ACT = "2026-12-01", "2026-12-31", "2026-12-14", "2026-12-15"


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(encode(value)).hexdigest()


def ledger(shape, seed, stake):
    """Use immediate shares in basis points, never products through the chain."""
    blocked = [seed]
    interests = []

    def book(name, *investors):
        total = sum(x[1] for x in investors)
        if total < 10000:
            investors += (("outside", 10000-total),)
        interests.extend(dict(entity=name, owner=who, bps=size) for who, size in investors)

    if shape == "direct":
        book("customer", (seed, stake))
    elif shape in {"ladder", "short", "dual"}:
        blocked.append("second")
        book("mill", (seed, 2499), ("second", 2500 if shape == "short" else 2501))
        book("lab", ("mill", 2501), (seed, 2499))
        book("forge", ("lab", 5000))
        if shape == "dual":
            book("yard", ("second", 5001))
            book("customer", ("yard", 1), ("forge", stake))
        else:
            book("customer", ("forge", stake))
    elif shape in {"loop", "loop-short"}:
        size = 5000 if shape == "loop" else 4999
        book("mill", (seed, size), ("lab", 10000-size))
        book("lab", ("mill", 5000))
        book("customer", ("lab", stake))
    elif shape == "none":
        blocked = []
        book("customer", (seed, stake))
    else:
        raise ValueError(shape)
    return dict(target="customer", blocked=blocked, complete=True, stakes=interests)


def create(*, change=None, shape="direct", seed="flag", stake=100, partial=False,
           facts=None, gap="", jp=False, retro=False, remove="", side=None,
           tweak=None, review=None, principal=None, cross="", shuffle=False, malformed=None):
    from wse.commerce.examples import base, document  # pinned original fixture authoring only

    m = base("export")
    m["asOf"], m["actionDate"] = (ACT, CUT) if retro else (CUT, ACT)
    p, f = m["proposal"], m["regulatory"]
    p["use"] = "data-center"
    for alias in "flag second mill lab forge yard outside clean namesake Flag flag_".split():
        m["entities"].append(dict(id=alias, kind="organization", label="Synthetic " + alias,
                                  country="SG", group="G-" + alias))
    orgs = {row["id"]: row for row in m["entities"]}
    for alias in ("namesake", "Flag", "flag_"):
        orgs[alias].update(label=orgs["flag"]["label"], group=orgs["flag"]["group"])
    f.update(dataCenter=True, groupAccess=True, aggregateTPP=12_000_000,
             ownership=ledger(shape, seed, stake))
    if partial:
        f["ownership"]["complete"] = False
    if jp:
        p["route"]["destination"] = "JP"
        for org in orgs.values():
            if org["country"] == "SG":
                org["country"] = "JP"
        f.update(destination="JP", userHQ="JP", parentHQ="JP", consigneeHQ="JP", consigneeParentHQ="JP",
                 licenseMatches=False, licenseConditions=None, licenseFrom=None, licenseThrough=None)
    f.update(facts or {})
    if malformed == "duplicate-owner":
        f["ownership"]["blocked"].append(seed)
    if malformed == "over-issued":
        f["ownership"]["stakes"][0]["bps"] += 1
    document(m, issue=START)
    if gap:
        remove_evidence = set(gap.split())
        m["evidence"] = [r for r in m["evidence"] if not (
            r["role"] == "verifier" and r["link"] in remove_evidence)]
    rows = {k + "0": who for k, who in (ORDINARY | (change or {})).items() if k not in remove}
    rows.update(side or {})
    fields, opinions = [], []
    for rec, who in rows.items():
        col = rec[0]
        r = dict(id=rec, field=COLUMNS[col], scope=digest(p), origin="source-" + rec, party=who,
                 identity=digest(orgs[who]) if who in orgs else None, site="station-" + col,
                 known="2026-12-04", through=END)
        r["from"] = START
        r.update((tweak or {}).get(rec, {}))
        fields.append(r)
        attributes = (review or {}).get(rec, [{}])
        for i, patch in enumerate(attributes):
            note = dict(id=f"R-{rec}-{i}", target=rec, binding=digest(r), origin="opinion-" + rec,
                        reviewer="reviewer-" + col, result="clear", known="2026-12-12", through=END)
            note["from"] = START
            note.update(patch)
            opinions.append(note)
    if shuffle:
        fields.reverse()
        opinions.reverse()
    if malformed == "duplicate-field":
        fields.append(dict(fields[0]))
    elif malformed == "unknown-future":
        fields[5].update(party="unregistered", known=ACT)
    elif malformed == "no-alias":
        fields[5]["party"] = None
    elif malformed == "digest":
        opinions[0]["binding"] = "1" * 63
    elif malformed == "future-date":
        opinions[0]["known"] = "2026-12-32"
    elif malformed == "orphan":
        opinions[0]["target"] = "absent"
    elif malformed == "backwards":
        fields[3]["through"] = "2026-11-30"
    roles = dict(version="role-file/1", merchant=m, fields=fields, reviews=opinions)
    use = dict(site="station-H", agreement="synthetic-A", periodFrom=START, periodThrough="2027-02-01",
               shareBps=4000, source="service-note")
    basis = dict(version="principal-file/1", terms=p, entities=m["entities"], regulatory=f,
                 actionDate=m["actionDate"], allocation=use,
                 fields=sorted((r for r in fields if r["known"] <= m["asOf"]), key=lambda r: r["id"]))
    counsel = []
    for topic in ("purchaser", "remote", "other"):
        row = dict(topic=topic, id="memo-" + topic, finding="excluded", origin="counsel-" + topic,
                   reviewer="export-counsel", source="research-" + topic, known=m["asOf"],
                   access="review", binding=digest(basis), through=END)
        row["from"] = START
        row.update((principal or {}).get(topic, {}))
        counsel.append(row)
    if cross:
        counsel.append(dict(counsel[0], id="adverse", finding="covered",
                            access="private" if cross == "private" else "review",
                            known=ACT if cross == "future" else CUT))
    return dict(version="principal-file/1", roles=roles, allocation=use, opinions=counsel)


def panel():
    """Hand-coded judgments, separate from the worksheet that reads the packets.
    R route to human review, Q inquiry, T retrospective, H internal hold, X reject.
    h and q may coexist, even in one column. matches uses explicit record=alias.
    """
    seen = set()

    def item(name, *, m="R", h="", q="", matches="", unplaced="", outer="R", equal="", **kw):
        if name in seen:
            raise ValueError(name)
        seen.add(name)
        if "malformed" in kw:
            key = {"merchant": "-", "role": "X", "principal": "X"}
        else:
            order = "RQTH"
            escalate = lambda *flags: max(flags, key=order.index)
            role = escalate(m, "H" if h else "Q" if q or unplaced else "R")
            key = dict(merchant=m, role=role, principal=escalate(role, outer),
                       holds=sorted(h), asks=sorted(q), unplaced=sorted(unplaced.split()),
                       matches=sorted(matches.split()))
        return name, create(**kw), key, equal

    for col in "BEFJ":
        for label, alias in [("direct", "flag"), ("clear", "namesake")]:
            hit = alias == "flag"
            yield item(label + "-" + col, change={col: alias}, h=col if hit else "",
                       matches=col + "0=flag" if hit else "")
        yield item("third-" + col, change={col: "forge"}, shape="ladder", h=col, matches=col + "0=forge")
        yield item("near-" + col, change={col: "forge"}, shape="short")

    yield item("ordinary")
    yield item("ignored-name", change={"F": "Flag", "B": "flag_", "E": "namesake", "J": "clean"})
    yield item("not-reported", shape="none", change={"F": "flag"})
    yield item("single-point", stake=1, change={"J": "flag"}, h="J", matches="J0=flag")
    yield item("many", change={"B": "flag", "E": "mill", "F": "lab", "J": "forge"},
               shape="ladder", h="BEFJ", matches="B0=flag E0=mill F0=lab J0=forge")
    yield item("parallel", shape="dual", change={"E": "second", "F": "mill", "J": "yard"},
               h="EFJ", matches="E0=second F0=mill J0=yard")
    yield item("unlisted-minority", shape="short", change={"B": "mill", "F": "lab", "J": "outside"})
    yield item("short-with-direct", shape="short", change={"B": "flag", "F": "mill"},
               h="B", matches="B0=flag")
    yield item("loop-lower-bound", shape="loop", change={"F": "lab"}, m="Q", h="F", matches="F0=lab")
    yield item("unresolved-loop", shape="loop-short", change={"F": "lab"}, m="Q")
    yield item("partial", shape="ladder", change={"B": "lab"}, partial=True, m="Q",
               h="B", matches="B0=lab")
    yield item("partial-nonmatch", shape="ladder", partial=True, m="Q")
    yield item("repeat", change={"F": "flag"}, side={"F1": "flag"}, h="F", matches="F0=flag F1=flag")
    yield item("order-reversed", change={"F": "flag"}, side={"F1": "flag"}, shuffle=True,
               h="F", matches="F0=flag F1=flag")
    yield item("same-position", side={"F1": "clean"})
    yield item("position-conflict", side={"F1": "clean"}, tweak={"F1": dict(site="different")}, h="F")
    yield item("alias-conflict", side={"F1": "flag"}, h="F", matches="F1=flag")
    yield item("two-stops", change={"F": "flag"}, side={"F1": "lab"}, shape="ladder",
               h="F", matches="F0=flag F1=lab")
    yield item("mixed-proof", change={"F": "flag"}, side={"F1": "flag"},
               tweak={"F1": dict(identity="0"*64)}, h="F", q="F", matches="F0=flag")
    yield item("exact-target", stake=5000, change={"F": "customer"}, m="H")
    yield item("below-target", stake=4999, change={"F": "customer"})
    yield item("target-covered", stake=5000, change={"F": "customer"}, facts=dict(ofacAuthorization=True))
    yield item("target-and-process", stake=5000, change={"F": "customer", "B": "flag"},
               facts=dict(ofacAuthorization=True), h="B", matches="B0=flag")
    yield item("target-and-tier", shape="ladder", stake=5000, change={"F": "forge", "J": "customer"},
               facts=dict(ofacAuthorization=True), h="F", matches="F0=forge")
    yield item("target-and-tier-open", shape="ladder", stake=5000, change={"F": "forge", "J": "customer"},
               facts=dict(ofacAuthorization=None), m="Q", h="F", matches="F0=forge")
    yield item("negative-nexus", change={"J": "flag"}, facts=dict(ofacNexus=False), h="J", matches="J0=flag")
    yield item("tier-negative-nexus", change={"E": "mill"}, shape="ladder", facts=dict(ofacNexus=False),
               h="E", matches="E0=mill")
    yield item("unknown-nexus", change={"F": "flag"}, facts=dict(ofacNexus=None),
               m="Q", h="F", matches="F0=flag")
    yield item("control-alone", facts=dict(ofacControl=True), m="Q")
    yield item("target-listed", facts=dict(ofacDirect=True), m="H")
    yield item("order-overlap", seed="reseller", m="H", h="ACD", matches="A0=reseller C0=reseller D0=reseller")
    yield item("plant-overlap", seed="operator", m="H", h="H", matches="H0=operator")
    yield item("title-overlap", seed="maker", m="H", h="G", matches="G0=maker")
    yield item("bank-only", seed="bank", m="H")
    yield item("custody-alone", seed="depot", m="Q")
    yield item("custody-receives", seed="depot", change={"E": "depot"}, m="Q", h="E", matches="E0=depot")
    yield item("buyer-conflict", change={"A": "flag"}, h="A", matches="A0=flag")
    yield item("user-conflict", change={"I": "flag"}, h="I", matches="I0=flag")
    yield item("operator-conflict", change={"H": "clean"}, h="H")
    yield item("no-identity", change={"F": None}, q="F")
    yield item("removed", remove="F", q="F", outer="Q")

    for label, patch in [("old-scope", dict(scope="0"*64)), ("old-org", dict(identity="0"*64))]:
        for override in [False, True]:
            yield item(label + ("-stop" if override else ""), change={"F": "flag"}, tweak={"F0": patch},
                       review={"F0": [dict(result="stop")]} if override else None,
                       h="F" if override else "", q="F")
    yield item("inactive", change={"F": "flag"}, tweak={"F0": dict(through=CUT)}, q="F", outer="Q")
    yield item("expired-file", side={"F1": "flag"}, tweak={"F1": dict(through=CUT)},
               review={"F1": [dict(through=CUT, result="stop")]})
    yield item("expired-live-check", side={"F1": "flag"}, tweak={"F1": dict(through=CUT)}, q="F")
    yield item("next-period", side={"F1": "flag"}, tweak={"F1": {"from": ACT[:-2] + "16"}},
               review={"F1": []})
    yield item("endpoints", change={"F": "flag"}, tweak={"F0": {"from": ACT, "through": ACT, "known": CUT}},
               review={"F0": [{"from": ACT, "through": ACT, "known": CUT}]},
               h="F", matches="F0=flag")
    yield item("late-extra", side={"F1": "flag"}, tweak={"F1": dict(known=ACT)},
               review={"F1": [dict(known=ACT, result="stop")]}, equal="ordinary")
    yield item("late-source", change={"F": "flag"}, tweak={"F0": dict(known=ACT)},
               review={"F0": [dict(known=ACT)]}, q="F", outer="Q", equal="removed")
    yield item("unplaced-today", side={"F1": "flag"}, tweak={"F1": dict(known=ACT)},
               review={"F1": [dict(result="stop")]}, unplaced="R-F1-0")
    yield item("unplaced-other", side={"J1": "clean"}, tweak={"J1": dict(known=ACT)},
               review={"J1": [dict(result="stop", id="R-F1-0")]}, unplaced="R-F1-0", equal="unplaced-today")
    yield item("later-stop", review={"F0": [{}, dict(known=ACT, result="stop")]}, equal="ordinary")
    yield item("later-counsel", cross="future", equal="ordinary")
    yield item("private-counsel", cross="private", equal="ordinary")
    yield item("covered-counsel", cross="now", outer="H")
    yield item("counsel-only-gap", principal={"remote": dict(finding="uncertain")}, outer="Q")
    yield item("covered-and-hit", change={"F": "flag"}, cross="now", outer="H", h="F", matches="F0=flag")
    yield item("review-alone", review={"F0": [dict(result="stop"), {}]}, h="F")
    for title, opinions in [
        ("no-review", []), ("question", [dict(result="question")]), ("expired", [dict(through=CUT)]),
        ("premature", [dict(known=START)]), ("later", [dict(known=ACT)]),
        ("same-origin", [dict(origin="source-F0")]), ("stale", [dict(binding="0"*64, result="stop")]),
    ]:
        for hit in [False, True]:
            yield item("check-" + title + ("-hit" if hit else ""), change={"F": "flag"} if hit else {},
                       review={"F0": opinions}, q="F", h="F" if hit else "", matches="F0=flag" if hit else "",
                       equal=("check-no-review" + ("-hit" if hit else "")) if title == "later" else "")
    yield item("retrospective", retro=True, m="T")
    yield item("late-known", retro=True, m="T", change={"F": "flag"}, tweak={"F0": dict(known=ACT)},
               review={"F0": [dict(known=ACT)]}, h="F", matches="F0=flag")
    for missing in ("license", "classification", "ownership", "screening"):
        for hit in [False, True]:
            yield item("gap-" + missing + ("-hit" if hit else ""), gap=missing, m="Q",
                       change={"F": "mill"} if hit else {}, shape="ladder",
                       h="F" if hit else "", matches="F0=mill" if hit else "")
    yield item("jp-no-license", jp=True)
    yield item("jp-no-license-hit", jp=True, change={"B": "flag"}, h="B", matches="B0=flag")
    yield item("jp-just-over", jp=True, facts=dict(aggregateTPP=12_000_001), m="H")
    yield item("jp-standing-gap", jp=True, facts=dict(licenseMatches=True, licenseConditions=True,
               licenseFrom=START, licenseThrough=END), gap="license", m="Q")
    yield item("license-expired", facts=dict(licenseThrough=CUT), m="Q")
    yield item("license-refused", facts=dict(licenseDenied=True), m="H")
    yield item("license-denied-hit", facts=dict(licenseDenied=True), m="H",
               change={"B": "flag"}, h="B", matches="B0=flag")
    for defect in ("duplicate-owner", "over-issued", "duplicate-field", "unknown-future", "no-alias",
                   "digest", "future-date", "orphan", "backwards"):
        yield item("reject-" + defect, malformed=defect)
