"""One local entry point for dated review packets. Never accepts a cached verdict."""
import argparse
from copy import deepcopy
import json
import sys

from jsonschema.exceptions import ValidationError

from . import atlas, atlas_advance, brief, diligence
from .records import ROOT, canonical, decode_json, digest, load
from .service import EngineUnavailable

REQUEST = "decision-request/1"
RESULT = "decision-route/1"
MAX_BYTES = 16 * 1024 * 1024
HISTORIES = {"supply-review/1": "supply", "decision-history/2": "decision"}
SOURCES = (atlas.SCHEMA, atlas.INTENT_SCHEMA, atlas_advance.SCHEMA)
STEPS = {"hold": "hold-proposal", "investigate": "seek-evidence", "human-review": "human-review"}
PERMISSIONS = ("execute", "approve", "publish")
MESSAGES = {
    "request": ["Use a dated decision-request/1 and a supported native input.", "請提供有截止日的 decision-request/1 與支援的原始輸入。"],
    "workflow": ["The packet does not match the expected review. Check the requested action.", "資料與指定審查不符，請核對要求的行動。"],
    "digest": ["The packet differs from the expected copy. Retrieve the trusted record.", "資料與預期版本不同，請取回可信紀錄。"],
    "packet": ["Review the packet, policy version, evidence and dates. No decision returned.", "請核對原始資料、政策版本、佐證及日期。未產生決策結果。"],
    "cutoff": ["Check the cutoff and comparison dates against the native history.", "請核對截止日、比較日與原始歷程。"],
    "engine": ["The local evaluator or its resources are unavailable.", "本機評估程式或資源無法使用。"],
    "input": ["Provide a readable UTF-8 JSON file within 16 MiB. Use unique keys and finite numbers.", "請提供可讀的 UTF-8 JSON 檔，大小上限 16 MiB，鍵名不得重複，數值須為有限值。"],
    "usage": ["Check python -m wse.route --help.", "請查看 python -m wse.route --help。"],
}


class RouteError(ValueError):
    def __init__(self, code):
        super().__init__(code)
        self.code = code

    def response(self):
        return {"version": "decision-error/1", "error": self.code, "message": list(MESSAGES[self.code])}


def _check(condition, code="request"):
    if not condition:
        raise RouteError(code)


def _history(workflow, packet, cutoff):
    native = brief.evaluate(workflow, packet)
    _check(native["cutoff"] == cutoff, "cutoff")
    status = {"yes": "human-review", "open": "investigate", "no": "hold"}[native["answer"]]
    blocked = [t["id"] for t in native["tasks"] if t["state"] == "no"]
    missing = [t["id"] for t in native["tasks"] if t["state"] != "no"]
    return native, dict(status=status, blocking=blocked, open=missing), native["excludedCount"]


def _source_findings(native):
    # The source library reports individual questions. Group them conservatively
    # for handoff without interpreting a new rule or inferring legal scope.
    blocked, missing = [], []
    for row in native["findings"]:
        if row["evaluation"] in ("condition-unmet", "blocked"):
            blocked.append(row["ruleId"])
        elif row["evaluation"] not in ("satisfied", "not-applicable"):
            missing.append(row["ruleId"])
    if not any(f["evaluation"] == "satisfied" for f in native["findings"]) and not (blocked or missing):
        missing.append("no-supported-applicable-check")
    if native["cutoff"] > native["context"]["actionDate"]:
        missing.append("past-action-date")
    manual = native["coverageGaps"]
    status = "hold" if blocked else "investigate" if missing or manual else "human-review"
    return dict(status=status, blocking=blocked, open=missing, manualSources=manual)


def _dispatch(packet, cutoff, previous):
    _check(("schema" in packet) != ("version" in packet))
    schema = packet.get("schema", packet.get("version"))
    _check(isinstance(schema, str))
    if schema in HISTORIES:
        _check(previous is None, "cutoff")
        name = HISTORIES[schema]
        return name, *_history(name, packet, cutoff)
    if schema in SOURCES:
        if schema != atlas_advance.SCHEMA:
            _check(all(row["id"] != atlas_advance.POLICY for row in packet["sources"]), "workflow")
        result = atlas.assess(packet, atlas.catalog(), cutoff, previous)
        count = result["excludedLater"]
        if schema == atlas_advance.SCHEMA:
            return "advance", result, result["advanceReview"], count + result["excludedLaterSnapshots"]
        return "sources", result, _source_findings(result), count
    if schema == diligence.SCHEMA:
        result = diligence.compare(packet, cutoff, previous)
        count = sum(row["recorded"] > cutoff for row in packet["records"])
        return result["case"], result, result, count
    if schema == "wse-capacity/1":
        from . import capacity
        _check(previous is None, "cutoff")
        result = capacity.review(packet, cutoff)
        return "capacity", result, result, result["excludedLater"]
    if schema == "wse-scope-match/1":
        from . import scope_match
        _check(previous is None, "cutoff")
        result = scope_match.review(packet, cutoff)
        _check(result["case"] == packet["case"] and result["context"] == packet["context"]
               and result["subject"] == packet["subject"], "packet")
        _check(set(PERMISSIONS) == result["permissions"].keys(), "packet")
        return "match", result, result, result["excludedLater"]
    raise RouteError("request")


def _step(name, status, native, decision, excluded):
    if excluded:
        return ["Decision owner", "決策負責人"], brief.HISTORICAL
    if name in HISTORIES.values() or name == "match":
        return native["owner"], native["nextStep"]
    if name in ("acquisition", "bond"):
        owner = ["Deal team", "交易團隊"] if name == "acquisition" else ["Credit team", "信用分析團隊"]
        step = {
            "hold": ["Challenge the failed assumption before relying on it.", "請先釐清未通過的假設，再決定能否採用。"],
            "investigate": ["Resolve the open evidence requests for this assumption.", "請補齊此項假設所需的佐證。"],
            "human-review": ["Refer this assumption to the committee. Review the wider transaction separately.", "將此項假設送交委員會，整筆交易須另行審查。"],
        }
        return owner, step[status]
    if name == "capacity":
        return ["Board and finance", "董事會與財務團隊"], {
            "hold": ["Keep this commitment on hold. Check which alternatives satisfy the mandate.", "暫緩承諾，檢查哪些替代方案符合授權條件。"],
            "investigate": ["Confirm the missing terms and evidence for the requested option.", "請確認所選方案未決的條件及佐證。"],
            "human-review": brief.HUMAN,
        }[status]
    owner = ["Treasury reviewer", "資金調度審查者"] if name == "advance" else ["Review lead", "審查負責人"]
    if status == "human-review":
        return owner, brief.HUMAN
    ids = decision["blocking"] or decision["open"]
    if "gross-limit" in ids:
        return owner, (["Keep the advance on hold. Resolve the excess before resubmission.", "暫緩預付，先處理超限金額再重新送審。"]
                       if status == "hold" else ["Establish gross exposure and the applicable limit.", "請確認曝險總額與適用上限。"])
    if name == "advance" and status == "investigate" and "wse-advance.account" in ids:
        if "wse-advance.discharge" in ids:
            return owner, [
                "Verify the payee and account through a known contact outside the change request. Ask legal whether paying this party settles the invoice.",
                "透過變更通知以外的既有聯絡管道核對收款人及帳戶。請法務確認付給此人能否清償貨款。"]
        return owner, ["Verify the payee, account and instruction independently with a known contact.",
                       "透過既有聯絡管道獨立確認收款人、帳戶及付款指示。"]
    if "past-action-date" in ids:
        return owner, ["Verify the proposed date and review a current packet.", "核對提案日期並重審最新資料。"]
    rows = {row["ruleId"]: row for row in native["findings"]}
    if ids and ids[0] in rows and rows[ids[0]]["nextStep"]:
        return owner, rows[ids[0]]["nextStep"]
    return owner, ["Resolve coverage and manual sources before referral.", "請先確認審查範圍與須人工核對的來源。"]


def _check_authority(node):
    """Refuse conflicting grants, including in a previous or nested assessment."""
    if isinstance(node, list):
        for value in node:
            _check_authority(value)
    elif isinstance(node, dict):
        if "permissions" in node:
            rights = node["permissions"]
            _check(isinstance(rights, dict) and all(v is False for v in rights.values()), "packet")
        _check(node.get("executionAuthorized", False) is False, "packet")
        for value in node.values():
            _check_authority(value)


def _evaluate(request):
    required = {"version", "packet", "cutoff"}
    _check(isinstance(request, dict) and required <= request.keys() <= required | {"previous", "expectedPacketSha256", "expectedWorkflow"})
    _check(request["version"] == REQUEST and isinstance(request["packet"], dict))
    _check(len(canonical(request)) <= MAX_BYTES, "input")
    packet = request["packet"]
    sha = digest(canonical(packet))
    _check(request.get("expectedPacketSha256", sha) == sha, "digest")
    try:
        cutoff = atlas.day(request["cutoff"])
        previous = atlas.day(request["previous"]) if "previous" in request else None
    except (ValueError, TypeError):
        raise RouteError("cutoff") from None
    _check(previous is None or previous < cutoff, "cutoff")
    name, native, decision, excluded = _dispatch(packet, cutoff, previous)
    _check(request.get("expectedWorkflow", name) == name, "workflow")
    _check(type(excluded) is int and excluded >= 0 and native["cutoff"] == cutoff, "packet")
    _check_authority(native)
    if name in HISTORIES.values():
        _check({"execute", "publish"} <= native["permissions"].keys(), "packet")
    else:
        _check(native["executionAuthorized"] is False, "packet")
    if name == "advance":
        _check(decision["executionAuthorized"] is False, "packet")
        if previous:
            _check(native["comparison"]["previousAdvanceReview"]["executionAuthorized"] is False, "packet")
    status = decision["status"]
    _check(status in STEPS and bool(decision["blocking"]) == (status == "hold"), "packet")
    manual = decision.get("manualSources", [])
    _check((status == "human-review") == (not decision["blocking"] and not decision["open"] and not manual), "packet")
    action = native["date"] if name in HISTORIES.values() else native["context"]["actionDate"]
    # Do not convert an expired finding or an earlier view into current work.
    historical = bool(excluded) or cutoff > action
    handoff = "reassess" if historical else STEPS[status]
    if name == "match":
        _check(native["handoff"] == handoff, "packet")
    if cutoff > action and not excluded:
        owner, step = ["Decision owner", "決策負責人"], ["The action date has passed. Reassess the proposal.", "預定日期已過，請重審提案。"]
    else:
        owner, step = _step(name, status, native, decision, excluded)
    result = dict(version=RESULT, workflow=name, cutoff=cutoff, actionDate=action,
                  packetSha256=sha, requestSha256=digest(canonical(request)),
                  status=status, handoff=handoff, historicalOnly=historical, excludedLater=excluded,
                  blocking=decision["blocking"], open=decision["open"], manualSources=manual,
                  owner=owner, nextStep=step, permissions=dict.fromkeys(PERMISSIONS, False),
                  native=native)
    return deepcopy(dict(**result, digest=digest(canonical(result))))


def evaluate(request):
    """Replay a JSON-compatible request. Fixed errors do not echo private fields."""
    try:
        return _evaluate(request)
    except RouteError:
        raise
    except (EngineUnavailable, OSError):
        raise RouteError("engine") from None
    except (ValueError, TypeError, IndexError, KeyError, AttributeError, ArithmeticError,
            RecursionError, ValidationError):
        raise RouteError("packet") from None


def read(raw):
    try:
        _check(len(raw) <= MAX_BYTES, "input")
        return decode_json(raw.decode("utf-8"))
    except (ValueError, RecursionError):
        raise RouteError("input") from None


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        raise RouteError("usage")


def main(argv=None):
    cmd = _Parser(prog="python -m wse.route", description=__doc__, allow_abbrev=False)
    cmd.add_argument("file", nargs="?", help="Decision request JSON or - for standard input")
    cmd.add_argument("--describe", action="store_true", help="Print the request and response contract")
    try:
        args = cmd.parse_args(argv)
        _check(bool(args.file) != args.describe, "usage")
        if args.describe:
            result = load(ROOT / "docs/decision-route-v1.json")
        else:
            try:
                if args.file == "-":
                    raw = sys.stdin.buffer.read(MAX_BYTES + 1)
                else:
                    with open(args.file, "rb") as fp:
                        raw = fp.read(MAX_BYTES + 1)
            except OSError:
                raise RouteError("input") from None
            result = evaluate(read(raw))
        print(json.dumps(result, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False))
    except RouteError as exc:
        print(canonical(exc.response()).decode(), file=sys.stderr)
        return 1 if exc.code == "engine" else 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
