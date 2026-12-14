"""Compare documented first receipt with one meeting cutoff. No decision evaluation."""

import argparse
from datetime import UTC, datetime
import json
import re
import sys

from .atlas import fields, input_names, require
from .records import ROOT, canonical, decode_json, digest, load

SCHEMA = "wse-receipt/1"
EXAMPLE = ROOT / "cases/receipt/meeting.json"
STAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?"
    r"(?:Z|[+-](?:(?:0[0-9]|1[0-3]):[0-5][0-9]|14:00))"
)


def _instant(stamp, field):
    # fromisoformat alone accepts unzoned input and truncates long fractions.
    error = f"Use an exact {field} with seconds and Z or an explicit UTC offset"
    require(isinstance(stamp, str) and STAMP.fullmatch(stamp) and not stamp.endswith("-00:00"), error)
    try:
        return datetime.fromisoformat(stamp).astimezone(UTC)
    except (ValueError, OverflowError) as exc:
        raise ValueError(error) from exc


def _time(row, field):
    return None if row[field] is None else _instant(row[field], field)


def _ids(row, *keys):
    input_names(row, keys)
    for key in keys:
        require(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", row[key]), f"Invalid {key} identifier")


def _when(instant, cutoff):
    if instant is None:
        return "unknown"
    if instant == cutoff:
        return "at"
    return "before" if instant < cutoff else "after"


def _finding(claims, issued, cutoff):
    """All claims concern the same first arrival. A disagreement needs review."""
    times = {arrival for arrival, _ in claims.values() if arrival is not None}
    # Each matching entry documents a receipt. Even without a precise
    # arrival time it cannot have been logged before the first delivery.
    # Use this upper bound only to catch conflicts. Never impute a time.
    logged = [entry for _, entry in claims.values() if entry is not None]
    result = dict(refs=sorted(claims), receivedAtUtc=None)
    if not times:
        if logged and issued is not None and min(logged) < issued:
            return dict(result, state="conflict", reason="receipt-log-before-issue")
        return dict(result, state="unknown" if claims else "missing")
    if len(times) > 1:
        return dict(result, state="conflict", reason="different-first-receipts")
    received = times.pop()
    if issued is not None and received < issued:
        return dict(result, state="conflict", reason="receipt-before-issue")
    if logged and min(logged) < received:
        return dict(result, state="conflict", reason="receipt-log-before-first-receipt")
    return dict(result, state=_when(received, cutoff), receivedAtUtc=received.isoformat().replace("+00:00", "Z"))


def check(packet):
    """Compare records logged strictly before the meeting with the full supplied set."""
    fields(packet, ("schema", "meeting", "document", "records"))
    require(packet["schema"] == SCHEMA, "Unsupported receipt packet")
    meeting, document, records = packet["meeting"], packet["document"], packet["records"]
    fields(meeting, ("ref", "recipient", "cutoff"))
    _ids(meeting, "ref", "recipient")
    cutoff = _instant(meeting["cutoff"], "cutoff")
    fields(document, ("ref", "revision", "correctsRevision", "issuedAt", "effectiveAt"))
    _ids(document, "ref", "revision")
    if document["correctsRevision"] is not None:
        _ids(document, "correctsRevision")
        require(document["correctsRevision"] != document["revision"], "A correction needs a new revision")
    issued, effective = _time(document, "issuedAt"), _time(document, "effectiveAt")
    target = dict(document=document["ref"], revision=document["revision"], recipient=meeting["recipient"])
    require(isinstance(records, list) and len(records) <= 512, "Supply up to 512 receipt records")
    refs, earlier, all_claims, trace = set(), {}, {}, []
    for row in records:
        fields(row, ("ref", *target, "receivedAt", "recordedAt"))
        _ids(row, "ref", *target)
        ref = row["ref"]
        require(ref.casefold() not in refs, "Each receipt record needs a distinct reference")
        refs.add(ref.casefold())
        received, recorded = _time(row, "receivedAt"), _time(row, "recordedAt")
        require(recorded is None or received is None or received <= recorded, "Receipt logged before arrival")
        differences = [k for k, value in target.items() if row[k] != value]
        trace.append(dict(**row, differences=differences, receiptTiming=_when(received, cutoff),
                          logTiming=_when(recorded, cutoff)))
        if not differences:
            all_claims[ref] = (received, recorded)
            if recorded is not None and recorded < cutoff:
                earlier[ref] = all_claims[ref]

    return dict(
        version="receipt-check/1", packetSha256=digest(canonical(packet)), cutoffRule="strictly-before",
        meeting=meeting.copy(), document=document.copy(),
        issueTiming=_when(issued, cutoff), effectiveTiming=_when(effective, cutoff),
        beforeCutoff=_finding(earlier, issued, cutoff), allRecords=_finding(all_claims, issued, cutoff),
        records=sorted(trace, key=lambda r: r["ref"]), permissions=dict(approve=False, execute=False, publish=False),
        limits=["reported-first-receipt-only", "sources-unauthenticated", "reading-and-reliance-unverified"],
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", help="Local JSON packet or - for standard input")
    args = parser.parse_args()
    try:
        packet = decode_json(sys.stdin.read()) if args.packet == "-" else load(args.packet)
        print(json.dumps(check(packet), indent=2, sort_keys=True))
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
