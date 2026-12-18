"""An independent single-writer journal for a closed family of synthetic test orders.

Only the varied facts are generalized. All other merchant findings in the common
seed are stipulated. This code neither imports WSE nor reads its results.
"""
from itertools import combinations, permutations, product

R = "human-review"
H = "hold-proposal"
Q = "seek-evidence"
DIMS = ("units","cents")
FIELDS = ("id","order","invoice","shipment")


def amount(rows):
    return {d:sum(row[d] for row in rows) for d in DIMS}


def gross(book, column):
    """Ledger for the supplied opening scenes only. A shipment converts a booking once."""
    posted = [r for r in book["entries"] if r["proof"] == "independent"]
    used = 0
    for move in {r["move"] for r in posted}:
        kinds = {k:sum(row[column] for row in posted if row["move"] == move and row["kind"] == k)
                 for k in ("ship","reserve","cancel")}
        assert kinds["reserve"] >= kinds["cancel"]
        used += max(kinds["ship"], kinds["reserve"]-kinds["cancel"])
    return used


def prior(packet):
    """Frozen opening plus fixed merchant predicates for these tests."""
    b = packet["schedule"]
    errors = []
    inquiries = []
    if not b["current"] or not b["complete"]:
        inquiries.append("not-current")
    for field in ("unitReview","valuation"):
        if packet[field] != "reviewed":
            inquiries.append(field)
    for row in b["entries"]:
        if row["proof"] == "conflict":
            errors.append("adverse-opening")
        elif row["proof"] != "independent":
            inquiries.append("verify-opening")
        elif row["move"] in {p["move"] for p in b["batch"]}:
            errors.append("spent-movement")
    for order in packet["orders"]:
        p = order["proposal"]
        if p["site"] != packet["line"]["site"]:
            errors.append("site")
        lic = order["regulatory"]
        if lic["licenseDenied"] or (lic["licenseFrom"],lic["licenseThrough"]) != (b["effective"],b["through"]):
            errors.append("license")
        events = order["custody"]["events"]
        if len({row["seal"] for row in events}) != 1:
            errors.append("seal")
        if not any(e["link"] == "end-use" and e["role"] == "verifier" and
                   e["access"] == "review" and e["recordedOn"] <= b["asOf"] and
                   e["validFrom"] <= b["asOf"] <= e["validThrough"]
                   for e in order["evidence"]):
            inquiries.append("use")
    return errors, inquiries


def overlap(one, two):
    conflicts = [k for k in FIELDS if one["proposal"][k] == two["proposal"][k]]
    a, b = one["custody"], two["custody"]
    if max(a["serialFirst"], b["serialFirst"]) <= min(a["serialLast"], b["serialLast"]):
        conflicts.append("serial")
    return conflicts


def assess(packet, accepted, *, original=False):
    book = packet["schedule"]
    family = packet["orders"]
    stops, gaps = prior(packet)
    need = amount(book["batch"])
    for cap in book["limits"]:
        for d in DIMS:
            full = need[d] + sum(x[d] for x in accepted["rows"]) + gross(book,d)
            if full > cap[d]:
                excess = full - cap[d]
                stops.append(f"{cap['key']}.{d}+{excess}")
    if not original:
        for a, b in combinations(family,2):
            stops.extend("within."+k for k in overlap(a,b))
        for a, b in product(family, accepted["orders"]):
            stops.extend("used."+k for k in overlap(a,b))
    return (H if stops else Q if gaps else R), stops, gaps, need


def replay(file, ordering):
    cases = {x["key"]:x["packet"] for x in file["items"]}
    blank = {"rows":[], "orders":[]}
    accepted = {"rows":[], "orders":[]}
    outputs = {}
    for key in ordering:
        if key in outputs:
            continue
        x = cases[key]
        old = assess(x, blank, original=True)[0]  # Prior batch comparison lacks same-batch invoice checks.
        stale = assess(x, blank)[0]              # Give stale clients the same improved local checks.
        handoff, stops, gaps, demand = assess(x, accepted)
        if handoff == R:
            accepted["rows"].append(demand)
            accepted["orders"].extend(x["orders"])
        outputs[key] = dict(sequence=len(outputs)+1, key=key, handoff=handoff, individualHandoff=old,
                            debit=demand if handoff == R else amount([]),
                            pending=amount(accepted["rows"]), stale=stale, stops=stops, gaps=gaps)
    return list(outputs.values())


def feasible_sequences(file):
    """All allowed first-inclusion orders. An identical retry is not another order."""
    possible = {()}
    for wave in file["plan"]:
        possible = {tuple(dict.fromkeys(seq + order)) for seq in possible for order in permutations(wave)}
    return sorted(possible)


def opportunity(file):
    """Compare each inclusion order with every simultaneous subset of this tiny manifest."""
    keys = [x["key"] for x in file["items"]]
    gains = file["payoff"]
    feasible = {}
    for n in range(len(keys)+1):
        for subset in combinations(keys,n):
            rows = replay(file, subset)
            if all(row["handoff"] == R for row in rows):
                feasible[",".join(subset)] = sum(gains[k] for k in subset)
    return feasible
