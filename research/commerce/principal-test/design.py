"""Frozen principal review design, before any new fixture or implementation.

Only the old role file and the allocation site are taken from the later base.
No outcome or opinion from that example is used. Standard library only.
"""
from copy import deepcopy
from hashlib import sha256
import json

V = "principal-file/1"
DAY = "2026-12-14"
ACT = "2026-12-15"
PREV = "2026-12-13"
TOPICS = ("purchaser", "remote", "other")
YES = "human-review"
ASK = "seek-evidence"
STOP = "hold-proposal"


def canonical(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(x):
    return sha256(canonical(x)).hexdigest()


def fingerprint(packet):
    role = packet["roles"]
    m = role["merchant"]
    visible = [f for f in role["fields"] if f["known"] <= m["asOf"]]
    return digest(dict(version=V, terms=m["proposal"], entities=m["entities"],
                       regulatory=m["regulatory"], actionDate=m["actionDate"],
                       fields=sorted(visible, key=lambda f:f["id"]),
                       allocation=packet["allocation"]))


def issue(packet, topic, answer="excluded", *, alias=None, known=DAY, start=DAY, end=ACT):
    stem = alias or topic
    return dict(id="judgment-"+stem, topic=topic, finding=answer,
                source="letter-"+stem, origin="professional-"+stem, reviewer="export-counsel",
                binding=fingerprint(packet), known=known, through=end, access="review", **{"from":start})


def set_all(packet, when=DAY):
    packet["opinions"] = [issue(packet, topic, known=when) for topic in TOPICS]
    return packet


def initial(base, share=3700):
    role = deepcopy(base["roles"])
    candidate = dict(version=V, roles=role, allocation=dict(site=base["allocation"]["site"],
        agreement="agreement-G", source="book-M", periodFrom="2026-12-08",
        periodThrough="2026-12-31", shareBps=share), opinions=[])
    return set_all(candidate)


def vary(packet, topic, **edits):
    item = deepcopy(packet)
    row = next(row for row in item["opinions"] if row["topic"] == topic)
    row.update(edits)
    return item


def alternate(packet, topic, answer, alias, **edits):
    item = deepcopy(packet)
    extra = issue(item, topic, answer, alias=alias)
    item["opinions"].append({**extra, **edits})
    return item


def legacy_field(packet, target="invoice.billTo"):
    return next(x for x in packet["roles"]["fields"] if x["field"] == target)


def legacy_notice(packet, result, *, date=DAY, origin="quality-desk", target=None):
    f = target or legacy_field(packet)
    packet["roles"]["reviews"].append(dict(id="countercheck-"+f["id"], origin=origin,
            target=f["id"], binding=digest(f), known=date, through=ACT, reviewer="desk-P",
            result=result, **{"from":DAY}))


def update_record(packet, **changes):
    item = deepcopy(packet)
    f = legacy_field(item)
    f.update(changes)
    for x in item["roles"]["reviews"]:
        if x["target"] == f["id"]:
            x.update(known=max(f["known"], x["known"]), binding=digest(f))
    return item


def tomorrow(packet):
    item = deepcopy(packet)
    item["roles"]["merchant"]["asOf"] = ACT
    return item


def design(base):
    groups = dict(valid=[], extensions=[], malformed=[])
    clean = initial(base)
    high = initial(base, 6300)
    null = initial(base, None)

    def core(reason, packet, handoff, states, old=YES):
        g = groups["valid"]
        # The written key is intentional, separate from any later computations.
        g.append(dict(id=f"K{len(g)+1:02d}", reason=reason, data=deepcopy(packet),
                      expected=handoff, topics=states, legacy=old))

    core("Lower allocation, each channel separately excluded", clean, YES, "SSS")
    core("The same low allocation with an indirect-purchaser concern",
         vary(clean, "purchaser", finding="covered"), STOP, "BSS")
    core("Remote representation despite the low allocation",
         vary(clean, "remote", finding="covered"), STOP, "SBS")
    core("Other principal or parent requires review at unchanged share",
         vary(clean, "other", finding="covered"), STOP, "SSB")
    core("Exactly half with no resolution of the remote path",
         vary(initial(base, 5000), "remote", finding="uncertain"), ASK, "SOS")
    core("Exactly half with all three express exclusions", initial(base, 5000), YES, "SSS")
    core("Higher allocation, independently confirmed remote concern",
         vary(high, "remote", finding="covered"), STOP, "SBS")
    core("The same higher allocation unresolved",
         vary(high, "remote", finding="uncertain"), ASK, "SOS")
    core("The same higher allocation excluded by stipulated qualified review", high, YES, "SSS")
    core("Zero share does not remove a purchaser objection",
         vary(initial(base, 0), "purchaser", finding="covered"), STOP, "BSS")
    core("Exclusive share with a recorded affirmative finding",
         vary(initial(base, 10000), "remote", finding="covered"), STOP, "SBS")
    core("Missing total-share figure defeats remote exclusion only", null, ASK, "SOS")
    core("Independent parent objection prevails over missing total-share support",
         vary(null, "other", finding="covered"), STOP, "SOB")
    core("No qualified statements", {**clean, "opinions":[]}, ASK, "OOO")
    core("Two opinions cannot resolve a third channel",
         {**clean, "opinions":clean["opinions"][:2]}, ASK, "SSO")
    core("Known positive answer on the last day of validity",
         vary(clean, "remote", **{"from":ACT, "through":ACT}), YES, "SSS")
    controls = deepcopy(clean)
    controls["allocation"].update(periodFrom=ACT, periodThrough=ACT)
    core("Single-day allocation including contemplated action", set_all(controls), YES, "SSS")
    outside = deepcopy(clean)
    outside["allocation"]["periodThrough"] = DAY
    core("Allocation coverage lapses one day before the action", set_all(outside), ASK, "OOO")

    extra = alternate(clean, "purchaser", "covered", "latent-P", known=ACT)
    core("Tomorrow's contrary finding is invisible today", extra, YES, "SSS")
    core("The same objection becomes visible on the decision day", tomorrow(extra), STOP, "XSS")
    core("A private objection cannot contribute to visible review",
         alternate(clean, "remote", "covered", "sealed-R", access="private"), YES, "SSS")
    core("A private exclusion is no affirmative support",
         vary(clean, "other", access="private"), ASK, "SSO")
    core("A missing public answer cannot be supplied from the future",
         vary(clean, "purchaser", known=ACT), ASK, "OSS")
    core("Prospective objection applies after action only",
         alternate(clean, "remote", "covered", "future-R",
                   **{"from":"2026-12-16", "through":"2026-12-31"}), YES, "SSS")
    core("Expired adverse record requires reconciliation despite a live exclusion",
         alternate(clean, "purchaser", "covered", "old-P", through=DAY), ASK, "OSS")
    core("Expired exclusion is neutral beside a live exclusion",
         alternate(clean, "remote", "excluded", "old-R", through=DAY), YES, "SSS")
    core("Expired sole exclusion cannot support action",
         vary(clean, "other", through=DAY), ASK, "SSO")
    core("Current affirmative survives a simultaneous inconsistent exclusion",
         alternate(clean, "other", "covered", "active-X"), STOP, "SSX")

    core("Allocation source also signs the remote exclusion",
         vary(clean, "remote", source=clean["allocation"]["source"]), ASK, "SOS")
    core("A professional origin repeats the underlying role assertion",
         vary(clean, "purchaser", origin=legacy_field(clean)["origin"]), ASK, "OSS")
    core("A professional origin repeats a visible role reviewer",
         vary(clean, "other", origin=clean["roles"]["reviews"][0]["origin"]), ASK, "SSO")
    core("Origin and opinion document identical",
         vary(clean, "remote", origin="letter-remote"), ASK, "SOS")
    core("Unconfirmed qualification cannot supply the only exclusion",
         vary(clean, "other", reviewer="internal-observer"), ASK, "SSO")
    core("A dependent adverse statement still calls for inquiry",
         alternate(clean, "other", "covered", "dependent-X", origin=clean["allocation"]["source"]), ASK, "SSO")
    core("Wrong-scope valid-looking digest on a sole exclusion",
         vary(clean, "purchaser", binding="0"*64), ASK, "OSS")
    core("Claim known before publication cannot support a decision",
         vary(clean, "remote", known="2026-11-18"), ASK, "SOS")

    later = set_all(update_record(clean, known=DAY))
    core("Latest visible field known at the opinion cutoff", later, YES, "SSS")
    core("Exclusion predates the last field despite matching digest",
         vary(later, "other", known=PREV), ASK, "SSO")
    core("Affirmative predates the last field despite matching digest",
         vary(later, "other", known=PREV, finding="covered"), ASK, "SSO")
    changed = update_record(clean, site="NEW-LEDGER-SITE")
    core("Billing source revised and role reviews rebound, prior principal judgments stale",
         changed, ASK, "OOO")
    core("New professional review of the revised role facts", set_all(deepcopy(changed)), YES, "SSS")
    changed_agreement = deepcopy(clean)
    changed_agreement["allocation"]["agreement"] = "agreement-H"
    core("Same share under a changed agreement with prior principal judgments", changed_agreement, ASK, "OOO")
    reordered = deepcopy(clean)
    reordered["roles"]["fields"].reverse()
    reordered["opinions"].reverse()
    core("Only role and opinion presentation order changes", reordered, YES, "SSS")

    additional = deepcopy(clean)
    newfield = {**legacy_field(additional), "id":"field-extra", "known":ACT, "origin":"provider-extra"}
    additional["roles"]["fields"].append(newfield)
    legacy_notice(additional, "clear", date=ACT, target=newfield)
    core("A later corroborating role field does not alter today's scope", additional, YES, "SSS")
    core("Newly visible role field needs fresh principal review", tomorrow(additional), ASK, "OOO")
    core("Fresh opinions on the newly visible role field", set_all(tomorrow(additional), ACT), YES, "SSS")
    relat = deepcopy(clean)
    legacy_notice(relat, "clear", date=ACT, origin="professional-remote")
    core("Unseen old role reviewer cannot alter independence today", relat, YES, "SSS")
    core("Visible reused reviewer origin changes one answer on receipt", tomorrow(relat), ASK, "SOS")

    stop = deepcopy(clean)
    legacy_notice(stop, "stop")
    core("Separate role objection survives every exclusion", stop, STOP, "SSS", STOP)
    core("Independent role objection also survives an unresolved principal",
         vary(stop, "remote", finding="uncertain"), STOP, "SOS", STOP)
    gap = deepcopy(clean)
    key = legacy_field(gap)["id"]
    gap["roles"]["reviews"] = [x for x in gap["roles"]["reviews"] if x["target"] != key]
    core("A gap in the billing role persists", gap, ASK, "SSS", ASK)
    core("A fresh principal concern dominates an independent role question",
         vary(gap, "purchaser", finding="covered"), STOP, "BSS", ASK)

    def ext(reason, packet, test):
        g = groups["extensions"]
        g.append(dict(id=f"E{len(g)+1:02d}", reason=reason, data=packet, test=test))

    # No specific complete old merchant outcome assumed on edited dates or facts.
    early = deepcopy(clean)
    early["roles"]["merchant"]["asOf"] = "2026-11-18"
    ext("One day before the publication floor", early, "outside")
    late = deepcopy(clean)
    late["roles"]["merchant"]["actionDate"] = "2026-12-16"
    for row in late["opinions"]:
        row.update(through="2026-12-16", binding=fingerprint(late))
    ext("Action one day beyond the supported interval", late, "outside")
    missing = deepcopy(clean)
    missing["roles"]["merchant"]["regulatory"]["aggregateTPP"] = None
    ext("Missing technical capacity fact, no updated merchant support", set_all(missing), "no-clear")
    out = deepcopy(clean)
    out["roles"]["merchant"]["regulatory"]["dataCenter"] = False
    ext("Named-use profile removed, no grant of affirmative review", set_all(out), "outside")
    ext("Remote affirmative with a missing share label",
        vary(null, "remote", finding="covered"), "hold")
    ext("An unclear statement competes with a current remote exclusion",
        alternate(clean, "remote", "uncertain", "uncertain-R"), "no-clear")
    ext("Stale adverse opinion attached to the preceding agreement",
        vary(changed_agreement, "remote", finding="covered"), "no-clear")
    x = deepcopy(clean)
    x["roles"]["merchant"]["entities"].reverse()
    ext("Entity array order is expressly part of the reviewed digest", x, "no-clear")

    def bad(reason, packet):
        g = groups["malformed"]
        g.append(dict(id=f"M{len(g)+1:02d}", reason=reason, data=packet))

    bad("Negative share", initial(base, -1))
    bad("Above 100 percent", initial(base, 10001))
    bad("Boolean disguised as a share", initial(base, True))
    bad("Duplicate judgment identifier", {**clean, "opinions":clean["opinions"]+[clean["opinions"][0]]})
    bad("Noncanonical binding", vary(clean, "remote", binding="A"*64))
    bad("Reversed validity", vary(clean, "remote", **{"from":"2026-12-16"}))
    bad("Unexpected opinion key", vary(clean, "remote", topicName="new-topic"))
    bad("Unrecognized topic label", {**clean, "opinions":[dict(clean["opinions"][0], topic="identity")]})
    bad("Unexpected privilege claim", {**clean, "permission":True})
    bad("Unrecognized access", vary(clean, "other", access="outside"))
    bad("Beyond opinion capacity", {**clean,"opinions":[issue(clean, "remote", alias=f"n{i}") for i in range(37)]})
    return groups
