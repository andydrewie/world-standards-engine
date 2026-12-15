"""Build and compare invented files in memory. Only wse.treasury evaluates a result."""
from copy import deepcopy
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

from wse import atlas, atlas_advance, treasury, treasury_capital, treasury_party, treasury_recheck
from wse.records import ROOT, decode_json, load
from wse.treasury import TreasuryError, require, sha
from wse.treasury_examples import example, PARTIES

UI = Path(__file__).with_name("ui")
ASSETS = {"treasury/": "index.html", **{f"treasury/{p}": p for p in
          ("review.css", "common.js", "review.js", "receive.html", "receive.js")}}
# Fixed, tokenized identities for this training exercise only.
BOOK = {
    "vendor-17": ("vault-01", "payment-v1"),
    "affiliate-39": ("vault-02", "payment-v2"),
}
MONEY = ("advanceMinor", "existingMinor", "limitMinor")


def _advance_day(data):
    r = data["request"]
    cutoff = r["cutoff"]
    if cutoff >= r["packet"]["context"]["actionDate"]:
        return None
    return (date.fromisoformat(cutoff) + timedelta(days=1)).isoformat()


def _terms(data):
    return data["request"]["packet"]["context"]["advances"][-1]


def _form(data):
    snapshot = _terms(data)
    return dict(beneficiaryId=snapshot["beneficiaryId"],
                **{k: snapshot["exposure"][k] for k in MONEY})


def _options(data):
    if not data["dossiers"]:
        return []
    row = data["dossiers"][-1]
    result = []
    for name, module in (("party", treasury_party), ("capital", treasury_capital)):
        for field in module.controls(row[name]):
            value = row[name]
            for key in field["path"]:
                value = value[key]
            result.append(dict(**field, section=name, value=value))
    return result


def _set_current(data, day):
    request = data["request"]
    request.update(cutoff=day, expectedPacketSha256=sha(request["packet"]))
    request.pop("previous", None)
    # This is only a new branch in a fictional exercise. Do not use this as a register check.
    return treasury.attach(request, data["dossiers"])


def _revise(data, fields):
    before = _form(data)
    atlas.fields(fields, before.keys())
    require(before != fields and fields["beneficiaryId"] in PARTIES, "terms")
    require(all(v is None or type(v) is int for v in (fields[k] for k in MONEY)), "terms")
    proposal = deepcopy(_terms(data))
    when = _advance_day(data)
    require(when, "terms")
    proposal["recordedOn"] = when
    if fields["beneficiaryId"] != before["beneficiaryId"]:
        proposal["beneficiaryId"] = fields["beneficiaryId"]
        proposal["accountToken"], proposal["instructionRef"] = BOOK[fields["beneficiaryId"]]
    proposal["exposure"].update({key: fields[key] for key in MONEY})
    request = data["request"]
    request["packet"] = atlas_advance.revise(request["packet"], _catalog(), proposal)
    return _set_current(data, when)


@lru_cache(maxsize=1)
def _catalog():
    return atlas.catalog()


def _note(data, fields):
    # No affirmative assertion is inferred. The operator supplies each judgment.
    atlas.fields(fields, ("key", "scope", "evidence", "ref", "reviewer", "validThrough"))
    require(fields["key"].startswith("wse-advance.") and fields["scope"] in atlas.STATES
            and fields["evidence"] in atlas.STATES, "controls")
    for key in ("reviewer", "ref"):
        treasury._opaque(fields[key])
    require((fields["validThrough"] is not None) == (fields["evidence"] == "yes"), "controls")
    day = _advance_day(data)
    require(day, "terms")
    request = data["request"]
    for lane in ("scope", "evidence"):
        request["packet"] = atlas.record(
            request["packet"], _catalog(), key=fields["key"], lane=lane, state=fields[lane],
            recorded=day, reviewer=fields["reviewer"], ref=fields["ref"],
            valid_through=fields["validThrough"] if lane == "evidence" else None)
    return _set_current(data, day)


def _amend(data, fields):
    choices = _options(data)
    require(choices and isinstance(fields, list) and len(choices) == len(fields), "controls")
    previous = data["dossiers"][-1]
    updated, when, changed = deepcopy(previous), _advance_day(data), False
    require(when, "terms")
    for field, new in zip(choices, fields):
        if type(field["value"]) == type(new) and new == field["value"]:
            continue
        require(any(type(option[0]) == type(new) and option[0] == new for option in field["options"]), "controls")
        target = updated[field["section"]]
        for key in field["path"][:-1]:
            target = target[key]
        if target["recordedOn"] != when:
            if field["section"] == "party":
                # Add a new assertion. The earlier one remains live until
                # explicitly withdrawn in a separately reviewed dossier.
                updated["party"][field["path"][0]].append(deepcopy(target))
            target["ref"] = "revision-" + field["path"][0] + "-" + when
            target["recordedOn"] = when
        target[field["path"][-1]] = new
        changed = True
    require(changed, "controls")
    data["dossiers"].append(treasury.dossier(
        data["request"], when, updated["party"], updated["capital"],
        ref="review-" + when, reviewer="scenario-reviewer", reason="scenario-revision", previous=previous))
    return _set_current(data, when)


def _record_dates(data):
    p = data["request"]["packet"]
    return ({r["recordedOn"] for r in p["context"]["advances"] + data["dossiers"]}
            | {r["recorded"] for r in p["records"]})


def _days(data):
    return sorted(_record_dates(data) | {data["request"]["cutoff"]})


def _choices(data, report):
    """Offer changes, never outcomes. Only the native evaluator can assess a branch."""
    fields, exp = _form(data), report["exposure"]
    choices = []
    if exp["grossMinor"] is not None and exp["limitMinor"] is not None:
        headroom = exp["limitMinor"] - exp["existingMinor"]
        if 0 < headroom < exp["advanceMinor"]:
            choices.append(dict(id="cap", fields={**fields, "advanceMinor": headroom}))
    first = data["request"]["packet"]["context"]["advances"][0]
    if first["exposure"]["advanceMinor"] < fields["advanceMinor"]:
        variant = {**fields, "advanceMinor": first["exposure"]["advanceMinor"]}
        if not choices or variant != choices[0]["fields"]:
            choices.append(dict(id="original-amount", fields=variant))
    if fields["beneficiaryId"] != PARTIES[0]:
        choices.append(dict(id="seller", fields={**fields, "beneficiaryId": PARTIES[0]}))
    return choices


def _compare(old, new):
    def resolved(report):
        return {row["ruleId"] for row in report["base"]["native"]["findings"]
                if row["evaluation"] == "satisfied"}
    before, after = resolved(old), resolved(new)
    return dict(previous=old["digest"], before=old["handoff"], after=new["handoff"], beforeCutoff=old["cutoff"],
                alreadyOpen=sorted(set(old["base"]["open"]) & set(new["base"]["open"])),
                beforeGross=old["exposure"]["grossMinor"], afterGross=new["exposure"]["grossMinor"],
                retained=sorted(before & after), reopened=sorted(before - after),
                restored=sorted(after - before), clearedBlocks=sorted(set(old["blocking"]) - set(new["blocking"])),
                addedBlocks=sorted(set(new["blocking"]) - set(old["blocking"])))


def present(data, prior=None):
    report = treasury.evaluate(data)
    changes_allowed = not report["historicalOnly"] and _advance_day(data) is not None
    history = _days(data)
    # Show a comparison with the last known state using the SAME full file.
    earlier = [d for d in history if d < report["cutoff"] and d >= atlas.SNAPSHOT]
    if prior is None and earlier:
        copy = deepcopy(data)
        copy["request"]["cutoff"] = earlier[-1]
        copy["request"].pop("previous", None)
        prior = treasury.evaluate(copy)
    return dict(input=data, result=report, days=history,
                comparison=_compare(prior, report) if prior else None,
                form=_form(data) if changes_allowed else None, nextDay=_advance_day(data) if changes_allowed else None,
                controls=_options(data) if changes_allowed else [], alternatives=_choices(data, report) if changes_allowed else [])


def _request(body):
    op = body["op"]
    if op == "start":
        atlas.fields(body, ("op", "example"))
        return present(example(body["example"]))
    atlas.fields(body, ("op", "input", "digest", "fields"))
    data = deepcopy(body["input"])
    prior = treasury.evaluate(data)
    require(prior["digest"] == body["digest"], "receipt")
    fields = body["fields"]
    if op == "view":
        require(fields in _days(data), "terms")
        # Inspection of a day without later evidence is still historical
        # when returning from a later review. Do not backdate an attestation.
        if (fields < prior["cutoff"] and data["register"]["state"] == "matched"
                and not any(day > fields for day in _record_dates(data))):
            data["register"]["state"] = "unknown"
        data["request"].update(cutoff=fields)
        data["request"].pop("previous", None)
        return present(data)
    if op == "register":
        # This exercise can raise a warning. It cannot independently clear one.
        require(fields in ("newer", "unknown") and data["register"]["state"] == "matched", "file")
        data["register"]["state"] = fields
    elif op in ("terms", "note", "controls"):
        require(not prior["historicalOnly"], "file")
        data = {"terms": _revise, "note": _note, "controls": _amend}[op](data, fields)
    else:
        raise TreasuryError("input")
    return present(data, prior)


def request(body):
    try:
        return _request(body)
    except TreasuryError:
        raise
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, ArithmeticError, RecursionError):
        raise TreasuryError("input") from None


def receive(body):
    """Read each document independently, preserving duplicate keys for strict decoding."""
    try:
        if body.get("op") == "exercise":
            atlas.fields(body, ("op", "on"))
            data = load(ROOT / "cases/treasury/limit.json")
            saved = treasury.evaluate(data)
            register = load(ROOT / "cases/treasury/register.json")
        else:
            atlas.fields(body, ("op", "on", "request", "saved", "statement"))
            require(body["op"] == "receive")
            def doc(name, limit):
                value = body[name]
                require(isinstance(value, str) and 0 < len(value.encode("utf-8")) <= limit)
                record = decode_json(value)
                require(isinstance(record, dict))
                return record
            data = doc("request", treasury.LIMIT)
            saved = doc("saved", 8 * treasury.LIMIT)
            register = doc("statement", 16384) if body["statement"] is not None else None
        return treasury_recheck.recheck(data, saved, body["on"], register)
    except TreasuryError:
        raise
    except (ValueError, TypeError, KeyError, AttributeError, OSError, RecursionError):
        raise TreasuryError("input") from None
