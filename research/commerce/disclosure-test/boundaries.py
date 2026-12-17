"""Fixed fictional variations. The evaluator remains responsible for decisions."""
from copy import deepcopy
import json

from wse.commerce import interface, terminal

MARKER = "RESTRICTED-CANARY-"
DIGESTS = {"inputSha256", "requestSha256", "digest"}


def differences(a, b, path=()):
    if a == b:
        return
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        for k in a:
            yield from differences(a[k], b[k], (*path, k))
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            yield from differences(x, y, (*path, i))
    else:
        yield path


def classify(row, mode, date, clock="recordedOn"):
    if mode == "private":
        row["access"] = "denied" if clock == "known" else "private"
    else:
        row[clock] = date


def single(branch, mode, key):
    name = {"components": "one-stack", "operations": "meter", "review-only": "meter"}.get(branch, "export")
    p = interface.run("example", name=name)
    if branch == "evidence":
        row = next(x for x in p["evidence"] if x["link"] == "end-use" and x["role"] == "verifier")
        row.update(id=key, issuer=key+"ISSUER", source=key+"SOURCE", origin=key+"ROOT",
                   limit=key+"NOTE", reviewer=key+"EXAMINER", value=key.endswith("A"))
    elif branch == "custody":
        row = p["custody"]["events"][1]
        row.update(id=key, seal=key+"SEAL", source=key+"SOURCE")
    elif branch == "components":
        row = p["components"]["lots"][0]["count"]
        row.update(id=key, issuer=key+"ISSUER", source=key+"SOURCE", roots=[key+"ROOT"])
        row["received"] += 1 if key.endswith("A") else 32
    elif branch == "operations":
        row = p["operations"]["records"][0]
        row.update(id=key, issuer=key+"ISSUER", instrument=key+"INSTRUMENT", control=key+"OWNER", roots=[key+"ROOT"])
        row["review"]["id"] = key+"OPINION"
        row["values"]["ratedStarts"] = [5, 5] if key.endswith("A") else [1250, 1250]
        if mode == "future":
            row["review"].update(issued="2026-12-20", known="2026-12-21")
    elif branch == "review-only":
        row = p["operations"]["records"][0]["review"]
        row.update(id=key, by=key+"OFFICE", control=key+"CONTROL")
    else:
        raise ValueError("unknown exercise")
    classify(row, mode, "2026-12-20", "known" if branch in ("operations", "review-only") else "recordedOn")
    return p


def linked(name, mode, key):
    bundle = interface.run("facility-example", name=name)
    packets = bundle["packets"]

    def select(lane, handle):
        return next(r for r in packets[lane]["evidence"] if r["id"] == handle)

    if name in ("misfiled", "bank-alert", "sale-objection"):
        row = select("export" if name == "bank-alert" else "inventory", "objection-27")
        row.update(id=key, source=key+"SOURCE", limit=key+"NOTE", value=key.endswith("B"))
    elif name in ("one-source", "priority-gap"):
        row = select("export", "register-91")
        row["id"] = key
        if key.endswith("B"):
            row["roots"] = [key+"ROOT"]
    elif name in ("acknowledged", "unacknowledged"):
        row = select("po" if name == "acknowledged" else "inventory", "correction-1")
        row.update(id=key, limit=key+"NOTE", value=key.endswith("A"))
    elif name == "same-net":
        row = packets["inventory"]["components"]["lots"][-1]["count"]
        row.update(id=key, source=key+"SOURCE", issuer=key+"ISSUER", roots=[key+"ROOT"])
        row["received"] += int(key.endswith("B"))
    elif name == "balanced":
        row = bundle["review"]
        row.update(party=key+"PARTY", origin=key+"ROOT", verifier=key+"CHECK",
                   productionRight=key+"PROCEEDS", exitRight=key.endswith("A"))
    else:
        raise ValueError("unknown linked exercise")
    classify(row, mode, "2026-11-21", "issued" if name == "balanced" else "recordedOn")
    return bundle


def funding(r):
    bank = r["independentInstrument"]
    assert bank["responseDeadline"] == "2026-11-24" and bank["honorDetermination"] is None
    return [r["proposedFundingHandoff"], bank["handoff"]]


def twins(build, name, mode, expected, **options):
    op = "evaluate" if build is single else "facility"
    values, briefs = [], []
    for suffix in ("A", "B"):
        packet = json.dumps(build(name, mode, MARKER + suffix))
        assert MARKER + suffix in packet
        r = interface.run(op, packet=packet, **options)
        assert MARKER not in json.dumps(r).upper() and not any(r["permissions"].values())
        if op == "evaluate":
            assert r["handoff"] == expected
        else:
            issues = r["jointReview"]["commonEvidence"]["issues"]
            assert funding(r) + [r["reviewState"], sorted({x["issue"] for x in issues})] == expected
        values.append(r)
        texts = []
        for lang in ("en", "zh"):
            lines = list(terminal.brief(op, r, lang))
            assert MARKER not in "\n".join(lines).upper()
            assert ("Internal only" if lang == "en" else "限內部使用") in "\n".join(lines)
            if op == "facility":
                assert ("authorized joint reviewer" if lang == "en" else "獲授權的合併覆核人員") in "\n".join(lines)
            texts.append([s for s in lines if not s.startswith("SHA-256")])
        briefs.append(texts)
    fields = list(differences(*values))
    assert fields and all(f[-1] in DIGESTS for f in fields), (name, mode, fields[:4])
    assert briefs[0] == briefs[1]


def additive():
    """Add a row to an otherwise unchanged base. No scope rebinding."""
    base = interface.run("facility-example", name="balanced")

    def inspect(p):
        return interface.run("facility", packet=json.dumps(p), details=True)

    initial = inspect(base)
    count = 0
    for case, source in (("misfiled", "inventory"), ("bank-alert", "export"), ("one-source", "export")):
        other = interface.run("facility-example", name=case)["packets"][source]
        selected = next(x for x in other["evidence"] if x["id"] in ("objection-27", "register-91"))
        for mode in ("private", "future", "visible"):
            bundle = deepcopy(base)
            row = dict(selected, id=MARKER+"JOIN")
            if case == "one-source":
                row.update(source="record-account-verifier-3", roots=["record-account-claimant-3"])
            if mode != "visible":
                classify(row, mode, "2026-11-21")
            bundle["packets"][source]["evidence"].append(row)
            report = inspect(bundle)
            issues = report["jointReview"]["commonEvidence"]["issues"]
            if mode == "visible":
                assert issues and report["reviewState"] == "different-terms"
            else:
                assert not issues and report["reviewState"] == "usable"
                assert funding(initial) == funding(report) and MARKER not in json.dumps(report)
                changes = [k for k in differences(initial, report) if k[-1] not in DIGESTS]
                if mode == "future":
                    assert not changes
                else:
                    assert len(changes) == 1 and changes[0][:2] == ("reports", source) and changes[0][-1] == "excluded"
            count += 1
    return count


def verify(record):
    n = 0
    for name, expected in record["single"].items():
        for mode in ("private", "future"):
            if name == "review-only" and mode == "private":
                continue
            twins(single, name, mode, expected)
            n += 1
    for name, outcome in record["shared"].items():
        original = interface.run("joint", name=name, details=True)
        assert funding(original) == outcome["original"]
        if name in ("misfiled", "bank-alert", "sale-objection"):
            source = original["jointReview"]["commonEvidence"]["issues"][0]["filedWith"]
            assert [k for k, r in original["reports"].items() if "objection-27" in json.dumps(r)] == [source]
            assert "objection-27" in "\n".join(terminal.brief("joint", original, "en"))
        for mode in ("private", "future"):
            for details in (False, True):
                twins(linked, name, mode, outcome["restricted"], details=details)
                n += 1
    p = interface.run("example", name="advance")
    former = p["evidence"][0]
    former.update(id=MARKER+"PREDECESSOR", access="private", limit=MARKER+"BODY")
    p["evidence"].append(dict(former, id="current-replacement", access="review", supersedes=[former["id"]],
                               recordedOn="2026-11-20", limit="Visible replacement naming its predecessor."))
    visible = interface.run("evaluate", packet=json.dumps(p))
    assert former["limit"] not in json.dumps(visible)
    assert [o["supersedes"] for o in visible["observations"] if o["id"] == "current-replacement"] == [[former["id"]]]
    extra = additive()
    assert n == record["reviewControls"]["twins"] and extra == record["reviewControls"]["sharedWithUntouchedBase"]
    return {"pairedVariations": n, "addedRecords": extra, "predecessorBodyShown": False}
