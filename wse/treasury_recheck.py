"""Reproduce a saved review and check its handoff against a separate, dated statement.

The file owner must supply the latest statement through an independent channel.
Neither a digest nor the exercise authenticates that channel or a human identity.
"""

import argparse
import json
import re
import sys
from unicodedata import normalize

from . import atlas, route, treasury, treasury_guard
from .records import canonical, decode_json
from .service import EngineUnavailable

REGISTER = "treasury-register/1"
RESULT = "treasury-recheck/1"
FIELDS = ("version", "profile", "subjectSha256", "fileSha256", "checkedOn",
          "actionDate", "state", "custodian", "ref")
STATES = ("matched", "newer", "unknown")
require = treasury.require


def _read_statement(record):
    atlas.fields(record, FIELDS)
    require(record["version"] == REGISTER, "file")
    require(record["state"] in STATES and isinstance(record["profile"], str), "file")
    for field in ("custodian", "ref", "profile"):
        atlas.input_names(record, (field,))
    for field in ("custodian", "ref"):
        treasury._opaque(record[field])
    for field in ("subjectSha256", "fileSha256"):
        require(re.fullmatch("[0-9a-f]{64}", record[field]), "file")
    for field in ("actionDate", "checkedOn"):
        treasury._day(record[field])


def _recheck(data, saved, on, record):
    on = treasury._day(on)
    # Exact comparison includes prior restrictions, nested authority and installed build.
    treasury.verify(data, saved)
    reasons = list(saved["staleReasons"])
    if on != saved["cutoff"]:
        reasons.append("different-review-day")
    if on > saved["actionDate"] and "past-action" not in reasons:
        reasons.append("past-action")
    if record is None:
        reasons.append("no-independent-statement")
    else:
        _read_statement(record)
        if record["state"] != "matched":
            reasons.append("statement-" + record["state"])
        comparisons = (
            ("profile", treasury.PROFILE, "different-buyer-policy"),
            ("subjectSha256", treasury._subject(data["request"]), "different-proposal"),
            ("checkedOn", on, "different-statement-day"),
            ("actionDate", saved["actionDate"], "different-action-date"),
            ("fileSha256", saved["fileSha256"], "different-revision"),
        )
        reasons.extend(reason for key, value, reason in comparisons if record[key] != value)
        authors = {normalize("NFKC", r["reviewer"]).strip().casefold()
                   for r in data["dossiers"] + data["request"]["packet"]["records"]}
        if record["custodian"] in authors:
            reasons.append("reviewer-is-custodian")
    handoff = treasury_guard.decide(bool(reasons), bool(saved["blocking"]),
                                   bool(saved["open"] or saved["manualSources"]))
    require(handoff == ("reassess" if reasons else saved["handoff"]), "engine")
    if reasons:
        owner = ["File owner", "檔案負責人"]
        step = ["Obtain the current file and a separate same-day register statement. Run a new review.",
                "請取得最新檔案及另行提供的當日登錄證明，再重新審查。"]
    else:
        owner, step = saved["owner"], saved["nextStep"]
    # The last visible row may predate the last row in the complete request.
    # Copy only the identifiers and figures needed to recognize the dated payment.
    native = saved["base"]["native"]
    snapshot = native["context"]["advances"][-1]
    payment = {key: snapshot[key] for key in ("beneficiaryId", "accountToken", "instructionRef", "recordedOn")}
    payment.update({key: saved["exposure"][key] for key in (
        "currency", "advanceMinor", "grossMinor", "limitMinor", "minimumExcessMinor")})
    body = dict(version=RESULT, reviewedOn=on, cutoff=saved["cutoff"], actionDate=saved["actionDate"],
                savedPayment=payment,
                savedStatus=saved["status"], savedHandoff=saved["handoff"], savedResultSha256=saved["digest"],
                fileSha256=saved["fileSha256"], requestSha256=saved["requestSha256"],
                statementSha256=treasury.sha(record) if record else None,
                handoff=handoff, historicalOnly=bool(reasons), staleReasons=reasons,
                blocking=list(saved["blocking"]), open=list(saved["open"]), manualSources=list(saved["manualSources"]),
                owner=list(owner), nextStep=list(step), permissions=dict.fromkeys(route.PERMISSIONS, False),
                execution=dict(**treasury_guard.provenance(),
                               comparisonSha256=saved["execution"]["buyerModules"]["treasury_recheck"]))
    route._check_authority(body)
    # Include work after replay in the integrity boundary. A live edit requires a restart.
    require(treasury._installation() == [native["execution"]["binarySha256"],
                                         native["execution"]["evidenceBinarySha256"],
                                         saved["execution"]["binarySha256"]] and
            saved["execution"]["targetLockSha256"] == body["execution"]["targetLockSha256"] and
            saved["execution"]["binarySha256"] == body["execution"]["binarySha256"], "engine")
    return dict(**body, digest=treasury.sha(body))


def recheck(data, saved, on, statement=None):
    """Only a dated file comparison. No authentication, approval or release."""
    try:
        return _recheck(data, saved, on, statement)
    except treasury.TreasuryError:
        raise
    except (EngineUnavailable, OSError):
        raise treasury.TreasuryError("engine") from None
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, RecursionError, OverflowError):
        raise treasury.TreasuryError("input") from None


def _file(path, limit):
    with open(path, "rb") as stream:
        raw = stream.read(limit + 1)
        require(0 < len(raw) <= limit)
        record = decode_json(raw.decode("utf-8"))
        require(isinstance(record, dict))
        return record


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.error = lambda _: require(False, "usage")
    p.add_argument("request")
    p.add_argument("result")
    p.add_argument("--on", required=True, help="Local review day, YYYY-MM-DD")
    p.add_argument("--statement", help="Separate, dated register JSON. Missing means reassess.")
    try:
        args = p.parse_args(argv)
        data = _file(args.request, treasury.LIMIT)
        saved = _file(args.result, 8 * treasury.LIMIT)
        record = _file(args.statement, 16384) if args.statement else None
        reply = recheck(data, saved, args.on, record)
        print(json.dumps(reply, indent=2, ensure_ascii=False, allow_nan=False))
    except (OSError, RecursionError, ValueError) as exc:
        err = exc if isinstance(exc, treasury.TreasuryError) else treasury.TreasuryError("input")
        detail = err.response()
        if err.code == "usage":
            detail["message"] = ["Supply request, result and --on DATE. Optionally add --statement FILE.",
                                 "請提供輸入檔、結果檔及 --on 日期，可另加 --statement 檔名。"]
        print(canonical(detail).decode(), file=sys.stderr)
        return 1 if err.code == "engine" else 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
