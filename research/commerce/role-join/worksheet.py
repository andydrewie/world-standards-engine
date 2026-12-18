"""Synthetic conventional register. Standalone Python, no WSE or answer-key imports.

The sheet implements this panel's bounded variations, not the full trade system.
Rows already hold independently documented terms except where the generator
deliberately omits a proof. The join can be turned off for a paired ablation.
"""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from json import dumps
from re import fullmatch

FORM = ["sale.buyer", "invoice.billTo", "cash.remitter", "move.consignee",
        "move.deliverTo", "work.processor", "title.owner", "site.operator", "account.user",
        "benefit.recipient"]
ORDER = ["buyer", None, "payer", "consignee", None, None, "owner", "operator", "endUser", None]


def stamp(obj):
    return sha256(dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def validate_index(rows):
    ids = {r["id"] for r in rows}
    if len(ids) != len(rows):
        raise ValueError("duplicate identifier")
    return ids


def dates(row):
    start, end, received = (date.fromisoformat(row[key]) for key in ("from", "through", "known"))
    if start > end:
        raise ValueError("invalid interval")
    return start, end, received


def basis(ledger):
    """Add each newly covered shareholder's immediate shares only once."""
    found = set(ledger["blocked"])
    if len(found) != len(ledger["blocked"]) or ledger["target"] in found:
        raise ValueError("duplicate or target owner")
    all_shares = defaultdict(dict)
    totals = Counter()
    incoming = defaultdict(set)
    for holding in ledger["stakes"]:
        owner, company, share = (holding[x] for x in ("owner", "entity", "bps"))
        if type(share) is not int or share <= 0 or owner == company or company in all_shares[owner]:
            raise ValueError("invalid stake")
        all_shares[owner][company] = share
        incoming[company].add(owner)
        totals[company] += share
        if totals[company] > 10000:
            raise ValueError("over-issuance")
    complete = ledger["complete"] and ledger["target"] in totals and set(totals.values()) == {10000}
    # Delete companies whose owners are all known leaves, checking for cycles.
    while incoming:
        ready = [name for name, owners in incoming.items() if owners.isdisjoint(incoming)]
        if not ready:
            complete = False
            break
        for name in ready:
            del incoming[name]
    sums = Counter()
    pending = list(found)
    while pending:
        shareholder = pending.pop()
        for company, bps in all_shares[shareholder].items():
            sums[company] += bps
            if sums[company] >= 5000 and company not in found:
                pending.append(company)
                found.add(company)
    return found, complete


def calculate(packet, join=True):
    file = packet["roles"]
    m = file["merchant"]
    p = m["proposal"]
    f = m["regulatory"]
    cutoff, action = date.fromisoformat(m["asOf"]), date.fromisoformat(m["actionDate"])
    field_ids = validate_index(file["fields"])
    validate_index(file["reviews"])
    entities = {r["id"]: stamp(r) for r in m["entities"] if r["kind"] == "organization"}
    register, resolved = basis(f["ownership"])
    target = p["roles"]["endUser"]
    separate = register - {target}
    # This design has only two routes, locked documents, and no exemptions.
    # Read the independently supplied proof pairs, then the actual triggers.
    supplied = {e["link"] for e in m["evidence"] if e["role"] == "verifier"}
    missing = {r["id"] for r in m["links"]} - supplied
    pause = bool(set(p["roles"].values()) & separate)
    ask = bool(missing or m["custody"]["current"] in separate)
    if f["ofacNexus"] is None:
        ask = True
    elif f["ofacNexus"]:
        ask |= bool(f["ofacControl"] or (target not in register and not resolved))
        if f["ofacDirect"] or target in register:
            pause |= f["ofacAuthorization"] is False
            ask |= f["ofacAuthorization"] is None
    applies = f["destination"] == "SG" or f["aggregateTPP"] > 12_000_000
    pause |= f["licenseDenied"] or (applies and not f["licenseMatches"])
    if f["licenseMatches"]:
        ask |= not (f["licenseFrom"] <= m["actionDate"] <= f["licenseThrough"])
    merchant = "H" if pause else "T" if cutoff > action else "Q" if ask else "R"

    def current(row):
        a, b, when = dates(row)
        return when <= cutoff and a <= action <= b

    # Check references even in hidden records. Do not carry their assignments through.
    for r in file["fields"]:
        if r["party"] is None:
            if r["identity"] is not None:
                raise ValueError("orphan digest")
        elif r["party"] not in entities:
            raise ValueError("unknown alias")
    known = {r["id"]: r for r in file["fields"] if dates(r)[2] <= cutoff}
    reviews = defaultdict(list)
    unplaced = set()
    for check in file["reviews"]:
        if not fullmatch("[0-9a-f]{64}", check["binding"]) or check["target"] not in field_ids:
            raise ValueError("invalid check")
        if current(check):
            if check["target"] not in known:
                unplaced.add(check["id"])
            else:
                reviews[check["target"]].append(check)

    requests, holds, matched = set(), set(), set()
    expected = {col: p["roles"].get(key) for col, key in zip(FORM, ORDER)}
    active = {col: 0 for col in FORM}
    addresses = defaultdict(set)
    for ref, r in known.items():
        col, who = r["field"], r["party"]
        if not current(r):
            if reviews[ref]:
                requests.add(col)
            continue
        active[col] += 1
        if r["scope"] == stamp(p) and who in entities and r["identity"] == entities[who]:
            addresses[col].add((who, r["site"]))
            if expected[col] and expected[col] != who:
                holds.add(col)
            if join and who in separate:
                matched.add(ref + "=" + who)
                holds.add(col)
        else:
            requests.add(col)
        corroboration = False
        for note in reviews[ref]:
            if note["binding"] != stamp(r) or note["known"] < r["known"] or note["result"] == "question":
                requests.add(col)
            elif note["result"] == "stop":
                holds.add(col)
            elif note["origin"] != r["origin"]:
                corroboration = True
        if not corroboration:
            requests.add(col)

    requests.update(col for col in FORM if not active[col])
    holds.update(col for col in FORM if len(addresses[col]) > 1)
    role = ("H" if pause or holds else "T" if action < cutoff else
            "Q" if ask or requests or unplaced else "R")
    notes = [r for r in packet["opinions"] if current(r) and r["access"] == "review"]
    # In this panel all counsel notes are independently signed to the supplied basis.
    principal = role
    if any(r["finding"] == "covered" for r in notes):
        principal = "H"
    elif role == "R" and any(r["finding"] == "uncertain" for r in notes):
        principal = "Q"
    col_codes = lambda items: sorted(chr(ord("A") + FORM.index(col)) for col in items)
    return dict(merchant=merchant, role=role, principal=principal, holds=col_codes(holds),
                asks=col_codes(requests), unplaced=sorted(unplaced), matches=sorted(matched))


def register(packet, join=True):
    try:
        return calculate(packet, join)
    except ValueError:
        return dict(merchant="-", role="X", principal="X")
