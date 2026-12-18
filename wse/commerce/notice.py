"""Dated delivery and resolution of a fictional distribution exception.

Both desk views are local and confidential. Only receipt is a candidate extract.
The approved synthetic register, ordered clocks and separate roles are assumptions.
No live messaging, signature service, authority or execution.
"""
from __future__ import annotations

from pathlib import Path
from hashlib import sha256
import json

from . import engine, kernel, library
from .wire import canonical, clean, day, exact, need, sha, token, unique

VERSION = "distribution-notice/1"
FIRST, DEADLINE = "2026-12-01", "2026-12-15"
ACTORS = ("exporter", "distributor")
PURPOSE = "distribution-review"
SENDER, RECIPIENT = "maker", "reseller"
REGISTER = Path(__file__).resolve().parents[2] / "research/commerce/notice/pins.json"
PIN = "778f34b450d4e138b9fd37517db7ed6c69105407d65efde0828fcd1b25dde1d6"
# Assigned once by the local exercise custodian, separately from message bytes
# and internal identifiers. No two agreement scopes share a request namespace.
# The opaque aliases are routing labels, never secret credentials.
AGREEMENTS = {
    "74cb079af166bd5359555367dd1ed777ad35d9c1f78b32f0b4a73565f37e3895": "4d46897a199b252c",
    "041e41d215bf4d451a879332981e4a2a85ebd38083671cc7d75734bfa4dd9c25": "28abad19a9edfd8c",
}
CASES = {
    "sent": ("The exporter sends a stop", "出口商已發出暫停通知"),
    "delivered": ("The notice reaches the authorized inbox", "通知已送達獲授權的信箱"),
    "acknowledged": ("The distributor confirms receipt", "經銷商已確認收悉"),
    "complete": ("Both desks have all required records", "雙方均已取得必要紀錄"),
    "asserted": ("The distributor closes its own task", "經銷商自行宣告結案"),
    "corrected": ("A false alarm is resolved on 15 December", "12 月 15 日釐清誤報"),
    "late": ("The final check comes one day late", "結案覆核晚了一天"),
    "stale": ("An old opinion arrives with the correction", "舊意見隨更正通知送達"),
    "other-stop": ("A second stop remains in effect", "另一次暫停仍有效"),
    "omitted": ("A new dispatch has no matching record", "新發送項目缺少對應紀錄"),
    "impostor": ("An unrecognized sender claims clearance", "身分未確認的發件人聲稱已釐清"),
    "no-grant": ("Dispatch without permission to inspect", "已發送，但未授權查閱"),
    "revoked": ("Access ends after acknowledgement", "確認收悉後查閱權遭撤銷"),
    "expired": ("Access expires before commitment", "查閱權在承諾日前到期"),
    "retained": ("An internal stop outlasts access", "查閱權終止，內部暫停仍有效"),
    "withdrawn": ("The verifier withdraws an opinion", "查核人撤回意見"),
    "reused": ("An old acknowledgement is reused", "重複使用舊的收悉紀錄"),
    "changed-user": ("The order names a new user", "訂單改列新的使用者"),
    "merchant-hold": ("The local end-use check still conflicts", "本地用途查核仍有矛盾"),
    "hidden": ("Control · a new concern goes unreported", "對照組｜新問題無人通報"),
    "hidden-withdrawal": ("Control · withdrawal goes unreported", "對照組｜撤回意見無人通報"),
}

# These are deliberately separate authorities in the test register. The inbox
# records arrival, the recipient acknowledges and a distinct officer disposes.
AUTHORITY = dict(dispatch=SENDER, grant="rights-office", delivery="inbox",
                 acknowledgement=RECIPIENT, verification="field-examiner",
                 disposition="reseller-officer", closure="docket-reviewer")
CHAIN = ("dispatch", "delivery", "acknowledgement", "verification", "disposition", "closure")
VALUES = dict(dispatch=("clear", "stop", "correction"), grant=("granted",),
              delivery=("delivered",), acknowledgement=("received",),
              verification=("confirmed", "stop"), disposition=("ready", "stop"),
              closure=("checked", "stop"))
STAGES = ("dispatch", "grant", *CHAIN[1:])
FIELDS = ("step", "by", "scope", "request", "to", "purpose", "action",
          "on", "known", "through", "withdrawn", "value", "corrects")


def _date(n):
    return f"2026-12-{n:02d}"


def _packet(name, on):
    source = {"changed-user": "changed-user", "merchant-hold": "opposed"}.get(name, "export")
    return {**library.case(source), "asOf": on}


def _scope(p):
    # The legal/evidence checks are still recomputed separately by the merchant.
    return sha([VERSION, SENDER, RECIPIENT, PURPOSE,
                {k: p[k] for k in ("version", "policyId", "action", "actionDate",
                                   "proposal", "entities", "terms")}])


def _request(scope, number):
    need(scope in AGREEMENTS and len(set(AGREEMENTS.values())) == len(AGREEMENTS),
         "agreement has no unique request namespace")
    return f"{AGREEMENTS[scope]}-{number}"


def _message(scope, number, start, value, last="closure", corrects=None):
    request = _request(scope, number)
    events = []
    for step in STAGES:
        issued = _date(start + (CHAIN.index(step) if step != "grant" else 0))
        events.append(dict(step=step, by=AUTHORITY[step], scope=scope, request=request,
                           to=RECIPIENT, purpose=PURPOSE, action="export", on=issued, known=issued,
                           through=DEADLINE, withdrawn=None, value=value if step == "dispatch" else VALUES[step][0],
                           corrects=corrects if step == "dispatch" else None))
        if step == last:
            break
    return dict(request=request, sent=_date(start), events=events)


def register(name):
    """Reconstruct an authored exercise. The register is internal, never a recipient record."""
    need(type(name) is str and name in CASES, "unknown notice exercise")
    # Keep the original documents if the proposed user changes.
    scope = _scope(_packet("export" if name == "changed-user" else name, FIRST))
    path = {"sent": "grant", "delivered": "delivery", "acknowledged": "acknowledgement",
            "retained": "acknowledgement", "no-grant": "delivery"}
    correcting = name in {"corrected", "late", "stale", "other-stop", "reused"}
    stop = correcting or name in path
    first = _message(scope, 1, 2, "stop" if stop else "clear",
                     path.get(name, "acknowledgement" if correcting else "closure"))
    entries = [first]
    if name == "other-stop":
        entries.append(_message(scope, 2, 6, "stop", "acknowledgement"))
    if correcting:
        entries.append(_message(scope, len(entries) + 1, 10, "correction", corrects=first["request"]))
    if name == "omitted":
        entries.append(dict(request=_request(scope, 2), sent=_date(10), events=[]))
    rows = {r["step"]: r for r in entries[-1]["events"]}
    if name == "asserted":
        rows["closure"]["by"] = AUTHORITY["disposition"]
    elif name == "impostor":
        rows["dispatch"]["by"] = "other-sender"
    elif name == "no-grant":
        entries[-1]["events"].remove(rows["grant"])
    elif name in {"revoked", "retained"}:
        rows["grant"]["withdrawn"] = _date(12)
    elif name == "expired":
        rows["grant"]["through"] = _date(14)
    elif name == "withdrawn":
        rows["verification"]["withdrawn"] = _date(12)
    elif name == "reused":
        rows["acknowledgement"]["request"] = first["request"]
    elif name == "stale":
        rows["verification"]["on"] = _date(9)
    elif name == "late":
        rows["closure"].update(on=_date(16), known=_date(16), through=_date(16))
    # 'complete', 'hidden' and 'hidden-withdrawal' deliberately yield identical registers.
    return dict(version=VERSION, scope=scope, entries=entries)


def _validate(book):
    exact(clean(book), ("version", "scope", "entries"), "notice register")
    need(book["version"] == VERSION, "wrong agreement")
    token(book["scope"], "subject")
    indexed = unique(book["entries"], "notice request", 16, "request")
    last = FIRST
    for number, entry in enumerate(indexed.values(), 1):
        exact(entry, ("request", "sent", "events"), "communication index")
        need(entry["request"] == _request(book["scope"], number), "wrong agreement or serial")
        sent = day(entry["sent"])
        need(sent > last, "expected ordered dispatch dates")
        last = sent
        for step, event in unique(entry["events"], "notice task", len(STAGES), "step").items():
            exact(event, FIELDS, "notice task")
            need(step in VALUES and event["value"] in VALUES[step], "unknown notice task or value")
            for k in ("by", "scope", "request", "to", "purpose", "action"):
                token(event[k], k)
            if event["corrects"] is not None:
                token(event["corrects"], "predecessor")
                need(step == "dispatch" and event["value"] == "correction", "unexpected correction")
            need(day(event["on"]) <= day(event["known"]) and event["on"] <= day(event["through"]),
                 "impossible notice date")
            if event["withdrawn"] is not None:
                need(day(event["withdrawn"]) >= event["known"], "withdrawal before entry")


def _authenticated(name, book):
    raw = REGISTER.read_bytes()
    need(sha256(raw).hexdigest() == PIN, "changed exercise trust register")
    expected = json.loads(raw)
    need(type(name) is str and name in CASES and name in expected, "unrecognized notice")
    _validate(book)
    need(sha(book) == expected[name], "register differs from independent reference")


def _active(event, on):
    return bool(event and event["known"] <= on <= event["through"] and
                (not event["withdrawn"] or event["withdrawn"] > on))


def _entry_view(entry, scope, matches, actor, on):
    """The content-free index never supplies the missing document.

    A grant must already cover delivery, including its date of recording.
    Unknown, future and expired originals never appear in the admitted facts.
    The desk keeps its own pause separately if the original becomes inaccessible.
    """
    request, sent = entry["request"], entry["sent"]
    valid = {r["step"]: r for r in entry["events"] if r["known"] <= on and
             r["by"] == AUTHORITY[r["step"]] and r["request"] == request and
             r["scope"] == scope and r["purpose"] == PURPOSE and r["to"] == RECIPIENT and
             r["action"] == "export"}
    message, grant, arrival = (valid.get(k) for k in ("dispatch", "grant", "delivery"))
    if message and message["on"] != sent:
        message = None
        del valid["dispatch"]
    arrived = bool(arrival and message and grant and
                   max(message["known"], grant["known"]) < arrival["on"] and
                   all(_active(r, arrival["known"]) for r in (message, grant, arrival)))

    def readable(d):
        return bool(arrived and all(_active(r, d) for r in (message, grant, arrival)))

    records, retained = {}, False
    for step, r in valid.items():
        own = step == "grant" or (step == "dispatch" and actor == "exporter")
        if matches and (own or readable(on)) and _active(r, on):
            records[step] = {k: r[k] for k in ("on", "known", "through", "value", "corrects")}
        elif r["value"] == "stop":
            # First permitted knowledge, not a later authorization of an old reading.
            known = r["known"] if own or not arrived else max(arrival["known"], r["known"])
            if (own or readable(known)) and _active(r, known):
                retained = True
    return dict(request=request, sent=sent, records=records, retained=retained)


def _project(book, packet, on, actor):
    need(actor in ACTORS and FIRST <= day(on) <= DEADLINE, "outside the notice exercise")
    p = packet["proposal"]
    matches = (book["scope"] == _scope(packet) and packet["action"] == "export" and
               packet["actionDate"] == DEADLINE and p["roles"]["seller"] == SENDER and
               p["roles"]["consignee"] == RECIPIENT and p["roles"]["buyer"] == RECIPIENT)
    entries = [_entry_view(e, book["scope"], matches, actor, on)
               for e in book["entries"] if e["sent"] <= on]
    return dict(asOf=on, actor=actor, matches=matches, entries=entries)


def _stages(slot):
    """Concurrent grant, then strictly ordered records. Dates are daily, without intraday clocks."""
    rows = slot["records"]
    good = {step: step in rows and rows[step]["through"] >= DEADLINE for step in STAGES}
    prior = slot["sent"]
    for step in CHAIN:
        if good[step]:
            date = rows[step]["on"]
            good[step] = date == prior if step == "dispatch" else date > prior
        if step == "delivery":
            good[step] &= good["grant"]
        if not good[step]:
            # A later favorable result cannot stand in for a missing prerequisite.
            for later in CHAIN[CHAIN.index(step)+1:]:
                good[later] = False
            break
        prior = rows[step]["known"]
    return good


def _agreement(view):
    slots, proved, stops, replaced = {}, {}, set(), set()
    # Each correction addresses one original alert. A second stop cannot disappear
    # merely because a later file is favorable or repeats a request.
    for slot in view["entries"]:
        key, rows = slot["request"], slot["records"]
        status = _stages(slot)
        if slot["retained"]:
            stops.add((key, "local"))
        stops.update((key, k) for k, r in rows.items() if r["value"] == "stop")
        dispatch = rows.get("dispatch", {})
        if dispatch.get("value") == "correction":
            old = dispatch["corrects"]
            linked = (old in slots and (old, "dispatch") in stops and
                      proved[old]["acknowledgement"] and
                      slots[old]["records"]["acknowledgement"]["known"] < dispatch["on"])
            if not linked:
                status["closure"] = False
            elif status["closure"] and not any(k == key for k, _ in stops):
                stops.remove((old, "dispatch"))
                replaced.add(old)
        slots[key], proved[key] = slot, status
    latest = next(reversed(slots), None)
    stages = proved.get(latest, dict.fromkeys(STAGES, False))
    # Unmatched earlier tasks still count, even if the latest task was satisfied.
    earlier = [k for k in slots if k != latest and k not in replaced and not proved[k]["closure"]]
    checks = dict(request=view["matches"] and latest is not None, **stages, history=not earlier)
    return checks, sorted({k for k, _ in stops}), earlier


def _receipt(slot):
    if not slot or "delivery" not in slot["records"]:
        return None
    rows = slot["records"]
    message = rows["dispatch"]
    return dict(request=slot["request"], issuer=SENDER, recipient=RECIPIENT, purpose=PURPOSE,
                action="export", notice="routine" if message["value"] == "clear" else message["value"],
                corrects=message["corrects"],
                received=rows["delivery"]["known"])


TASKS = {
    "request": ("register", "Match this request to the current order and parties.",
                "向登錄人核對本次請求、訂單及當事人。"),
    "dispatch": ("maker", "Obtain the authenticated communication for this request.",
                 "請出口商提供本次請求所對應且經驗證的通知。"),
    "grant": ("rights-office", "Check permission for this recipient and purpose through commitment.",
              "請權限主管核對收件人、查閱目的及承諾日的權限。"),
    "delivery": ("inbox", "Ask the authorized inbox for dated delivery evidence.",
                 "請獲授權的收件單位提供具日期的送達紀錄。"),
    "acknowledgement": ("reseller", "Ask the distributor to acknowledge this exact notice.",
                        "請經銷商另行確認收悉這一份通知。"),
    "verification": ("field-examiner", "Obtain an independent check after acknowledgement.",
                     "確認收悉後，請獨立查核人重新查證。"),
    "disposition": ("reseller-officer", "Obtain the distributor officer’s dated disposition.",
                    "請經銷商的權責人員留下具日期的處置紀錄。"),
    "closure": ("docket-reviewer", "Check the chain and obtain a separate closure record.",
                "請另一名覆核人核對歷程及更正關係，留下結案紀錄。"),
    "history": ("register", "Resolve the earlier unmatched request.", "請登錄人釐清先前未結的請求。"),
    "stops": ("review-lead", "Keep the local pause until each stop has been resolved.",
              "請覆核主管逐一釐清暫停原因。在此之前維持暫停。"),
    "merchant": ("merchant-desk", "Review the existing export findings separately.",
                 "請商務審查人員另行檢視既有出口查核結果。"),
}
LIMITS = (
    ("Synthetic internal review of a voluntary agreement. No shipment, execution or permission.",
     "自願協議的虛構內部審查。無權出貨、執行或授權。"),
    ("Trust is limited to the test register, named roles, clocks and grant records. A receipt cannot prove conduct.",
     "僅在測試登錄簿中採信指定角色、時間與權限紀錄。收悉紀錄無法證明實際行為。"),
    ("Unreported notices and withdrawals remain invisible. A separate local retention right is assumed for holds.",
     "未通報的通知或撤回仍不可見。假設內部另有保留暫停狀態的權限。"),
    ("Keep the full report local. The small receipt is for this recipient, purpose and request only.",
     "完整報告只供內部使用。簡式收件紀錄限指定收件人、目的及本次請求使用。"),
)


def _result(view, merchant):
    checks, stops, earlier = _agreement(view)
    states = {k: "supported" if v else "open" for k, v in checks.items()}
    states["stops"] = "block" if stops else "supported"
    states["merchant"] = {"hold-proposal": "block", "seek-evidence": "open",
                          "human-review": "supported"}[merchant["handoff"]]
    tasks = [dict(id=k, state=states[k], owner=owner, en=en, zh=zh)
             for k, (owner, en, zh) in TASKS.items()]
    handoff, permissions = kernel.route(tasks, False)
    need(not any(permissions.values()) and merchant["permissions"] == permissions, "unexpected authority")
    latest = view["entries"][-1] if view["entries"] else None
    key = latest["request"] if latest else None
    pending = [t for t in tasks if t["state"] != "supported"]
    if view["actor"] == "distributor" and latest and "delivery" not in latest["records"]:
        # Missing delivery gives the recipient no basis to judge the sender or alert.
        pending = [t for t in pending if t["id"] != "dispatch"]
    challenge = None
    if pending:
        first = pending[0]
        which = {"history": earlier, "stops": stops}.get(first["id"], [key])
        challenge = dict(first, request=which[0])
    result = dict(version=VERSION, asOf=view["asOf"], actionDate=DEADLINE, actor=view["actor"],
                  key=key, handoff=handoff, permissions=permissions, agreementSteps=tasks,
                  merchantDigest=merchant["digest"], merchant=merchant, receipt=_receipt(latest),
                  stops=stops, earlier=earlier, challenge=challenge, limits=[e for e, _ in LIMITS],
                  limitsZh=[z for _, z in LIMITS])
    result["digest"] = sha(result)
    return clean(result)


def review(name, book, on=DEADLINE, actor="exporter"):
    """Only separately pinned local records can be replayed. No caller-supplied merchant decision."""
    _authenticated(name, book)
    packet = _packet(name, on)
    view = _project(book, packet, on, actor)
    return _result(view, engine.evaluate(packet))


def demo(name, on=DEADLINE, actor="exporter"):
    return review(name, register(name), on, actor)


def check_receipt(name, receipt, *, on, request, recipient, purpose, used):
    """Match an extract to a separately expected challenge in the current trusted file.

    The custodian supplies the spent requests. This read-only comparison neither
    authenticates the presenter, spends a challenge nor proves acknowledgement or closure.
    """
    token(request, "challenge")
    need(recipient == RECIPIENT and purpose == PURPOSE, "different recipient or purpose")
    need(type(used) in (set, tuple, list) and request not in used, "missing or spent challenge")
    current = demo(name, on, "distributor")["receipt"]
    need(current is not None and current["request"] == request and
         canonical(clean(receipt)) == canonical(current), "no matching current receipt")
    return True
