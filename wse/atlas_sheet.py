"""A blank, scoped reviewer worksheet. Never infer evidence from cell labels."""

import csv
from pathlib import Path

from .atlas import binding, review_checks, require, validate
from .records import canonical, digest

FIXED = ("Source", "Kind", "Key", "Lane", "Question", "Evidence", "Locator", "Edition", "URL",
         "Proposal", "Entity", "Site", "Period", "Action", "Packet")
INPUTS = ("State", "Recorded", "Reviewer", "Reference")
HEADERS = INPUTS + FIXED


def safe(value):
    # Keep untrusted cells literal if opened in a spreadsheet.
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def rows(packet, directory, zh):
    sources = validate(packet, directory)
    stamp = digest(canonical(packet))
    ctx = packet["context"]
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
                                  "Decision / " + ctx["actionDate"], stamp]))


def worksheet(packet, directory, language, output):
    items = list(rows(packet, directory, language == "zh-Hant"))
    require(items, "Reference-only selection. Review source locators manually.")
    with Path(output).open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(HEADERS)
        for row in items:
            writer.writerow([""] * len(INPUTS) + row)
    return {"file": str(output), "rows": len(items), "manual": [
        s["id"] for s in packet["sources"] if not directory[s["id"]].get("checks")]}


def apply_sheet(packet, directory, path):
    by_language = []
    for zh in (False, True):
        by_language.append({(r[2], r[3]): r for r in rows(packet, directory, zh)})
    expected, seen, additions = set(by_language[0]), set(), []
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        require(next(reader, None) == list(HEADERS), "Worksheet headers changed")
        for i, row in enumerate(reader, 2):
            require(len(row) == len(HEADERS), f"Invalid worksheet row {i}")
            fixed = row[len(INPUTS):]
            key, lane = fixed[2:4]
            pair = (key, lane)
            require(pair not in seen and pair in expected, f"Duplicate or unknown row {i}")
            seen.add(pair)
            require(any(fixed == group[pair] for group in by_language),
                    f"Row {i} changed or belongs to a different packet. Start with a fresh sheet.")
            state, recorded, reviewer, ref = row[:len(INPUTS)]
            if any((state, recorded, reviewer, ref)):
                source = directory[key.partition(".")[0]]
                additions.append(dict(key=key, lane=lane, state=state, recorded=recorded,
                                      reviewer=reviewer, ref=ref,
                                      **binding(packet["context"], source, key, lane)))
    require(seen == expected and additions, "Restore missing rows or enter at least one complete record")
    result = {**packet, "records": [*packet["records"], *additions]}
    validate(result, directory)
    return result
