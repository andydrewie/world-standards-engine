"""Reconcile a single TWSE snapshot. Reported stages never authorize payment."""
import argparse
from datetime import date
import json
from pathlib import Path
import re

from .portfolio import number, require
from .records import ROOT, canonical, decode_json, digest, load

SNAPSHOT = ROOT / "research/replay/distributions/snapshot.json"
PIN = "b46471baccb3eb456f771f7db28490535e6282243c0fdd8d39fff07fdbc23787"
ROSTER = "aaed5259e21ca37d5ceae2e87c7bacc3af73cd098f241a0ba7158fc0fe170fdc"


def _day(value):
    require(re.fullmatch("[0-9]{7}", value), "Invalid ROC date")
    return date(1911 + int(value[:3]), int(value[3:5]), int(value[5:])).isoformat()


def _integer(value):
    require(re.fullmatch("-?[0-9]+", value), "Missing or non-integral amount")
    return int(value)


def _capital(row):
    """No allocation by division of rounded per-share amounts."""
    earnings, legal, capital = map(number, row[14:17])
    require(min(earnings, legal, capital) >= 0, "Negative per-share source")
    if not capital:
        return 0
    return None if earnings or legal else _integer(row[17])


def _check_original(path, snapshot, entities):
    raw = Path(path).read_bytes()
    source = snapshot["source"]
    require(digest(raw) == source["sha256"], "Different original response. Review as a new snapshot.")
    records = decode_json(raw)
    require(len(records) == source["rowCount"], "Original row count changed")
    selected = []
    for i, row in enumerate(records):
        if row["公司代號"][:4] in entities:
            require(list(row)[:22] == snapshot["columns"], "Different original field order")
            selected.append(dict(rowIndex=i, rowSha256=digest(canonical(row)),
                                 values=list(row.values())[:22]))
    require(selected == snapshot["rows"], "Incomplete projection or different field values")


def _evaluate(snapshot, entities):
    source, classes = snapshot["source"], snapshot["classes"]
    grouped, seen = {}, set()
    for entry in snapshot["rows"]:
        row = entry["values"]
        code = row[1]
        require(_day(row[0]) == source["tableDate"], "Conflicting table date")
        if code in classes:
            issuer = classes[code]["parent"]
            expected = classes[code]["shortZh"]
        else:
            require(code in entities, "Unreviewed issuer or class")
            issuer = code
            expected = entities[issuer]["shortZh"]
        require(row[2] == expected, "Security name mismatch")
        # A series, board date or period mismatch must leave an orphan, never an inferred match.
        key = (issuer, *row[4:9])
        group = grouped.setdefault(key, {})
        require(code not in group, "Duplicate security in one decision")
        group[code] = entry
        seen.add(code)
    require(seen == set(entities) | set(classes), "Incomplete security coverage")

    results = []
    for (code, *_), group in grouped.items():
        require(code in group, "Class has no matching ordinary security")
        common = group[code]
        row, entity = common["values"], entities[code]
        period_start, period_end = map(_day, row[6].split("~"))
        board_date, meeting = _day(row[8]), _day(row[9]) if row[9] else None
        require(period_start <= period_end <= board_date <= source["tableDate"], "Period mismatch")
        require(meeting is None or board_date <= meeting <= source["tableDate"], "Meeting mismatch")
        require(period_end[:4] == str(int(row[4]) + 1911), "Wrong dividend year")
        class_cash, receipts = {}, {}
        for security, entry in group.items():
            if security == code:
                continue
            other = entry["values"]
            require(other[3:14] == row[3:14], "Different resolution stage, dates or earnings basis")
            require(_capital(other) == 0 and number(other[15]) == 0 and number(other[14]) > 0,
                    "Class cash requires a separate funding analysis")
            class_cash[security] = _integer(other[17])
            receipts[security] = dict(rowIndex=entry["rowIndex"], rowSha256=entry["rowSha256"],
                                      shortZh=other[2])
        distributable, ending = map(_integer, row[12:14])
        cash = _integer(row[17])
        residual = distributable - ending - cash
        adjusted = residual - sum(class_cash.values())
        capital = _capital(row)
        receipt = dict(source, rowIndex=common["rowIndex"], rowSha256=common["rowSha256"],
                       classRows=receipts, rosterSha256=ROSTER)
        results.append(dict(
            code=code, name=entity["name"], shortZh=row[2], businessId=entity["businessId"],
            period=f"{period_end[:4]} {row[5]} ({period_start} – {period_end})",
            boardDate=board_date, shareholderDate=meeting, stage=row[3], cash=cash,
            distributable=distributable, ending=ending, residual=residual, shares=_integer(row[21]),
            classCash=class_cash, adjusted=adjusted, impliedCapitalCash=capital,
            finalResidual=None if capital is None else adjusted + capital, receipt=receipt,
        ))
    return results


def distributions(original=None):
    """Read 25 issuer decisions. Optionally require a byte-identical full TWSE response."""
    data = SNAPSHOT.read_bytes()
    require(digest(data) == PIN, "Snapshot changed. Review the new projection.")
    snapshot = decode_json(data)
    roster = load(ROOT / "research/board/entities.json")
    identities = [[r[k] for k in ("code", "shortZh", "name", "businessId")] for r in roster]
    require(digest(canonical(identities)) == ROSTER, "Issuer roster changed")
    entities = {r["code"]: r for r in roster}
    if original is not None:
        _check_original(original, snapshot, entities)
    return _evaluate(snapshot, entities)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path, help="Check every source row against the retained projection")
    args = parser.parse_args()
    try:
        print(json.dumps(distributions(args.original), ensure_ascii=False, indent=2))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
