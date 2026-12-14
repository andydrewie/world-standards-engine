"""Compare two pinned capacity or scope review requests locally. No action is authorized."""

import argparse
import json
import sys

from jsonschema import Draft202012Validator, FormatChecker

from . import route
from .records import ROOT, canonical, digest, load


CONTRACT = Draft202012Validator(load(ROOT / "docs/decision-route-v1.json"), format_checker=FormatChecker())
WORKFLOWS = {"capacity": "wse-capacity/1", "match": "wse-scope-match/1"}
WARNING = [
    "Use only current.handoff. A missing ID does not establish clearance. Confirm the latest file separately.",
    "請只依 current.handoff 辦理。項目不再列出並不代表已通過，請另行確認檔案是否為最新版。",
]
ERRORS = {
    "usage": "Use python -m wse.transfer_review PREVIOUS CURRENT [--json] [--check SHA256].",
    "binding": "Provide two decision-request/1 files with expectedWorkflow and expectedPacketSha256.",
    "scope": "Compare the same capacity or scope proposal, action, roles, purpose and policy only.",
    "dates": "Provide a strictly later second cutoff.",
    "history": "Preserve the previous records and terms in order. Append only later observations.",
    "receipt": "Stop and check the trusted inputs, result digests and evaluator versions.",
}


class TransferError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(ERRORS[code])


def _require(condition, code):
    if not condition:
        raise TransferError(code)


def _review(request):
    _require(isinstance(request, dict) and request.get("version") == route.REQUEST
             and isinstance(request.get("packet"), dict)
             and {"expectedWorkflow", "expectedPacketSha256"} <= request.keys(), "binding")
    packet, workflow = request["packet"], request["expectedWorkflow"]
    _require(isinstance(workflow, str) and workflow in WORKFLOWS and packet.get("schema") == WORKFLOWS[workflow],
             "scope")
    result = route.evaluate(request)
    _require(CONTRACT.is_valid(result) and result["version"] == route.RESULT
             and result["workflow"] == workflow
             and result["cutoff"] == request["cutoff"]
             and result["actionDate"] == packet["context"]["actionDate"]
             and result["packetSha256"] == request["expectedPacketSha256"]
             and result["requestSha256"] == digest(canonical(request))
             and result["digest"] == digest(canonical({k: v for k, v in result.items() if k != "digest"})),
             "receipt")
    native = result["native"]
    identity = ("context", "requestedAction") if workflow == "capacity" else ("context", "case", "subject")
    shared = ("cutoff", "handoff", "status", "blocking", "open", "excludedLater", "permissions")
    _require(native.get("executionAuthorized") is False
             and all(native.get(k) == packet[k] for k in identity)
             and all(native.get(k) == result[k] for k in shared), "receipt")
    return result


def _check_history(previous, current):
    """A correction is a new dated observation, never an edit to the previous file."""
    _require(previous["cutoff"] < current["cutoff"], "dates")
    old, new = previous["packet"], current["packet"]
    histories = {"records": "recorded"}
    if previous["expectedWorkflow"] == "capacity":
        histories["terms"] = "recordedOn"
    # Bind everything outside the histories, including each role and the exact subject.
    _require(old.keys() == new.keys() and all(old[k] == new[k] for k in old.keys() - histories.keys()), "scope")
    for key, field in histories.items():
        end = len(old[key])
        _require(new[key][:end] == old[key] and all(
            row[field] > previous["cutoff"] for row in new[key][end:]), "history")


def compare(previous, current, *, expected_digest=None):
    """Re-evaluate both requests and preserve both complete router replies."""
    before, after = _review(previous), _review(current)
    _require(before["workflow"] == after["workflow"], "scope")
    _check_history(previous, current)
    old, new = before["native"], after["native"]
    _require(old["policy"] == new["policy"] and all(
        old["engine"][k] == new["engine"][k]
        for k in ("ruleSemantics", "binarySha256", "evidenceBinarySha256")), "receipt")
    changes = {}
    for key in ("blocking", "open"):
        changes[key] = dict(added=[i for i in after[key] if i not in before[key]],
                            noLongerListed=[i for i in before[key] if i not in after[key]])
    report = dict(version="transfer-review/1", warning=list(WARNING), current=after,
                  previous=before, changes=changes)
    report["digest"] = digest(canonical(report))
    _require(expected_digest is None or report["digest"] == expected_digest, "receipt")
    return report


def _items(values):
    return ", ".join(values) or "—"


def _summary(report):
    current = report["current"]
    native = current["native"]
    subject = native.get("case") or native["requestedAction"]
    lines = [f"{current['workflow']} / {subject} · {native['context']['proposalId']} · "
             f"action {current['actionDate']} · {native['policy']['id']}", report["warning"][0]]
    issues = {key for when in ("previous", "current") for group in ("blocking", "open")
              for key in report[when][group]}
    for label in ("current", "previous"):
        result = report[label]
        native = result["native"]
        guidance = result["nextStep"][0] if label == "current" else "For comparison only."
        lines.extend([
            f"{label} {result['cutoff']} · handoff={result['handoff']} · "
            f"status={result['status']} · excludedLater={result['excludedLater']}",
            f"  {result['owner'][0]} · {guidance}",
            f"  blocking={_items(result['blocking'])} · open={_items(result['open'])}",
        ])
        if result["workflow"] == "capacity":
            option = next(o for o in native["alternatives"] if o["id"] == subject)
            balance = option["balance"] if option["balance"] is not None else "unknown"
            lines.append(f"  {native['policy']['unit']} · outlay={option['outlay']} · "
                         f"balance={balance} · floor={native['policy']['reserveFloor']}")
        for row in native["findings"]:
            key = row["ruleId"]
            if issues and key not in issues:
                continue
            if result["workflow"] == "capacity":
                if row["evidenceKey"] is None:
                    continue
                records = native["evidence"][row["evidenceKey"]]["latest"]
            else:
                records = [r for r in row["records"] if r["disposition"] == "current"]
            refs = _items([r["ref"] for r in records])
            lines.append(f"  {key} · {row.get('explanation', row['reason'])} · {refs}")
    for key, change in report["changes"].items():
        lines.append(f"{key} · added {_items(change['added'])} · no longer listed {_items(change['noLongerListed'])}")
    lines.append(" ".join(f"{k}={str(v).lower()}" for k, v in current["permissions"].items()))
    lines.append(f"comparison SHA256 {report['digest']}")
    return "\n".join(lines)


def _read(path):
    try:
        with open(path, "rb") as stream:
            return route.read(stream.read(route.MAX_BYTES + 1))
    except OSError:
        raise route.RouteError("input") from None


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m wse.transfer_review", description=__doc__, allow_abbrev=False)
    parser.error = lambda _: _require(False, "usage")
    parser.add_argument("previous", help="Earlier pinned decision request file")
    parser.add_argument("current", help="Later pinned decision request file")
    parser.add_argument("--json", action="store_true", help="Include both complete decision-route/1 replies")
    parser.add_argument("--check", metavar="SHA256", help="Require the trusted digest of the entire comparison")
    try:
        args = parser.parse_args(argv)
        result = compare(_read(args.previous), _read(args.current), expected_digest=args.check)
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else _summary(result))
    except route.RouteError as exc:
        print(canonical(exc.response()).decode(), file=sys.stderr)
        return 1 if exc.code == "engine" else 2
    except TransferError as exc:
        print(canonical(dict(version="transfer-error/1", error=exc.code, message=str(exc))).decode(), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
