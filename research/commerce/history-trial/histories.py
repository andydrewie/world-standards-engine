"""Deterministic synthetic merchant packet histories. No answer key or application import here."""
from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIRST, SECOND, THIRD, FOURTH, FIFTH, LAST, LATER = [f"2026-12-{i}" for i in range(10, 17)]
VERSION = "merchant-history/1"


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return sha256(canonical(value)).hexdigest()


def start(kind, when=FIRST):
    book = json.loads((HERE / "seeds" / (kind + ".json")).read_bytes())
    book["asOf"] = when
    return book


def next_file(previous, cutoff, **edits):
    packet = deepcopy(previous)
    packet["asOf"] = cutoff
    packet["proposal"]["revision"] += 1
    packet["proposal"].update(edits)
    return packet


def witness(packet, subject, role="verifier"):
    return next(x for x in packet["evidence"] if x["link"] == subject and x["role"] == role)


def read_path(packet, key):
    if key == "$invoiceClaims":
        return digest([c for c in packet["terms"]["claims"] if c["asset"] == packet["proposal"]["invoice"]])
    node = packet if key.startswith("$") else packet["proposal"]
    for part in key.removeprefix("$").split("."):
        node = node.get(part) if node is not None else None
    return digest(node) if isinstance(node, (dict, list)) else node


def issue(packet, *subjects, date=None):
    """Author new synthetic pairs only where specified, following public example scope fields.

    Neither a packet revision nor a new amount automatically reissues anything.
    """
    p = packet["proposal"]
    orgs = {e["id"]: digest(e) for e in packet["entities"]}
    timestamp = date or packet["asOf"]
    for link in packet["links"]:
        target = link["id"]
        if subjects and target not in subjects:
            continue
        scope = link["scope"]
        scope["order"] = p["order"]
        terms = scope["terms"]
        if target in ("priority", "collection"):
            filings = packet["terms"]["claims"]
            if target == "collection":
                filings = [c for c in filings if c["asset"] == p["invoice"]]
                if filings:
                    terms["$invoiceClaims"] = None
                else:
                    terms.pop("$invoiceClaims", None)
            for key in list(scope["entities"]):
                if key.startswith("related."):
                    del scope["entities"][key]
            for c in filings:
                scope["entities"]["related." + c["creditor"]] = orgs[c["creditor"]]
        for field in terms:
            terms[field] = read_path(packet, field)
        for role in scope["entities"]:
            org = p["roles"][role] if role in p["roles"] else role.removeprefix("related.")
            scope["entities"][role] = orgs[org]
        for role in ("claimant", "verifier"):
            e = witness(packet, target, role)
            label = f"issue-{p['revision']}-{target}-{role}"
            e.update(id=label, source="source-" + label, recordedOn=timestamp, validFrom=timestamp,
                     validThrough="2026-12-31", withdrawnOn=None, supersedes=[], access="review",
                     value=True, scope=deepcopy(scope))


def denial(packet, subject):
    e = witness(packet, subject)
    e.update(id="objection-A", source="visit-A", recordedOn=packet["asOf"],
             validFrom=packet["asOf"], value=False)


def correct(packet, subject):
    prior = witness(packet, subject)
    replacement = dict(prior, id="amendment-B", source="visit-B", value=True,
                       recordedOn=packet["asOf"], validFrom=packet["asOf"], supersedes=[prior["id"]])
    packet["evidence"].append(replacement)


def drop_observations(packet, *ids):
    packet["evidence"] = [e for e in packet["evidence"] if e["id"] not in ids]


def filestack(*packets):
    return {"version": VERSION, "packets": list(packets)}, [digest(p) for p in packets]


def unaffected(source, date):
    new = next_file(source, date)
    new["finance"]["metrics"]["alternativeBps"] = 607
    return new


def request_change(old, day, amount):
    x = next_file(old, day, amountMinor=amount)
    issue(x, *("presentation",) if x["action"] == "credit" else ("account", "collection"))
    return x


def books():
    # Histories B01 and B02 share the exact starting and two closing files.
    # B03 shares the lower outstanding figure with B02, but proposes a different amount.
    a = start("advance")
    a["proposal"]["amountMinor"] = 2_400_000
    issue(a, "account", "collection")
    b0 = next_file(a, SECOND)
    b1 = deepcopy(b0)
    b1["terms"]["paidMinor"] = 1_678_004
    issue(b1, "invoice")
    c = unaffected(b0, THIRD)
    d = request_change(c, LAST, 3_321_997)
    yield "B01", filestack(a, b0, c, d)
    yield "B02", filestack(a, b1, c, d)
    yield "B03", filestack(a, b1, c, request_change(c, LAST, 3_000_000))
    e = deepcopy(d)
    issue(e, "liquidity", "exposure")
    yield "B04", filestack(a, b1, c, e)
    f = next_file(b1, THIRD)
    f["terms"]["paidMinor"] = 1_504_000
    issue(f, "invoice")
    g = request_change(f, FOURTH, 3_321_997)
    yield "B05", filestack(a, b1, f, g, unaffected(g, LAST))
    h = request_change(b1, THIRD, 3_321_997)
    i = request_change(h, FOURTH, 3_321_996)
    yield "B06", filestack(a, b1, h, i, unaffected(i, LAST))
    yield "B07", filestack(a, b1, h)
    j = next_file(h, LAST, amountMinor=3_321_996)
    yield "B08", filestack(a, b1, h, j)
    # One independent bank undertaking. The presentation and examination retain their own dates.
    k = start("credit", FIFTH)
    k["actionDate"] = LATER
    l = next_file(k, LAST)
    l["terms"]["paidMinor"] = 1_600_000
    issue(l, "undertaking")
    m = next_file(k, LATER)
    m["proposal"]["revision"] = 3
    n = unaffected(m, LATER)
    yield "B09", filestack(k, l, m, n)
    yield "B10", filestack(k, l, request_change(l, LATER, 3_400_000))


def filing(x, *, state="filed", when=None, verified=True, facility="SECURED-B"):
    d = when or x["asOf"]
    return {"id": "file-22", "asset": x["terms"]["asset"], "amountMinor": 1_400_025,
            "creditor": "other-bank", "facility": facility, "state": state,
            "source": "credit-register-4", "recordedOn": d, "effective": d, "verified": verified}


def replacement_order(old, when, separate_asset):
    x = next_file(old, when)
    substitutions = {"PO-800": "PO-901"}
    if separate_asset:
        substitutions.update({"INV-8": "INV-22", "SALE-45": "SALE-59", "ACCOUNT-7": "ACCOUNT-5",
                              "LINE-4": "LINE-8", "LOT-08": "LOT-61", "MOVE-18": "MOVE-29"})
    for key, value in x["proposal"].items():
        if isinstance(value, str) and value in substitutions:
            x["proposal"][key] = substitutions[value]
    x["terms"]["asset"] = x["proposal"]["invoice"]
    for link in x["links"]:
        for endpoint in ("from", "to"):
            link[endpoint] = substitutions.get(link[endpoint], link[endpoint])
    issue(x)
    return x


def filings():
    a = start("factor")
    b = next_file(a, SECOND)
    b["terms"]["claims"] = [filing(b)]
    issue(b, "priority", "collection")
    c = next_file(a, THIRD)
    c["proposal"]["revision"] = 3
    d = unaffected(c, LAST)
    yield "F01", filestack(a, b, c, d)
    echo = next_file(b, THIRD)
    omitted = next_file(c, FOURTH)
    yield "F02", filestack(a, b, echo, omitted, unaffected(omitted, LAST))
    yield "F03", filestack(a, b, c, replacement_order(c, LAST, separate_asset=True))
    yield "F04", filestack(a, b, c, replacement_order(c, LAST, separate_asset=False))
    # The secured object here is a lot. The unrelated invoice is deliberately unchanged.
    a = start("inventory")
    b = next_file(a, SECOND)
    b["terms"]["claims"] = [filing(b, state="active")]
    issue(b, "priority")
    for name, trusted, facility in (("F05", True, "SECURED-B"), ("F06", False, "SECURED-B"),
                                    ("F07", True, "OTHER-FACILITY")):
        c = next_file(b, FOURTH)
        c["terms"]["claims"] = [filing(c, state="released", verified=trusted, facility=facility)]
        issue(c, "priority")
        d = next_file(c, LAST)
        d["terms"]["claims"] = []
        issue(d, "priority")
        yield name, filestack(a, b, c, d)
    e = next_file(a, THIRD)
    f = unaffected(e, LAST)
    future = deepcopy(f)
    future["terms"]["claims"] = [filing(f, when=LATER)]
    yield "F08", filestack(a, e, future)
    yield "F09", filestack(a, e, f)
    yield "F10", filestack(deepcopy(a), deepcopy(e), deepcopy(f))
    g = next_file(a, SECOND)
    g["terms"]["claims"] = [filing(g, when=FOURTH)]
    h = next_file(g, THIRD)
    j = next_file(h, LAST)
    issue(j, "priority")
    yield "F11", filestack(a, g, h, j)


def documentary():
    a = start("export")
    b = next_file(a, SECOND)
    denial(b, "end-use")
    c = next_file(b, THIRD)
    correct(c, "end-use")
    d = next_file(a, LAST)
    d["proposal"]["revision"] = 4
    issue(d, "end-use")
    yield "E01", filestack(a, b, c, d)
    old = next_file(a, THIRD)
    old["proposal"]["revision"] = 3
    yield "E02", filestack(a, b, old, d)
    private = deepcopy(c)
    private["evidence"][-1]["access"] = "private"
    yield "E03", filestack(a, b, private, d)
    changed = next_file(a, SECOND, use="compute-rental")
    yield "E04", filestack(a, changed, unaffected(changed, LAST))
    dest = next_file(a, SECOND)
    dest["proposal"]["route"]["destination"] = "JP"
    yield "E05", filestack(a, dest, unaffected(dest, LAST))
    renamed = next_file(a, SECOND)
    org = next(e for e in renamed["entities"] if e["id"] == "customer")
    org["label"] = "Synthetic Systems 22"
    yield "E06", filestack(a, renamed, unaffected(renamed, LAST))
    renewed = next_file(renamed, LAST)
    issue(renewed)
    yield "E07", filestack(a, renamed, renewed)
    missing = next_file(a, THIRD)
    drop_observations(missing, "license-verifier-1")
    yield "E08", filestack(a, missing, unaffected(missing, LAST))
    again = next_file(a, LAST)
    again["proposal"]["revision"] = 3
    issue(again, "license")
    yield "E09", filestack(a, missing, again)


def instructions():
    a = start("advance")
    b = next_file(a, SECOND, account="DEST-93")
    yield "A01", filestack(a, b, unaffected(b, LAST))
    c = next_file(b, FOURTH)
    next(link for link in c["links"] if link["id"] == "account")["to"] = "DEST-93"
    issue(c, "collection", "account")
    yield "A02", filestack(a, b, c, unaffected(c, LAST))
    d = next_file(a, SECOND)
    denial(d, "account")
    e = next_file(a, LAST)
    e["proposal"]["revision"] = 4
    yield "A03", filestack(a, d, c, e)
    yield "A04", filestack(a, d, c)
    f = next_file(a, SECOND)
    denial(f, "authority")
    g = next_file(a, THIRD)
    g["proposal"]["revision"] = 3
    yield "A05", filestack(a, f, g, unaffected(g, LAST))
    # The checker was replaced without a new delegation review.
    h = next_file(a, SECOND)
    h["terms"]["checker"] = "controller-3"
    yield "A06", filestack(a, h, unaffected(h, LAST))
    for name, through in (("A07", FIFTH), ("A08", LAST)):
        x = start("advance")
        witness(x, "authority")["validThrough"] = through
        y = next_file(x, THIRD)
        yield name, filestack(x, y, unaffected(y, LAST))
    for name, through in (("A09", FIFTH), ("A10", LAST)):
        x = start("advance")
        x["actionDate"] = FIFTH
        x["terms"]["directives"] = [
            dict(id="pause-7", mode="forbid", action="advance", source="internal-board", owner="board",
                 recordedOn=FIRST, validFrom=FIRST, validThrough=through, withdrawnOn=None)]
        y = next_file(x, FOURTH)
        y["terms"]["directives"] = []
        z = next_file(y, LAST)
        z["actionDate"] = LAST
        yield name, filestack(x, y, z)


def physical():
    a = start("export")
    b = next_file(a, SECOND)
    b["custody"]["events"][-1]["seal"] = "SEAL-22"
    issue(b, "custody")
    c = next_file(a, FOURTH)
    c["proposal"]["revision"] = 3
    yield "C01", filestack(a, b, c, unaffected(c, LAST))
    # New lot with disjoint serials, new shipment, and a new complete chain.
    d = next_file(c, LAST, lot="LOT-42", shipment="MOVE-42")
    for event in d["custody"]["events"]:
        event.update(id="new-" + event["id"], lot="LOT-42", seal="SEAL-42")
        for key in ("serialFirst", "serialLast"):
            event[key] += 10000
    for key in ("serialFirst", "serialLast"):
        d["custody"][key] += 10000
    for link in d["links"]:
        for endpoint in ("from", "to"):
            link[endpoint] = {"MOVE-18": "MOVE-42", "LOT-08": "LOT-42"}.get(link[endpoint], link[endpoint])
    issue(d)
    yield "C02", filestack(a, b, c, d)
    missing = next_file(a, FOURTH)
    missing["custody"]["events"].pop(1)
    yield "C03", filestack(a, missing, unaffected(missing, LAST))


def invalid():
    a = start("advance")
    b = next_file(a, SECOND)
    denial(b, "authority")
    c = next_file(a, THIRD)
    c["proposal"]["revision"] = 3
    d = unaffected(c, LAST)
    original = filestack(a, b, c, d)
    for name in ("X01", "X02", "X03", "X04", "X05", "X06", "X07", "X08"):
        req, register = deepcopy(original)
        rows = req["packets"]
        if name == "X01":
            witness(rows[1], "authority")["value"] = True
        elif name == "X02":
            rows.pop(1)
        elif name == "X03":
            register.pop()
        elif name == "X04":
            register[1], register[2] = register[2], register[1]
        elif name == "X05":
            rows[2]["proposal"]["revision"] = 2
            register[2] = digest(rows[2])
        elif name == "X06":
            rows[2]["asOf"] = FIRST
            register[2] = digest(rows[2])
        elif name == "X07":
            rows[2]["proposal"]["id"] = "different-transaction"
            issue(rows[2])
            register[2] = digest(rows[2])
        elif name == "X08":
            req["version"] = "merchant-history/2"
        yield name, (req, register)


def suite():
    for make in (books, filings, documentary, instructions, physical, invalid):
        for name, (request, register) in make():
            yield name, request, register

