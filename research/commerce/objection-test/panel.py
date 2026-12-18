"""Construct the challenge without importing a candidate or reading old results."""
from copy import deepcopy
from hashlib import sha256
import json
import lzma
import os
from pathlib import Path
import sys

from register import compare, hash_object, scope


HERE = Path(__file__).resolve().parent
SOURCE = Path(os.getenv("WSE_SYNTHETIC_FIXTURE", HERE.parent / "continuation-test" / "permitted.json"))
BASE_SHA = "7fcd6e218d58f52798df556aa377f7183af5789bfc4ab43d61cd22e5a3858dd9"
assert sha256(SOURCE.read_bytes()).hexdigest() == BASE_SHA
BASE = json.loads(SOURCE.read_text())
ARCHIVE = HERE / "panel.jsonl.xz"
R, H, Q, P = "human-review", "hold-proposal", "seek-evidence", "reassess"
CURRENT = {"bare": R, "lost": R, "live": H, "advice": H, "gap": Q, "past": P, "new": R}
ANSWERS = {"C": ("clear", False), "O": ("outstanding", True), "U": ("unavailable", False),
           "D": ("defective", False), "D+": ("defective", True)}
ACTORS = {"object": "custody-canary-a", "challenge": "custody-canary-a",
          "resolve": "analysis-canary-b", "accept": "desk-canary-c"}


def alias(index):
    return sha256(("objection-synthetic-v1-" + str(index)).encode()).hexdigest()[:32]


CASE, CASE_2, A, B, C = [alias(n) for n in range(5)]
PANEL = []


def day(n):
    return f"2026-12-{n:02d}"


def specimen(tag):
    current = dict(version="continuation-file/1", service=deepcopy(BASE), observations=[])
    s = current["service"]
    assert all(r["binding"] == scope(current) for r in s["attestations"])
    if tag == "past":
        s["principal"]["roles"]["merchant"]["asOf"] = day(16)
    if tag == "advice":
        s["principal"]["opinions"][0]["finding"] = "covered"
    if tag == "new":
        s["mandate"]["pool"] = "SLICE-17"
        for row in s["attestations"]:
            row["binding"] = scope(current)
    if tag == "gap":
        s["attestations"] = [r for r in s["attestations"] if r["id"] != "grant"]
    if tag != "bare":
        current["observations"] = [dict(
            id="outside-canary-report", binding=scope(current), role="operator", issuer="operator",
            roots=["outside-canary-root"], known=day(12), expires=day(31),
            access="review" if tag == "live" else "private", launchAccess="absent", opening="absent",
            launches="absent", attachments="present", other="absent", closing="absent",
            **{"from": day(1), "through": day(8)})]
    return current


OLD = BASE["attestations"][0]["binding"]
NEW = scope(specimen("new"))
assert OLD != NEW


def event(act, ticket=A, target=None, binding=None, *, received=14, **changes):
    r = dict(day=day(received), actor=ACTORS[act], act=act, ticket=ticket, target=target,
             binding=binding if binding is not None else OLD if act in ["resolve", "accept"] else None)
    r.update(changes)
    return r


def obj(t=A, **kwargs):
    return event("object", t, **kwargs)


def solve(t=A, **kwargs):
    return event("resolve", t, **kwargs)


def accept(n, t=A, **kwargs):
    return event("accept", t, n, **kwargs)


def reopen(t=A, **kwargs):
    return event("challenge", t, **kwargs)


def closed():
    return [obj(), solve(), accept(2)]


def pair(events=(), *, tag="lost", case=CASE, grant=None, omit=None):
    current = specimen(tag)
    m = current["service"]["principal"]["roles"]["merchant"]
    rows = [dict(seq=i) | r for i, r in enumerate(events, 1)]
    journal = dict(case=case, events=rows)
    authority = dict(version="objection-anchor/1", case=case, order=m["proposal"]["order"],
                     on=m["asOf"], through=max(m["asOf"], m["actionDate"]), permit=True,
                     digest=hash_object(journal), recorder=ACTORS["object"], reviewer=ACTORS["resolve"],
                     owner=ACTORS["accept"])
    authority.update(grant or {})
    packet = dict(version="objection-file/1", current=current,
                  journal=None if omit in ("journal", "both") else journal)
    return packet, None if omit in ("anchor", "both") else authority


def wire(value):
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def record(name, kind, packet, anchor, stdin="none", **other):
    p, a = wire(packet), wire(anchor)
    hp, ha = (sha256(v.encode()).hexdigest() for v in (p, a))
    assert all(r["name"] != name and (r["packetHash"], r["anchorHash"], r["stdin"]) != (hp, ha, stdin)
               for r in PANEL), name
    PANEL.append(dict(name=name, kind=kind, packet=p, anchor=a, packetHash=hp,
                      anchorHash=ha, stdin=stdin, **other))


def case(name, events, state, result, *, tag="lost", group="tickets", exploratory=False,
         stdin="none", reserve=False, **options):
    packet, anchor = pair(events, tag=tag, **options)
    label, stop = ANSWERS[state]
    key = dict(currentHandoff=CURRENT[tag], handoff=result, history=dict(state=label, stop=stop))
    rival = compare(packet, anchor)
    assert rival["register"] == key, (name, rival, key)
    record(name, "assumption" if exploratory else "reserve" if reserve else "main", packet, anchor,
           stdin=stdin, specimen=tag, group=group, key=key, **rival)


def transitions():
    case("clean", [], "C", R, tag="bare", group="flow")
    case("observed", [], "C", H, tag="live", group="flow")
    case("logged-before-loss", [obj()], "O", H, tag="live", group="flow")
    case("after-loss", [obj()], "O", H, group="flow")
    case("no-retained-claim", [], "C", R, group="flow")
    case("pending", [obj(), solve()], "O", H, group="flow")
    case("corrected", closed(), "C", R, group="flow", stdin="packet")
    case("challenged-again", closed() + [reopen()], "O", H, group="flow")
    case("repaired-again", closed() + [reopen(), solve(), accept(5)], "C", R, group="flow")
    case("still-visible", closed(), "C", H, tag="live", group="priority")
    case("different-stop", closed(), "C", H, tag="advice", group="priority")
    case("incomplete-current", closed(), "C", Q, tag="gap", group="priority")
    case("hold-outranks-gap", [obj()], "O", H, tag="gap", group="priority")
    case("past-action", closed(), "C", P, tag="past", group="priority")
    case("hold-outranks-past", [obj()], "O", H, tag="past", group="priority")
    case("past-expired", [obj()], "U", P, tag="past", grant=dict(through=day(15)), group="priority")
    case("past-defect", [reopen()], "D", P, tag="past", group="priority")
    case("live-denied", [obj()], "U", H, tag="live", grant=dict(permit=False), group="priority")
    case("fresh-scope", closed(), "O", H, tag="new", group="scope")
    case("bound-to-future-pool", [obj(), solve(binding=NEW), accept(2, binding=NEW)],
         "O", H, group="scope")
    case("correction-new-scope", closed()+[solve(binding=NEW), accept(4, binding=NEW)],
         "C", R, tag="new", group="scope")
    case("mismatched-disposition", [obj(), solve(), accept(2, binding=NEW)], "D+", H, group="scope")


def tickets():
    case("challenge-original", [obj(), reopen()], "O", H)
    case("challenge-pending", [obj(), solve(), reopen()], "O", H)
    case("pending-after-completion", closed()+[solve()], "O", H)
    case("replace-pending", [obj(), solve(), solve(), accept(3)], "C", R)
    case("simultaneous", [obj(), obj(B), solve(B), solve(), accept(3, B), accept(4)], "C", R)
    case("other-still-open", [obj(), obj(B), solve(), accept(3)], "O", H)
    case("reopen-one", closed()+[obj(B), solve(B), reopen(), accept(5, B)], "O", H)
    case("latest-other-scope", closed()+[solve(binding=NEW), accept(4, binding=NEW)], "O", H)
    case("older-day", [obj(received=11), solve(received=12), accept(2, received=13)], "C", R)
    case("high-water", [obj()]+[reopen() for _ in range(253)]+[solve(), accept(255)],
         "C", R, group="limit")
    case("many-open", [obj(alias(i+10)) for i in range(256)], "O", H, group="limit")


def defects():
    for name, rows in [
        ("approval-twice", closed()+[accept(2)]),
        ("approval-of-old", [obj(), solve(), solve(), accept(2)]),
        ("approval-after-reopen", [obj(), solve(), reopen(), accept(2)]),
        ("approval-wrong-ticket", [obj(), solve(), obj(B), solve(B), accept(4)]),
        ("approval-no-proposal", [obj(), accept(1)]),
        ("approval-self", [obj(), solve(), accept(3)]),
        ("double-opening", closed()+[obj()]),
        ("unrelated-unknown", closed()+[reopen(B)]),
        ("corrupt-first", [solve(C), obj(), solve(), accept(3)]),
        ("bad-reviewer", [obj(), solve(actor=ACTORS["accept"]), accept(2)]),
        ("bad-owner", [obj(), solve(), accept(2, actor=ACTORS["resolve"])]),
        ("bad-recorder-challenge", closed()+[reopen(actor=ACTORS["accept"])]),
        ("duplicate-sequence", [obj(), solve(seq=1), accept(2)]),
        ("gap-in-sequence", [obj(seq=2), solve(seq=3), accept(3, seq=4)]),
        ("sequence-swapped", [solve(seq=2), obj(seq=1), accept(2)]),
        ("date-reverses", [obj(received=13), solve(received=12), accept(2)]),
        ("future-acceptance", [obj(), solve(), accept(2, received=15)]),
        ("future-after-close", closed()+[reopen(received=15)])]:
        case(name, rows, "D+", H, group="defect")
    for name, rows in [
        ("future-only", [obj(received=15)]),
        ("wrong-opener", [obj(actor=ACTORS["accept"])]),
        ("orphan-accept", [accept(256)]),
        ("orphan-claim", [reopen()]),
        ("wrong-and-future", [obj(actor="custody-canary-z"), obj(B, received=15)])]:
        case(name, rows, "D", Q, group="defect")


def boundary():
    for label in ("anchor", "journal", "both"):
        case("absent-" + label, [obj()], "U", Q, omit=label, group="trust",
             stdin="anchor" if label == "both" else "none")
    for name, edit in [
        ("withheld", dict(permit=False)), ("case-does-not-match", dict(case=CASE_2)),
        ("old-order", dict(order="ORDER-CANARY-2")), ("yesterday", dict(on=day(13))),
        ("tomorrow", dict(on=day(15))), ("fails-by-one", dict(through=day(14))),
        ("digest-disagrees", dict(digest="c"*64)), ("same-owner", dict(owner=ACTORS["resolve"])),
        ("same-recorder", dict(recorder=ACTORS["resolve"])),
        ("recorder-accepts", dict(owner=ACTORS["object"]))]:
        case(name, [obj()], "U", Q, grant=edit, group="trust")
    case("forbidden-even-if-closed", closed(), "U", Q, grant=dict(permit=False), group="trust")
    case("forbidden-defect", [obj(), solve(), reopen(), accept(2)], "U", Q,
         grant=dict(permit=False), group="trust")
    case("forbidden-empty", [], "U", Q, grant=dict(permit=False), group="trust")
    case("wrong-receipt", closed()+[reopen()], "U", Q,
         grant=dict(digest=pair(closed())[1]["digest"]), group="trust")


def reserve():
    """Independent expectations for twelve additional situations in four current contexts."""
    for i, tag in enumerate(("bare", "lost", "new", "past")):
        a, b, c = [alias((i+1)*100+j) for j in (1, 2, 3)]
        # Two tickets interleave. The first receives two proposals before closure.
        bound, stale = (NEW, OLD) if tag == "new" else (OLD, NEW)
        head = [obj(a, received=10), obj(b, received=11), solve(b, received=12, binding=stale),
                solve(a, received=12, binding=bound), solve(b, received=13, binding=bound)]
        close = head + [accept(5, b, binding=bound), accept(4, a, binding=bound)]
        third = [obj(c), solve(c, binding=bound), accept(9, c, binding=bound)]
        accept_clean = P if tag == "past" else R
        request = P if tag == "past" else Q
        per_case = [
            ("complete", close, "C", accept_clean, {}),
            ("three-closed", close+third, "C", accept_clean, {}),
            ("third-pending", close+third[:2], "O", H, {}),
            ("first-challenged", close+[reopen(a)]+third[:2]+[accept(10, c, binding=bound)], "O", H, {}),
            ("new-scope", close+[solve(a, binding=stale), accept(8, a, binding=stale)], "O", H, {}),
            ("prior-replaced", head+[accept(3, b, binding=stale), accept(4, a, binding=bound)], "D+", H, {}),
            ("late-gap", close+third+[reopen(a, seq=12)], "D+", H, {}),
            ("unopened", [solve(a, binding=bound), accept(1, a, binding=bound)], "D", request, {}),
            ("wrong-role", [obj(a, actor=ACTORS["resolve"]), reopen(a)], "D", request, {}),
            ("closed-refused", close+third, "U", request, {"grant": dict(permit=False)}),
            ("mixed-refused", close+[reopen(b), accept(5, b, binding=bound)], "U", request,
             {"grant": dict(through=day(12))}),
            ("pending-unverified", close+third[:2], "U", request, {"omit": "anchor"})]
        for j, (label, rows, status, result, options) in enumerate(per_case):
            case("reserve-" + tag + "-" + label, rows, status, result, tag=tag, group=label,
                 case=alias(800+i), reserve=True, stdin=("none", "anchor", "packet")[j%3], **options)


def assumptions():
    case("archived-clear", closed(), "C", R, case=CASE_2, exploratory=True, group="rollback")
    case("current-contested", closed()+[reopen()], "O", H, case=CASE_2,
         exploratory=True, group="rollback")
    case("updated-anchor-old-journal", closed(), "U", Q, case=CASE_2, exploratory=True,
         grant=dict(digest=pair(closed()+[reopen()], case=CASE_2)[1]["digest"]), group="rollback")
    case("empty-new-alias", [], "C", R, case=alias(900), exploratory=True, group="fork")
    case("unreported-agency", closed(), "C", R, case=alias(901), exploratory=True, group="collusion")


def invalid():
    def bad(name, p, a, stdin="none"):
        record(name, "invalid", p, a, stdin=stdin, key="reject")
    for name, change in [
        ("bool-index", {"seq": True}), ("above-limit", {"seq": 257}), ("float-index", {"seq": 1.0}),
        ("unknown-act", {"act": "remit"}), ("bad-ticket", {"ticket": "A"*32}),
        ("non-null-target", {"target": 1}), ("non-null-binding", {"binding": OLD}),
        ("invalid-day", {"day": "2026-02-29"}), ("unsafe-actor", {"actor": "has spaces"}),
        ("extra-source", {"source": "must-not-store"})]:
        p, a = pair([obj()])
        p["journal"]["events"][0].update(change)
        a["digest"] = hash_object(p["journal"])
        bad(name, p, a)
    for name, change in [
        ("missing-target", {"target": None}), ("bool-target", {"target": True}),
        ("bad-binding", {"binding": OLD[:-1]})]:
        p, a = pair(closed())
        p["journal"]["events"][2].update(change)
        a["digest"] = hash_object(p["journal"])
        bad(name, p, a)
    for name, change in [
        ("not-boolean", {"permit": 1}), ("invalid-case", {"case": CASE[:-1]}),
        ("wrong-hex", {"digest": "X"*64}), ("extra-authority", {"release": True})]:
        bad(name, *pair([obj()], grant=change))
    p, a = pair([obj()])
    bad("duplicate-key", p, wire(a).replace('"permit":true', '"permit":false,"permit":true'))
    bad("unexpected-envelope", p | {"override": True}, a)
    bad("wrong-version", p | {"version": "objection-file/2"}, a)
    bad("malformed-under-denial", p | {"journal": {"case": CASE, "events": None}},
        a | {"permit": False})
    bad("over-limit", *pair([obj(alias(i+1000)) for i in range(257)]))
    bad("double-stdin", p, a, stdin="both")
    p["current"]["observations"][0].pop("opening")
    bad("hidden-current-malformed", p, a)


if __name__ == "__main__":
    for generate in transitions, tickets, defects, boundary, assumptions, invalid, reserve:
        generate()
    data = b"".join((wire(r)+"\n").encode() for r in PANEL)
    if sys.argv[1:] == ["--freeze"]:
        with lzma.open(ARCHIVE, "xb", preset=3) as f:
            f.write(data)
    elif sys.argv[1:]:
        raise SystemExit("Run without arguments to verify or use --freeze once to create.")
    assert lzma.decompress(ARCHIVE.read_bytes()) == data
    print(len(PANEL), "inputs. Uncompressed SHA-256", sha256(data).hexdigest())
