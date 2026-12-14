"""A blank, scoped reviewer worksheet. Never infer evidence from cell labels."""

import csv
import json
from pathlib import Path

from .atlas import assertion_binding, review_checks, require, validate
from .records import canonical, digest

FIXED = ("Source", "Kind", "Key", "Lane", "Question", "Evidence", "Locator", "Edition", "URL",
         "Proposal", "Entity", "Site", "Period", "Action", "Packet")
ORIGINAL = ("State", "Recorded", "Reviewer", "Reference")
INPUTS = ORIGINAL + ("EvidenceEntity", "EvidenceSite", "EvidencePeriod")
HEADERS = INPUTS + FIXED
ADVANCE_INPUTS = INPUTS + ("ValidThrough",)
ADVANCE_HEADERS = ADVANCE_INPUTS + FIXED + ("AdvanceSnapshot",)


def safe(value):
    # Keep untrusted cells literal if opened in a spreadsheet.
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def rows(packet, directory, zh, legacy=False):
    sources = validate(packet, directory)
    # Bind the layout too. Dropping the new evidence columns must never silently
    # reassign a mismatched document to the target through the legacy reader.
    stamp = digest(canonical(packet if legacy else ["worksheet/2", packet]))
    ctx = packet["context"]
    extra = []
    if "advances" in ctx:
        extra = [json.dumps(ctx["advances"][-1], ensure_ascii=False, sort_keys=True)]
    for key, question in review_checks(sources).items():
        src = sources[key.partition(".")[0]]
        base = [src["name"], src["kind"], key]
        scope = ["Does this question apply to this activity, entity, site, period and edition?",
                 "此項問題是否適用於本次活動、主體、場址、期間與版本？"]
        rationale = ["Review the adoption basis, effective date, scope and exceptions. Record the reason.",
                     "確認採用依據、生效日期、範圍及例外情形，並記錄理由。"]
        for lane in ("scope", "evidence"):
            q = question["question"][zh]
            need = question["need"][zh]
            if lane == "scope":
                q, need = scope[zh] + " " + q, rationale[zh]
            yield list(map(safe, [*base, lane, q, need, question["locator"], src["edition"],
                                  src["url"], ctx["proposal"], ctx["entity"], ctx["site"], ctx["period"],
                                  "Decision / " + ctx["actionDate"], stamp, *extra]))


def worksheet(packet, directory, language, output):
    items = list(rows(packet, directory, language == "zh-Hant"))
    require(items, "Reference-only selection. Review source locators manually.")
    with Path(output).open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        advance = "advances" in packet["context"]
        writer.writerow(ADVANCE_HEADERS if advance else HEADERS)
        for row in items:
            writer.writerow([""] * len(ADVANCE_INPUTS if advance else INPUTS) + row)
    return {"file": str(output), "rows": len(items), "manual": [
        s["id"] for s in packet["sources"] if not directory[s["id"]].get("checks")]}


def apply_sheet(packet, directory, path):
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = tuple(next(reader, []))
        allowed = (ADVANCE_HEADERS,) if "advances" in packet["context"] else (HEADERS, ORIGINAL + FIXED)
        require(header in allowed, "Worksheet headers changed")
        return _apply_rows(packet, directory, reader, header)


def _apply_rows(packet, directory, reader, header):
    legacy = header == ORIGINAL + FIXED
    advance = header == ADVANCE_HEADERS
    offset = len(ADVANCE_INPUTS if advance else ORIGINAL if legacy else INPUTS)
    by_language = []
    for zh in (False, True):
        by_language.append({(r[2], r[3]): r for r in rows(packet, directory, zh, legacy)})
    expected, seen, additions = set(by_language[0]), set(), []
    for i, row in enumerate(reader, 2):
        require(len(row) == len(header), f"Invalid worksheet row {i}")
        fixed = row[offset:]
        key, lane = fixed[2:4]
        pair = (key, lane)
        require(pair not in seen and pair in expected, f"Duplicate or unknown row {i}")
        seen.add(pair)
        require(any(fixed == group[pair] for group in by_language),
                f"Row {i} changed or belongs to a different packet. Start with a fresh sheet.")
        if any(row[:offset]):
            state, recorded, reviewer, ref = row[:len(ORIGINAL)]
            entity, site, period = [""] * 3 if legacy else row[len(ORIGINAL):len(INPUTS)]
            extra = {}
            if advance:
                require(recorded >= packet["context"]["advances"][-1]["recordedOn"],
                        "Review predates the latest advance")
                if row[len(INPUTS)]:
                    extra["validThrough"] = row[len(INPUTS)]
            source = directory[key.partition(".")[0]]
            context = assertion_binding(packet["context"], source, key, lane,
                                        evidence_entity=entity or None,
                                        evidence_site=site or None, evidence_period=period or None)
            additions.append(dict(key=key, lane=lane, state=state, recorded=recorded,
                                  reviewer=reviewer, ref=ref, **context, **extra))
    require(seen == expected and additions, "Restore missing rows or enter at least one complete record")
    result = {**packet, "records": [*packet["records"], *additions]}
    validate(result, directory)
    return result
