"""Generate and audit synthetic black-box inputs without reading candidate output."""
from copy import deepcopy
from hashlib import sha256
from itertools import product
import json
import lzma
from pathlib import Path
import sys

from register import FIELDS, HISTORIES, binding, canonical, dates, digest, evaluate, principal_context

HERE = Path(__file__).resolve().parent
BASE = json.loads((HERE / "permitted.json").read_bytes())
assert all(row["binding"] == binding(BASE) for row in BASE["attestations"])
DATE = lambda day: f"2026-12-{day:02}"
A, P, U = "absent", "present", "unknown"
H, Q, S = "human-review", "seek-evidence", "hold-proposal"
STATES = dict(Y="supported", N="open", B="block", C="conflict")
ARCHIVE = HERE / "blind.jsonl.xz"
PANEL = []
INDEX = set()


def row(role="operator", ident=None, **changes):
    origin = next(x for x in BASE["attestations"] if x["topic"] == "service" and x["role"] == role)
    result = {k: deepcopy(v) for k, v in origin.items() if k not in ("topic", "finding")}
    result.update(id=ident or ("opal" if role == "operator" else "reed"))
    result.update(dict.fromkeys(FIELDS, A))
    result.update(changes)
    return result


def witness(**changes):
    return row("reviewer", **changes)


def span(start, end):
    return {"from": DATE(start), "through": DATE(end)}


def doc(*rows, direct=()):
    s = deepcopy(BASE)
    s["attestations"] = [r for r in s["attestations"] if r["topic"] != "service" or r["id"] in direct]
    return dict(version="continuation-file/1", service=s, observations=list(rows))


def fully_direct(*rows):
    return doc(*rows, direct=("delivery", "assurance"))


def pair():
    return doc(row(), witness())


def direct(d, label):
    return next(r for r in d["service"]["attestations"] if r["id"] == label)


def resign(d):
    s = d["service"]
    for item in s["attestations"] + d["observations"]:
        item["binding"] = binding(s)
    for opinion in s["principal"]["opinions"]:
        opinion["binding"] = digest(principal_context(s["principal"]))
    return d


def reduction(r):
    if P in [r[f] for f in FIELDS[1:]]:
        return "exception"
    if all(r[f] == A for f in FIELDS[1:-1]):
        return "confirmed"
    return "unknown"


def keep(name, group, wire, **details):
    assert name not in INDEX
    INDEX.add(name)
    PANEL.append(dict(name=name, group=group, wire=wire, sha256=sha256(wire.encode()).hexdigest(), **details))


def admit(name, d, service="Y", rights="Y", *, group="control", bad=(), gaps=None,
          right_gaps=None, upstream=H, matched=True, twin=None, dispute=None, wire=None):
    """Hand keys for the two topics. Derive missing sets only from the keyed days."""
    s = d["service"]
    schedule = dates(s["mandate"]["start"], s["mandate"]["end"])
    bad = {bad} if isinstance(bad, str) else set(bad)
    visible = {r["id"]: reduction(r) for r in d["observations"] if r["access"] == "review"
               and r["known"] <= s["principal"]["roles"]["merchant"]["asOf"]}
    expected = dict(matched=matched, prior=upstream, observations=visible)
    for topic, letter, lack in [("rights", rights, right_gaps), ("service", service, gaps)]:
        if lack is None:
            missing = sorted(schedule) if letter in "NB" else []
        else:
            missing = sorted(DATE(day) for day in lack)
        exceptions = {r["id"]: [r["from"], r["through"]]
                      for r in s["attestations"] + d["observations"]
                      if r["id"] in bad and r.get("topic", "service") == topic}
        assert bool(exceptions) == (letter in "BC")
        expected[topic] = dict(state=STATES[letter], missing=missing, exceptions=exceptions)
    expected["handoff"] = (S if bad or upstream == S else H
                           if rights == service == "Y" and upstream == H else Q)
    register = evaluate(d)
    if not dispute:
        assert register == expected, (name, register, expected)
    keep(name, group, canonical(d) if wire is None else wire,
         kind="domain-probe" if dispute else "decision", expected=expected,
         register=register, removal=evaluate(d, removal=True), twin=twin, dispute=dispute)


def invalid(name, d, *, probe=None):
    keep(name, "format", d if isinstance(d, str) else canonical(d), expected="reject",
         kind="format-probe" if probe else "invalid", dispute=probe)


def controls():
    admit("no-service", doc(), "N")
    admit("ordinary", pair())
    admit("direct-only", fully_direct())
    admit("mixed-reviewer", doc(witness(), direct=("delivery",)))
    admit("mixed-operator", doc(row(), direct=("assurance",)))
    admit("operator-only", doc(row()), "N")
    admit("reviewer-only", doc(witness()), "N")
    admit("two-reviewers", doc(witness(), witness(ident="extra", issuer="lab", roots=["ind"])), "N")
    admit("redundant-incomplete", fully_direct(row(other=U), witness(opening=U)))
    admit("reversed-order", doc(witness(), row()))
    admit("all-current-limits", doc(row(known=DATE(14), expires=DATE(15)),
                                   witness(known=DATE(14), expires=DATE(15))))
    admit("no-new-access-alone", doc(row(**dict.fromkeys(FIELDS[1:], U)),
                                     witness(**dict.fromkeys(FIELDS[1:], U))), "N", group="misleading")
    admit("unobserved-entry", doc(row(attachments=U), witness(attachments=U)), "N", group="misleading")
    admit("silent-remainder", doc(row(other=U), witness(other=U)), "N", group="misleading")
    admit("unknown-start", doc(row(opening=U), witness(opening=U)), "N", group="misleading")
    admit("unknown-launch", doc(row(launches=U), witness(launches=U)), "N", group="misleading")
    admit("complement", doc(row(opening=U), row(ident="bis", other=U), witness()), "N", group="misleading")
    admit("two-qualifications", doc(row(), witness(opening=U), witness(ident="diff", attachments=U)),
          "N", group="misleading")
    for perm, closing in product((A, P, U), (A, U)):
        if perm == closing == A:  # already ordinary
            continue
        admit("complete-" + perm + "-" + closing,
              doc(row(launchAccess=perm, closing=closing), witness(launchAccess=perm, closing=closing)),
              group="control")
    for field in FIELDS[1:]:
        for perm in (A, P, U):
            admit("counter-" + field + "-" + perm, doc(row(launchAccess=perm, **{field: P}), witness()),
                  "B", bad="opal", group="admission")
        admit("reviewer-" + field, doc(witness(**{field: P})), "B", bad="reed", group="admission")
        admit("unresolved-" + field, doc(witness(**(dict.fromkeys(FIELDS, U) | {field: P}))),
              "B", bad="reed", group="admission")
    admit("retained-then-gone", doc(row(opening=P, closing=A, launches=A, attachments=A, other=A)),
          "B", bad="opal", group="admission")
    admit("idle-until-close", doc(row(opening=P, closing=P)), "B", bad="opal", group="admission")
    admit("contrary-to-direct", fully_direct(row(launches=P), witness(attachments=P)), "C",
          bad=["opal", "reed"], group="contrary")
    d = pair()
    direct(d, "inventory")["finding"] = "exception"
    admit("device-contrary", d, group="contrary")
    d = doc(row(), witness(), direct=("delivery",))
    direct(d, "delivery").update(finding="exception", expires=DATE(11))
    admit("historical-direct", d, "C", bad="delivery", group="contrary")
    d = pair()
    direct(d, "counterpart")["finding"] = "unknown"
    admit("rights-unseen", d, "Y", "N", group="rights")
    d = doc(row(attachments=P), witness())
    direct(d, "counterpart")["finding"] = "unknown"
    admit("rights-gap-stop", d, "B", "N", bad="opal", group="rights")
    d = pair()
    direct(d, "grant")["finding"] = "exception"
    admit("idle-right", d, "Y", "B", bad="grant", group="rights")
    d = pair()
    direct(d, "counterpart")["issuer"] = "customer"
    admit("interested-right", d, "Y", "N", group="rights")
    d = pair()
    d["service"]["attestations"].append(dict(direct(d, "grant"), id="rival", finding="exception"))
    admit("competing-right", d, "Y", "C", bad="rival", group="rights")
    d = pair()
    direct(d, "grant")["through"] = DATE(7)
    admit("rights-last-day", d, "Y", "N", right_gaps=[8], group="rights")
    d = doc(row(other=P), witness())
    direct(d, "grant")["finding"] = "exception"
    admit("both-adverse", d, "B", "B", bad=["grant", "opal"], group="rights")


def census():
    bins = {}
    for index, fields in enumerate(product((U, A, P), repeat=6)):
        obs = row(ident=f"obs-{index:03}", **dict(zip(FIELDS, fields)))
        key = "impossible" if HISTORIES[fields][1] == 0 else reduction(obs)
        assert HISTORIES[fields][0] == reduction(obs)
        bins.setdefault(key, []).append(obs)
    assert {k: len(v) for k, v in bins.items()} == {
        "exception": 630, "confirmed": 6, "impossible": 3, "unknown": 90}
    for key, bank in bins.items():
        for offset in range(0, len(bank), 64):
            part = bank[offset:offset+64]
            state = {"confirmed": "Y", "unknown": "N"}.get(key, "B")
            admit(f"codes-{key}-{offset:03}", doc(*part, direct=("assurance",)), state,
                  group="codes", bad=[r["id"] for r in part] if state == "B" else ())


def independence():
    for who in ("customer", "owner", "bank", "reseller", "operator", "maker", "affiliate",
                "intake", "package", "resource-client", "G-M", "G-H", "G-intake", "G-C", "G-O"):
        admit("issuer-" + who, doc(row(), witness(issuer=who)), "N", group="interests")
        admit("origin-" + who, doc(row(), witness(roots=["market", who])), "N", group="interests")
        if who != "operator":
            admit("contrary-" + who, doc(witness(issuer=who, other=P)),
                  "B", bad="reed", group="interests")
    admit("one-neutral", doc(row(), witness(issuer="customer"),
                             witness(ident="independent", issuer="office")), group="interests")
    admit("origin-overlap", doc(row(roots=["t1", "t2"]), witness(roots=["t3", "t1"])),
          "N", group="origins")
    admit("issuer-is-root", doc(row(roots=["assurance-office"]), witness()), "N", group="origins")
    admit("one-clean-route", doc(row(roots=["t1"]), row(ident="clean", roots=["t2"]),
                                  witness(roots=["t1"])), group="origins")
    admit("shared-but-adverse", doc(row(roots=["t1"]), witness(roots=["t1"], other=P)),
          "B", bad="reed", group="origins")
    admit("wrong-operator", doc(row(issuer="office"), witness()), "N", group="origins")
    admit("unsupported-objector", fully_direct(row(issuer="stranger", launches=P)), group="origins")
    admit("eight-independent", doc(row(roots=[f"au-{i}" for i in range(8)]),
                                    witness(roots=[f"bu-{i}" for i in range(8)])), group="origins")
    admit("eighth-shared", doc(row(roots=["z"]), witness(roots=[f"bu-{i}" for i in range(7)] + ["z"])),
          "N", group="origins")
    admit("same-unrecognized", doc(row(), witness(issuer="office", roots=["office"])),
          group="origins")
    admit("self-adverse", fully_direct(witness(issuer="operator", closing=P)), "C", bad="reed",
          group="contest", dispute="Operator claiming reviewer status. Treat disclosed harm conservatively.")
    admit("unused-entity", doc(row(), witness(issuer="backup")), group="contest",
          dispute="An entity on file with no order role, assignment or common declared group.")


def calendar():
    admit("partition", doc(row(**span(1, 3), known=DATE(4)), row(ident="tail", **span(4, 8)),
                           witness(**span(1, 6)), witness(ident="late", **span(7, 8))), group="interval")
    admit("hole", doc(row(**span(1, 3)), row(ident="tail", **span(5, 8)), witness()),
          "N", gaps=[4], group="interval")
    admit("no-coincidence", doc(row(**span(1, 4)), witness(**span(5, 8))), "N", group="interval")
    admit("overlap", doc(row(**span(1, 5)), witness(**span(4, 8))), "N",
          gaps=[1, 2, 3, 6, 7, 8], group="interval")
    admit("rotating-roots", doc(row(roots=["u"], **span(1, 4)), row(ident="end", roots=["v"], **span(5, 8)),
                                witness(roots=["v"], **span(1, 4)), witness(ident="back", roots=["u"], **span(5, 8))),
          group="interval")
    admit("partial-dependence", doc(row(roots=["u"]), witness(roots=["v"], **span(1, 4)),
                                   witness(ident="back", roots=["u"], **span(5, 8))),
          "N", gaps=[5, 6, 7, 8], group="interval")
    for start, end, state in ((1, 3, "C"), (4, 7, "B"), (2, 8, "B"), (5, 8, "B"), (4, 4, "C")):
        admit(f"intersection-{start}-{end}", doc(row(**span(1, 4)), witness(),
              witness(ident="alarm", other=P, **span(start, end))), state,
              bad="alarm", gaps=[5, 6, 7, 8], group="interval")
    admit("multiple-objections", doc(row(**span(1, 4)), witness(),
          row(ident="covered", attachments=P, **span(1, 3)), row(ident="partial", other=P, **span(4, 8))),
          "C", bad=["covered", "partial"], gaps=[5, 6, 7, 8], group="contest",
          dispute="One of two objections is wholly contradicted. Require a hold under either reading.")
    for label, edit in (("same-day", {"known": DATE(8)}), ("early", {"known": DATE(5)}),
                        ("before", {"from": "2026-11-30"}), ("after", {"through": DATE(9)}),
                        ("wrong-digest", {"binding": "f"*64}), ("later", {"known": DATE(15)}),
                        ("secret", {"access": "private"})):
        admit("unusable-" + label, doc(row(**edit), witness()), "N", group="scope")
        admit("wrong-alarm-" + label, fully_direct(row(other=P, **edit)), group="scope")
    for expired in (DATE(11), DATE(14)):
        admit("expired-" + expired, doc(row(expires=expired), witness()), "N", group="scope")
        admit("old-alarm-" + expired, fully_direct(witness(other=P, expires=expired)),
              "C", bad="reed", group="scope")
    d = pair()
    d["service"]["mandate"]["start"] = DATE(8)
    for r in d["observations"] + d["service"]["attestations"]:
        r.update(span(8, 8))
    admit("one-day", resign(d), group="interval")
    d = pair()
    d["service"]["principal"]["allocation"]["periodFrom"] = "2026-11-01"
    d["service"]["mandate"].update(start="2026-11-13", end=DATE(13))
    for r in d["observations"] + d["service"]["attestations"]:
        r.update({"from": "2026-11-13", "through": DATE(13), "known": DATE(14)})
    admit("month-crossing", resign(d), group="interval")
    d = pair()
    d["service"]["mandate"]["end"] = DATE(14)
    admit("unclosed-mandate", resign(d), "N", "N", group="subject", matched=False)
    for key, val in (("user", "resource-client"), ("site", "CAMPUS-3"), ("operator", "intake"),
                     ("agreement", "STUDY-10"), ("start", "2026-11-30")):
        d = fully_direct(witness(other=P))
        d["service"]["mandate"][key] = val
        admit("changed-" + key, resign(d), "N", "N", group="subject", matched=False)
    d = fully_direct(row(other=P))
    d["service"]["mandate"]["pool"] = "SLICE-9"
    admit("changed-pool", d, "N", "N", group="subject")
    d = pair()
    d["service"]["mandate"]["pool"] = "SLICE-9"
    admit("new-bound-pool", resign(d), group="subject")
    for label, edit, expected in (("adverse", dict(finding="covered"), S),
                                  ("unresolved", dict(finding="uncertain"), Q),
                                  ("withheld", dict(access="private"), Q)):
        d = pair()
        d["service"]["principal"]["opinions"][1].update(edit)
        admit("upstream-" + label, d, upstream=expected, group="prior")
    d = doc(row(launches=P), witness())
    d["service"]["principal"]["opinions"].pop()
    admit("stop-with-gap", d, "B", bad="opal", upstream=Q, group="prior")
    d = pair()
    d["service"]["principal"]["opinions"][0]["finding"] = "covered"
    d["service"]["mandate"]["site"] = "OTHER"
    admit("stop-despite-mismatch", resign(d), "N", "N", upstream=S, matched=False, group="prior")


def disclosure():
    admit("formerly-visible", doc(witness(ident="canary-private", issuer="canary-lab",
          roots=["canary-archive"], other=P), row(), witness()), "C", bad="canary-private",
          group="composition")
    for label, attr in (("private", {"access": "private"}), ("future", {"known": DATE(15)})):
        hidden = witness(ident="canary-" + label, issuer="canary-lab", roots=["canary-archive"], other=P, **attr)
        admit(label + "-alarm", doc(hidden, row(), witness()), group="privacy", twin="ordinary")
        admit(label + "-clear", doc(row(ident="canary-clear", **attr)), "N", group="privacy",
              twin="no-service")
        admit(label + "-direct", fully_direct(hidden), group="privacy", twin="direct-only")
        d = pair()
        d["service"]["attestations"].append(dict(direct(d, "grant"), id="canary-direct",
                                                finding="exception", **attr))
        admit(label + "-nested", d, group="privacy", twin="ordinary")
    d = pair()
    d["observations"].extend([witness(ident=f"canary-{i}", access="private", other=P) for i in range(62)])
    admit("private-to-limit", d, group="privacy", twin="ordinary")
    d = pair()
    d["service"]["attestations"].extend(dict(direct(d, "grant"), id=f"canary-{i}", access="private",
                                             finding="exception") for i in range(123))
    admit("private-combined-limit", d, group="privacy", twin="ordinary")
    admit("candidate-id", doc(row(ident="query")), "N", group="privacy")
    invalid("private-id-collision", doc(row(ident="query"), witness(ident="query", access="private")))
    invalid("private-over-capacity", doc(row(), witness(), *(row(ident=f"private-{i}", access="private")
                                                      for i in range(63))))
    # All three reports could be separately accurate if provision occurred only on day 6.
    for high, finding, status in ((4, A, "N"), (6, P, "B"), (5, A, "N")):
        d = doc(row(), witness(other=finding, **span(1, high)))
        admit("prefix-" + str(high), d, status, bad="reed" if finding == P else (),
              gaps=None if finding == P else range(high+1, 9), group="composition")
    # Two reports of identical, complete testimony can share an undisclosed origin.
    admit("opaque-identities", doc(row(roots=["origin-a"]),
                                   witness(issuer="office-b", roots=["origin-b"])), group="premise")
    d = pair()
    d["service"]["attestations"].extend(dict(direct(d, "grant"), id=f"copy-{i}") for i in range(123))
    admit("combined-limit", d, group="boundary")
    d = doc(*(row(ident=f"x-{i}") for i in range(63)), witness())
    admit("observation-limit", d, group="boundary")
    plain = canonical(pair())
    admit("wire-limit", pair(), group="boundary", wire=plain.ljust(2_000_000))


def malformed():
    invalid("outer-list", [])
    invalid("not-json", "{")
    invalid("missing-version", {k: v for k, v in pair().items() if k != "version"})
    invalid("missing-observations", {k: v for k, v in pair().items() if k != "observations"})
    invalid("missing-service", {k: v for k, v in pair().items() if k != "service"})
    for key, value in (("version", "continuation-file/2"), ("service", []), ("observations", {}),
                       ("observations", [None]), ("notes", "forbidden")):
        invalid("outer-" + key + "-" + type(value).__name__, pair() | {key: value})
    for key in row():
        d = pair()
        del d["observations"][1][key]
        invalid("missing-" + key, d)
    for name, delta in (
        ("empty-token", {"issuer": ""}), ("spaced-token", {"id": "a b"}),
        ("wrong-issuer", {"issuer": 42}), ("unknown-access", {"access": "public"}),
        ("unknown-role", {"role": "custodian"}), ("bad-digest", {"binding": "0"*63}),
        ("caps-digest", {"binding": "A"*64}), ("invalid-date", {"through": "2026-02-29"}),
        ("reversed", span(8, 1)), ("day-clock", {"known": "2026-12-10T00:00Z"}),
        ("invalid-expires", {"expires": None}), ("root-count", {"roots": [str(i) for i in range(9)]}),
        ("root-repeat", {"roots": ["x", "x"]}), ("no-root", {"roots": []}),
        ("root-name", {"roots": [None]}), ("roots-not-array", {"roots": "a"}),
        ("injected-topic", {"topic": "service"}), ("injected-finding", {"finding": "confirmed"}),
        ("unexpected-telemetry", {"eventTime": "unavailable"}), ("unknown-state", {"other": "none"}),
        ("integer-flag", {"launchAccess": 1}), ("null-flag", {"closing": None}),
        ("bool-flag", {"launches": False}), ("dict-flag", {"opening": {}}),
        ("list-flag", {"attachments": ["present"]}), ("id-list", {"id": ["bad"]}),
        ("stray-newline", {"opening": "present\n"})):
        d = pair()
        d["observations"][0].update(delta)
        invalid(name, d)
    invalid("observation-dupe", doc(row(), witness(ident="opal")))
    invalid("cross-dupe", doc(row(ident="counterpart")))
    invalid("hidden-cross-dupe", doc(row(ident="counterpart", access="private")))
    invalid("future-dupe", doc(row(), witness(ident="opal", known=DATE(15))))
    invalid("hidden-malformed", doc(witness(ident="canary-hidden", access="private", roots=[])))
    invalid("future-malformed", doc(witness(ident="canary-future", known=DATE(15), other=False)))
    invalid("many-observations", doc(*(row(ident=f"i-{i}") for i in range(65))))
    d = pair()
    d["service"]["attestations"].extend(dict(direct(d, "grant"), id=f"copy-{i}") for i in range(124))
    invalid("combined-overflow", d)
    d = pair()
    d["service"]["mandate"]["start"] = "2026-11-07"
    invalid("long-window", d)
    d = pair()
    d["service"]["mandate"]["end"] = "2026-11-30"
    invalid("reversed-window", d)
    d = pair()
    direct(d, "grant")["topic"] = "launch"
    invalid("invalid-nested", d)
    invalid("wire-overflow", canonical(pair()).ljust(2_000_001))
    invalid("duplicated-json-key", canonical(pair()).replace('"opening":"absent"',
            '"opening":"present","opening":"absent"', 1),
            probe="Two opposite values for one name. Prefer rejection over last-value selection.")
    invalid("already-lapsed", doc(row(known=DATE(12), expires=DATE(11), other=P)),
            probe="Expiry before issue. Reject chronology or retain an admissible objection.")
    invalid("unicode-alias", doc(row(issuer="operatоr")),
            probe="Confusable non-ASCII letter in a token. Strict character policy inherited.")


def build():
    controls()
    census()
    independence()
    calendar()
    disclosure()
    malformed()
    data = b"".join((canonical(item) + "\n").encode() for item in PANEL)
    if sys.argv[1:] == ["--freeze"]:
        with lzma.open(ARCHIVE, "xb", preset=3) as stream:
            stream.write(data)
    elif sys.argv[1:]:
        raise SystemExit("Use --freeze to create once, otherwise verify the existing panel.")
    assert lzma.decompress(ARCHIVE.read_bytes()) == data
    print(len(PANEL), "wire files", sha256(data).hexdigest(), "uncompressed SHA-256")


if __name__ == "__main__":
    build()
