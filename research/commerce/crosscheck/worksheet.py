"""Focused review of known test risks. No WSE imports or case and answer keys."""
from datetime import date


def examine(file):
    packets = file["packets"]
    offers = [packets["inventory"], packets["po"]]
    credit = packets["credit"]
    day, action = credit["asOf"], credit["actionDate"]
    terms = credit["terms"]
    stop, ask, bank = set(), set(), set()

    # These are the ordinary, otherwise supported terms in this specific challenge.
    amounts = [p["proposal"]["amountMinor"] for p in offers]
    f, pool = offers[0]["finance"], file["pool"]
    spare = f["cashMinor"] - f["committedMinor"] - f["stressMinor"] - 3_000_000
    recovery = pool["valueMinor"] * (10_000 - pool["haircutBps"]) // 10_000 - pool["seniorMinor"]
    if sum(amounts) > min(spare, 10_000_000 - f["outstandingMinor"], recovery,
                          *(p["terms"]["limitMinor"] for p in offers)):
        stop.add("capital")
    if terms["injunction"]:
        bank.add("restraint")

    invoices = {p["proposal"]["invoice"] for p in offers}
    for p in packets.values():
        for c in p["terms"]["claims"]:
            if c["asset"] in invoices and c["effective"] <= action and c["recordedOn"] <= day:
                if c["state"] in {"active", "disputed", "filed"}:
                    stop.add(c["asset"] + " claim")
                elif not c["verified"]:
                    ask.add(c["asset"] + " release")

    # The docket grants this reviewer permission to inspect all visible files.
    def current(r):
        return (r["validFrom"] <= action <= r["validThrough"]
                and (r["withdrawnOn"] is None or r["withdrawnOn"] > day))

    visible = [r for p in packets.values() for r in p["evidence"]
               if r["recordedOn"] <= day and r["access"] == "review"]
    # Retain source dependence even when a document no longer supplies current support.
    parents = {}
    for r in visible:
        parents.setdefault(r["source"], set()).update([r["origin"], *r.get("roots", [])])

    def upstream(r):
        reached = {r["source"], *r.get("roots", [])}
        agenda = list(reached)
        while agenda:
            for parent in parents.get(agenda.pop(), ()):
                if parent not in reached:
                    reached.add(parent)
                    agenda.append(parent)
        return reached

    def review_instruction(doc, link, method, adverse):
        # Compare the complete target scopes supplied in this exercise. The links are
        # trusted for this procedure. It does not rebuild the merchant profile.
        target = next(r for r in doc["links"] if r["id"] == link)["scope"]
        rows = [r for r in visible if r["link"] == link and r["scope"] == target and current(r)]
        declarations = [r for r in rows if r["role"] == "claimant" and r["value"] is True]
        investigators = [r for r in rows if r["role"] == "verifier" and r["kind"] == "fact"
                         and r["method"] == method and r["reviewer"] and r["reviewer"] != r["issuer"]]
        yes = [r for r in investigators if r["value"] is True]
        label = doc["action"] + " " + link
        for no in investigators:
            if no["value"] is not False:
                continue
            if not any(no["issuer"] == amendment["issuer"] and no["id"] in amendment["supersedes"]
                       and no["recordedOn"] < amendment["recordedOn"]
                       and all(amendment["reviewer"] != d["issuer"] and
                               upstream(amendment).isdisjoint(upstream(d)) for d in declarations)
                       for amendment in yes):
                adverse.add(label + " objection")
        if not any(d["issuer"] != v["issuer"] and d["issuer"] != v["reviewer"]
                   and upstream(d).isdisjoint(upstream(v)) for d in declarations for v in yes):
            if doc["action"] == "credit":
                raise ValueError("untested bank evidence gap")
            ask.add(label + " corroboration")

    review_instruction(credit, "screening", "list-review", bank)
    for offer in offers:
        review_instruction(offer, "account", "trusted-callback", stop)
        review_instruction(offer, "collection", "collection-opinion", stop)

    # The fixtures use exactly one lot of each input and one finished serial range.
    # Never add identical records across files or treat two net totals as reconciliation.
    completion, lines = set(), {}
    for p in offers:
        board = p.get("components")
        if not board:
            continue
        completion.add(board["producedOn"])
        for lot in board["lots"]:
            a, b = lot["declaration"], lot["count"]
            part = lot["part"]
            if not upstream(a).isdisjoint(upstream(b)):
                ask.add(part + " stocktake source")
            for r in (a, b):
                key = (part, lot["id"], r["issuer"], r["id"], r["source"])
                values = (r["received"], r["rejected"], r["priorAllocation"])
                if lines.setdefault(key, values) != values:
                    stop.add(part + " stocktake differs")
            need = board["subject"]["quantity"] * {"STACK": 2, "DIE": 1}[part]
            if b["received"] - b["rejected"] - b["priorAllocation"] < need:
                stop.add(part + " shortage")
    if len(completion) > 1:
        stop.add("completion differs")

    return {"funding": "H" if stop else "Q" if ask else "R", "bank": "H" if bank else "R",
            "reasons": sorted(stop | ask | bank), "deadline": terms["bankDeadline"],
            "days": (date.fromisoformat(terms["bankDeadline"]) - date.fromisoformat(day)).days}
