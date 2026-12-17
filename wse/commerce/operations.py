"""Dated, synthetic AC-8 consistency checks. See research/commerce/operations/.

All limits are local research assumptions. No input is authenticated here.
No output settles the source, identity, route, ownership or eligibility of goods.
"""
from copy import deepcopy
import re

from .wire import day as _day, sha, token


VERSION = "operations/1"
SUBJECT = dict(order="PO-800", lot="LOT-08", product="AC-8", site="FAB-1", quantity=800)
DAY = "2026-12-15"
PRODUCTION = ("2026-10-01", "2026-10-31")
DELIVERY = ("2026-11-01", "2026-11-24")

# Accepted method, unit and input fields. All quantities are inclusive integer intervals.
METHODS = {
    "capacity": ("installed-and-available", "starts-and-bps", "ratedStarts utilizationBps"),
    "materials": ("net-feed", "g", "opening receipts returns closing other"),
    "electricity": ("all-sources-meter", "Wh", "meter"),
    "process": ("direct-after-abatement-ar5-100", "gCO2e", "emitted"),
    "yield": ("accepted-units-ceiling", "bps", "goodBps"),
    "product": ("packed-gate-mass-ar5-100", "gCO2e-per-unit", "intensity"),
    "freight": ("carrier-wtw-no-rf-ar5-100", "gCO2e-per-load", "allocated"),
    "renewable": ("retired-matched-attributes", "MWh", "retired"),
}
FAMILIES = tuple(METHODS)
RESOURCES = ("capacity", "materials", "electricity", "process")
MINIMUM = {"materials": 1_000, "electricity": 12_000, "process": 40}
ACCOUNTS = {"product": (7350, 7650), "freight": (210_000, 230_000), "renewable": (12, None)}
DENIED = dict(approve=False, execute=False, publish=False, authorize=False)
UNRESOLVED = {"UNKNOWN", "NONE", "NA", "NULL", "TBD", "REDACTED"}


def _require(condition):
    if not condition:
        raise ValueError("Invalid operations/1 record or comparison context.")


def _fields(obj, keys):
    _require(type(obj) is dict and set(obj) == set(keys.split()))


def _name(s):
    token(s, "operations token")


def _id(s):
    _name(s)
    _require(s == s.upper() and s not in UNRESOLVED)


def _number(x, maximum=10**12):
    _require(type(x) is int and 0 <= x <= maximum)


def _subject(obj):
    _fields(obj, "order lot product site quantity")
    for key in ("order", "lot", "product", "site"):
        _name(obj[key])
    _number(obj["quantity"])
    _require(obj["quantity"] > 0)


def _dates(item):
    for key in ("known", "through"):
        _day(item[key])
    if item["withdrawn"] is not None:
        _day(item["withdrawn"])
        _require(item["withdrawn"] >= item["known"])


def _claim_id(payload):
    return sha({k: payload[k] for k in ("version", "id", "issuer", "control", "subject", "effective")})


def statement_id(record):
    """Bind a reviewed statement, excluding the separate access and withdrawal controls.

    This public digest detects a stale link. An attacker could rewrite both fields.
    """
    statement = {k: v for k, v in record.items() if k not in ("review", "access", "withdrawn")}
    return sha(dict(version=VERSION, statement=statement))


def _validate(payload, subject, effective, known):
    _subject(subject)
    _day(effective)
    _day(known)
    _fields(payload, "version id issuer control subject effective records sensitivity")
    _require(payload["version"] == VERSION)
    _subject(payload["subject"])
    _day(payload["effective"])
    for key in ("id", "issuer", "control"):
        _id(payload[key])
    _fields(payload["sensitivity"], "stock subcontract")
    for value in payload["sensitivity"].values():
        _number(value)
    rows = payload["records"]
    _require(type(rows) is list and len(rows) <= 48)
    seen = {payload["id"]}
    for row in rows:
        _fields(row, "id issuer control subject claim family start end known through withdrawn access "
                     "method unit boundary quality instrument lineage roots values review")
        _require(type(row["claim"]) is str and re.fullmatch("[0-9a-f]{64}", row["claim"]))
        for key in ("id", "issuer", "control", "instrument"):
            _id(row[key])
        _require(row["id"] not in seen)
        seen.add(row["id"])
        _subject(row["subject"])
        for key in ("family", "method", "unit", "boundary", "quality", "lineage", "access"):
            _name(row[key])
        family = row["family"]
        _require(family in METHODS)
        _dates(row)
        _day(row["start"])
        _day(row["end"])
        _require(row["start"] <= row["end"] <= row["known"])
        roots = row["roots"]
        _require(type(roots) is list and len(roots) <= 16)
        for root in roots:
            _id(root)
        _require(len(roots) == len(set(roots)))
        _fields(row["values"], METHODS[family][2])
        for key, interval in row["values"].items():
            _require(type(interval) is list and len(interval) == 2)
            for number in interval:
                _number(number, 10_000 if key.endswith("Bps") else 10**12)
            _require(interval[0] <= interval[1])
        review = row["review"]
        if review is None:
            continue
        _fields(review, "id by control issued known through withdrawn covers level opinion independent")
        for key in ("id", "by", "control"):
            _id(review[key])
        _require(review["id"] not in seen)
        seen.add(review["id"])
        _dates(review)
        _day(review["issued"])
        _require(row["end"] <= review["issued"] <= review["known"])
        _require(type(review["independent"]) is bool)
        _require(type(review["covers"]) is str and re.fullmatch("[0-9a-f]{64}", review["covers"]))
        _name(review["level"])
        _name(review["opinion"])


def visible_file(payload, when):
    """Detached, dated source file for internal review fingerprints.

    Validate the submitted shape first. Exclusion reasons belong to the separate
    review result. Withheld records and later opinions supply no statement here.
    """
    _require(type(payload) is dict and "subject" in payload and "effective" in payload)
    _validate(payload, payload["subject"], payload["effective"], when)

    def snapshot(item):
        copy = deepcopy(item)
        if copy["withdrawn"] and copy["withdrawn"] > when:
            copy["withdrawn"] = None
        return copy

    result = deepcopy({k: v for k, v in payload.items() if k != "records"})
    rows = []
    for row in payload["records"]:
        if row["access"] != "buyer-internal" or row["known"] > when:
            continue
        statement = snapshot({k: v for k, v in row.items() if k != "review"})
        review = row["review"]
        statement["review"] = snapshot(review) if review and review["known"] <= when else None
        rows.append(statement)
    result["records"] = sorted(rows, key=lambda r: r["id"])
    return result


def _unavailable(item, effective, known):
    if item["known"] > known:
        return "later"
    if item["withdrawn"] is not None and item["withdrawn"] <= known:
        return "withdrawn"
    if item["through"] < max(effective, known):
        return "expired"
    return None


def _roots(row):
    """Recognize both a raw reference and its unprefixed identifier."""
    return {name for root in row["roots"] for name in (root, root.removeprefix("RAW-"))}


def _exclude(row, payload, effective, known):
    """No access to values influences an answer until scope and provenance pass."""
    if row["access"] != "buyer-internal":
        return "no-access"
    if reason := _unavailable(row, effective, known):
        return reason
    if row["subject"] != payload["subject"]:
        return "different-subject"
    if row["claim"] != _claim_id(payload):
        return "different-declaration"
    family = row["family"]
    expected = DELIVERY if family == "freight" else PRODUCTION
    if (row["start"], row["end"]) != expected or row["end"] > effective:
        return "different-period"
    if (row["method"], row["unit"]) != METHODS[family][:2]:
        return "different-basis"
    if row["boundary"] != "complete-lot" or row["quality"] != "bounded":
        return "coverage-or-uncertainty"
    claim = {payload["id"], payload["issuer"], payload["control"], payload["subject"]["order"],
             payload["subject"]["lot"]}
    roots = _roots(row)
    origin = {row["id"], row["issuer"], row["control"], row["instrument"], *roots}
    if (not roots or any(not re.fullmatch(r"RAW-(?!RAW-)[A-Z0-9][A-Z0-9_.-]*", r) for r in row["roots"])
            or roots & (UNRESOLVED | {row["id"]}) or row["lineage"] != "separate" or claim & origin):
        return "dependent-or-untraced"
    review = row["review"]
    if review is None:
        return "no-review"
    if reason := _unavailable(review, effective, known):
        return "review-" + reason
    if not review["independent"] or {review["by"], review["control"], review["id"]} & (claim | origin):
        return "review-dependence"
    if review["level"] != "reasonable" or review["opinion"] != "unmodified":
        return "review-scope"
    if review["covers"] != statement_id(row):
        return "stale-review"
    return None


def _project(family, data):
    """Integer ceilings at both extremes, with outward bounds on differences."""
    if family == "capacity":
        return [data["ratedStarts"][i] * data["utilizationBps"][i] // 10_000 for i in (0, 1)]
    if family == "materials":
        return [(data["opening"][i] + data["receipts"][i] + data["returns"][i]
                 - data["closing"][1-i] - data["other"][1-i]) // MINIMUM[family] for i in (0, 1)]
    divisor = MINIMUM.get(family, 1)
    return [v // divisor for v in next(iter(data.values()))]


def _account(family, lo, hi):
    minimum, maximum = ACCOUNTS[family]
    if hi < minimum or maximum is not None and lo > maximum:
        return "conflict"
    if lo < minimum or maximum is not None and hi > maximum:
        return "open"
    return "supported"


def _signal(family, rows, excluded):
    used = sorted(k for r in rows for k in (r["id"], r["review"]["id"]))
    signal = dict(evidence=used, excluded=sorted(excluded), state="open", interval=None,
                  unit="starts" if family in RESOURCES else METHODS[family][1])
    if not rows:
        return dict(signal, why="no-usable-record")
    # A broader repeat cannot erase a strict impossibility. Preserve the broadest
    # support test, but respect every applicable upper limit for feasibility.
    common = {}
    for key in METHODS[family][2].split():
        intervals = [r["values"][key] for r in rows]
        common[key] = [max(x[0] for x in intervals), min(x[1] for x in intervals)]
        if common[key][0] > common[key][1]:
            return dict(signal, state="conflict", why="inconsistent-observations")
    ranges = [_project(family, r["values"]) for r in rows]
    lo = min(v[0] for v in ranges)
    if family in ACCOUNTS:
        hi = max(v[1] for v in ranges)
        joint = next(iter(common.values()))
        state = _account(family, lo, hi)
        if _account(family, *joint) == "conflict":
            state = "conflict"
        return dict(signal, state=state, why="account-comparison", interval=[lo, hi],
                    commonInterval=joint)
    hi = _project(family, common)[1]
    if hi < 0:
        return dict(signal, state="conflict", why="negative-material-balance")
    return dict(signal, state="available", why="production-input",
                interval=[max(0, lo), hi])


def _assess(signals, included):
    """Compute from fixed admissibility. An omission never removes the question."""
    active = {key: signals[key] for key in included}
    tensions = {key for key, s in active.items() if s["state"] == "conflict"}
    ceilings = {key: s["interval"] for key, s in active.items() if s["interval"] is not None}
    yields = ceilings.get("yield", (10_000, 10_000))
    limits = {key: ceilings[key] for key in RESOURCES if key in ceilings}
    maximum = None
    if limits:
        maximum = [min(v[i] for v in limits.values()) * yields[i] // 10_000 for i in (0, 1)]
    elif yields[1] == 0:
        maximum = [0, 0]
    quantity = SUBJECT["quantity"]
    if maximum is not None and maximum[1] < quantity:
        for key, bounds in limits.items():
            if bounds[1] * yields[1] // 10_000 < quantity:
                tensions.add(key)
                if bounds[1] >= quantity:
                    tensions.add("yield")
        if yields[1] == 0:
            tensions.add("yield")
    incomplete = len(ceilings) != len(FAMILIES) or any(s["state"] == "open" for s in active.values())
    if tensions:
        status = "conflict"
    elif incomplete or maximum is None or maximum[0] < quantity:
        status = "open"
    else:
        status = "supported"
    return dict(status=status, tensions=sorted(tensions), localGoodCeiling=maximum)


def evaluate(payload, *, subject, effective, known):
    """Return conditional consistency only. A malformed packet raises ValueError."""
    _validate(payload, subject, effective, known)
    result = dict(version=VERSION, effective=effective, known=known, permissions=DENIED.copy(),
                  signals={}, evidence=[], ablations={}, advisoryOnly=True)
    if payload["subject"] != subject or subject != SUBJECT or payload["effective"] != effective:
        return dict(result, status="outside", reason="The order, lot, product, site, quantity or action date differs.")
    usable = {family: [] for family in FAMILIES}
    exclusions = {family: [] for family in FAMILIES}
    for row in payload["records"]:
        key = row["family"]
        if reason := _exclude(row, payload, effective, known):
            exclusions[key].append(reason)
        else:
            usable[key].append(row)
    # Keep a primary series ahead of accounts derived from it. Ambiguous reuse
    # among peers makes neither a separate observation for this profile.
    origins = {key: {r for row in rows for r in (*_roots(row), row["instrument"], row["id"], row["review"]["id"])}
               for key, rows in usable.items()}
    signals = {}
    for key, rows in usable.items():
        peers = {k for k in FAMILIES if k != key and (key in ACCOUNTS or k not in ACCOUNTS)}
        linked = sorted(k for k in peers if origins[key] & origins[k])
        if linked:
            exclusions[key].append("reused-stream")
        signals[key] = dict(_signal(key, [] if linked else rows, exclusions[key]), linked=linked)
    full = _assess(signals, FAMILIES)
    evidence = sorted(k for s in signals.values() for k in s["evidence"])
    without = {k: _assess(signals, set(FAMILIES) - {k}) for k in FAMILIES}
    alone = {k: _assess(signals, (k,)) for k in FAMILIES}
    empty = _assess(signals, ())
    maximum = full["localGoodCeiling"]
    other = sum(payload["sensitivity"].values())
    sensitivity = dict(**payload["sensitivity"], minimumElsewhere=None, residualGap=None)
    if maximum is not None:
        gap = max(0, subject["quantity"] - maximum[1])
        sensitivity.update(minimumElsewhere=gap, residualGap=max(0, gap - other))
    if full["status"] == "conflict":
        reason = "Reconcile the following before using this file — " + ", ".join(full["tensions"]) + "."
    elif full["status"] == "open":
        reason = "Coverage, independence or measurement uncertainty leaves the comparison open."
    else:
        reason = "The declared quantities fit the reviewed ranges. This cannot establish delivery or origin."
    result.update(full, reason=reason, evidence=evidence, signals=signals, alternativeSupply=sensitivity,
                  ablations=dict(baseline=empty, alone=alone, without=without, withoutAssurance=empty.copy()))
    return result


def example(variant="aligned"):
    """Build fresh fictional inputs. The opinions below are simulation data."""
    pairs = {
        "capacity": [[1250, 1250], [8000, 8000]],
        "materials": [[100_000, 100_000], [1_000_000, 1_000_000], [0, 0],
                      [50_000, 50_000], [50_000, 50_000]],
        "electricity": [[12_000_000, 12_200_000]],
        "process": [[40_000, 42_000]],
        "yield": [[8000, 8000]],
        "product": [[7450, 7550]],
        "freight": [[215_000, 225_000]],
        "renewable": [[12, 12]],
    }
    sensitivity = dict(stock=0, subcontract=0)
    packet = dict(version=VERSION, id="DECL-08", issuer="ASSEMBLY-A", control="GROUP-A", subject=SUBJECT.copy(),
                  effective=DAY, records=[], sensitivity=sensitivity)
    records = {}
    for key, (method, unit, keys) in METHODS.items():
        token = key.upper()
        start, end = DELIVERY if key == "freight" else PRODUCTION
        records[key] = dict(id="OBS-" + token, issuer="REPORTER-" + token, control="OWNER-" + token,
                            subject=SUBJECT.copy(), claim=_claim_id(packet), family=key,
                            start=start, end=end, known="2026-12-05",
                            through="2026-12-31", withdrawn=None, access="buyer-internal",
                            method=method, unit=unit, boundary="complete-lot", quality="bounded",
                            instrument="SOURCE-" + token, lineage="separate", roots=["RAW-" + token],
                            values=dict(zip(keys.split(), pairs[key], strict=True)))
    meter = records["electricity"]
    if variant in ("tension", "outsourced", "stock", "no-authority", "shared", "corrected"):
        meter["values"]["meter"] = [11_820_000, 11_988_000]
    if variant == "outsourced":
        sensitivity["subcontract"] = 1
    elif variant == "stock":
        sensitivity["stock"] = 1
    elif variant == "no-authority":
        meter["access"] = "denied"
    elif variant == "shared":
        meter["boundary"] = "shared-unallocated"
    elif variant == "market":
        meter.update(method="market-based", unit="gCO2e", values=dict(meter=[0, 0]))
    elif variant == "missing":
        del records["electricity"]
    elif variant == "copied":
        records["freight"]["roots"] = [packet["id"]]
    elif variant == "contradicted":
        records["second"] = dict(deepcopy(meter), id="OBS-REREAD", values=dict(meter=[12_300_000, 12_400_000]))
    elif variant in ("withdrawn", "corrected"):
        meter["withdrawn"] = "2026-12-14"
        if variant == "corrected":
            records["corrected"] = dict(deepcopy(meter), id="OBS-CORRECTED", known="2026-12-14", withdrawn=None,
                                        values=dict(meter=[12_020_000, 12_080_000]))
    elif variant == "meter-error":
        meter["values"]["meter"] = [11_980_000, 12_020_000]
    elif variant == "wrong-method":
        records["product"]["method"] = "cradle-to-grave"
    elif variant == "mixed-unit":
        records["product"]["unit"] = "tCO2e-per-unit"
    elif variant == "other-lot":
        meter["subject"]["lot"] = "LOT-09"
    elif variant == "near-touch":
        records["product"]["values"]["intensity"] = [7650, 7700]
    elif variant == "product-gap":
        records["product"]["values"]["intensity"] = [7651, 7700]
    elif variant in ("freight-gap", "dual-gap"):
        records["freight"]["values"]["allocated"] = [230_001, 240_000]
        if variant == "dual-gap":
            del records["electricity"]
    elif variant in ("certificate-gap", "incomplete"):
        records["renewable"]["values"]["retired"] = [11, 11]
        if variant == "incomplete":
            records["renewable"]["boundary"] = "incomplete"
    elif variant == "common-control":
        meter["control"] = packet["control"]
    elif variant == "copy-of-meter":
        records["product"]["roots"].extend(meter["roots"])
    elif variant == "yield-limit":
        records["yield"]["values"]["goodBps"] = [7999, 7999]
    elif variant == "capacity-limit":
        records["capacity"]["values"]["utilizationBps"] = [7999, 7999]
    elif variant == "materials-limit":
        records["materials"]["values"]["receipts"] = [999_999, 999_999]
    elif variant == "direct-limit":
        records["process"]["values"]["emitted"] = [39_999, 39_999]
    elif variant not in ("aligned", "tension", "expired", "later", "unreviewed"):
        raise ValueError("Unknown operations/1 example.")
    for row in records.values():
        issued = max(row["known"], "2026-12-10")
        row["review"] = dict(id="OP-" + row["id"], by="PRACTICE-B", control="GROUP-B",
                             issued=issued, known=issued, through="2026-12-31", withdrawn=None,
                             independent=True, level="reasonable", opinion="unmodified", covers=statement_id(row))
    if variant == "later":
        meter["review"]["known"] = "2026-12-16"
    elif variant == "expired":
        meter["review"]["through"] = "2026-12-14"
    elif variant == "unreviewed":
        meter["review"] = None
    packet["records"] = list(records.values())
    return packet
