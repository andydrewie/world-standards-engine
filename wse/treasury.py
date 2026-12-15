"""An additional buyer review around a native decision request. Offline research only."""

import argparse
from copy import deepcopy
from datetime import date
import json
import re
import sys

from . import atlas, atlas_advance, board, route, service, treasury_brief, treasury_capital, treasury_guard, treasury_party
from .records import ROOT, canonical, decode_json, digest, load
from .service import EngineUnavailable

REQUEST = "treasury-request/1"
RESULT = "treasury-result/1"
PROFILE = "line-7-treasury/1"
LIMIT = 2 * 1024 * 1024
DATA = ROOT / "research/atlas"
# Integers crossing the browser boundary must survive a JSON round trip exactly.
MAX_CENTS = (2**53 - 1) // 2
ERRORS = {
    "input": ["Use a treasury JSON request with unique fields and whole cents.", "請使用欄位不重複的資金審查 JSON，金額以整數美分表示。"],
    "file": ["Check the file revision, buyer and prior evidence references.", "請核對檔案版本、買方及前次佐證編號。"],
    "terms": ["Check dates, payee details and USD amounts. Use a positive advance.", "請核對日期、收款資料及美元金額。預付款須大於零。"],
    "controls": ["Check the dated buyer records against the selected policy.", "請按所選政策核對有日期的買方紀錄。"],
    "engine": ["The evaluator is unavailable. Discard the pending result.", "無法執行評估。請勿採用待處理結果。"],
    "receipt": ["Review does not reproduce. Check the trusted request and evaluator versions.", "無法重現審查。請核對可信的輸入與評估版本。"],
    "usage": ["Choose a request file, - for stdin or --example NAME.", "請選擇輸入檔、以 - 從標準輸入讀取，或用 --example 選擇案例。"],
}
SAMPLES = ("initial", "change", "limit", "renewed", "conflict", "withdrawn")
STATUS = {"hold-proposal": "hold", "seek-evidence": "investigate", "human-review": "human-review"}
MODULES = ("treasury", "treasury_party", "treasury_capital", "treasury_guard", "treasury_brief",
           "treasury_recheck", "route", "atlas", "atlas_advance", "atlas_exposure", "board", "service", "records")


def _sources():
    # Pin bytes when the server imports the modules. Detect a live edit both
    # before and after evaluating. This is an integrity check, not a signature.
    try:
        return {name: digest((ROOT / "wse" / (name + ".py")).read_bytes()) for name in MODULES}
    except OSError:
        return None


_LOADED = _sources()


def _installation():
    require(_LOADED is not None and _LOADED == _sources(), "engine")
    paths = [service._lean_path(), board.BIN, treasury_guard.BIN]
    binaries = []
    for path in paths:
        st = path.stat()
        binaries.append(service._binary_digest(path, (st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)))
    return binaries


class TreasuryError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)

    def response(self):
        return dict(version="treasury-error/1", error=self.code, message=ERRORS[self.code])


def require(ok, code="input"):
    if not ok:
        raise TreasuryError(code)


def sha(value):
    return digest(canonical(value))


def _day(value):
    require(isinstance(value, str) and date.fromisoformat(value).isoformat() == value, "terms")
    return value


def _opaque(value):
    require(isinstance(value, str) and re.fullmatch("[a-z0-9][a-z0-9.-]{0,63}", value), "file")
    require(value != "na", "file")
    atlas.input_names({"id": value}, ("id",))


def _check_types(node, depth=0):
    require(depth < 27)
    if type(node) is dict:
        for key, value in node.items():
            require(isinstance(key, str))
            _check_types(value, depth + 1)
    elif type(node) is list:
        for value in node:
            _check_types(value, depth + 1)
    elif type(node) is int:
        require(0 <= node <= 2**53 - 1)
    elif type(node) is str:
        require(len(node) <= 512 and node.isprintable())
    else:
        require(node is None or type(node) is bool)


def _check_dates(node, known):
    """Knowledge is dated separately from validity and the scheduled payment."""
    if isinstance(node, list):
        for row in node:
            _check_dates(row, known)
    if isinstance(node, dict):
        for key, item in node.items():
            if key in ("recordedOn", "withdrawnOn") and item is not None:
                require(_day(item) <= known, "controls")
            _check_dates(item, known)


def _subject(request):
    ctx = request["packet"]["context"]
    return sha({k: ctx[k] for k in atlas.CONTEXT})


def dossier(request, on, party, capital, *, ref, reviewer, reason, previous=None):
    """A replacement is a complete, dated review, linked to the prior supplied file."""
    return dict(recordedOn=on, ref=ref, reviewer=reviewer, reason=reason,
                subjectSha256=_subject(request), previousSha256=sha(previous) if previous else None,
                party=deepcopy(party), capital=deepcopy(capital))


def file_digest(request, dossiers):
    # The reviewer can change cutoff/previous without changing the underlying register file.
    return sha(dict(profile=PROFILE, packet=request["packet"], dossiers=dossiers))


def attach(request, dossiers, *, register=None):
    """Package a simulation. A digest of a file alone is never independent confirmation."""
    marker = register if register is not None else dict(state="matched", ref="fictional-register",
                                                         expectedSha256=file_digest(request, dossiers))
    return deepcopy(dict(version=REQUEST, profile=PROFILE, request=request, dossiers=dossiers, register=marker))


def with_example_controls(request):
    """Restrict synthetic affirmative evidence to the original fixture's buyer and first terms."""
    ctx = request["packet"]["context"]
    original = load(DATA / "advance-reviewed.json")["context"]
    first = ctx["advances"][0]
    require({**ctx, "advances": [first]} == original, "file")
    row = dossier(request, first["recordedOn"], treasury_party.example(first),
                  treasury_capital.example(first), ref="file-14", reviewer="reviewer-2", reason="initial")
    return attach(request, [row])


def _continuity(previous, updated, known_capital):
    """Party evidence is cumulative. A dated withdrawal can end, never erase, an assertion."""
    earlier, on = previous["recordedOn"], updated["recordedOn"]
    for group, rows in previous["party"].items():
        if group == "policy":
            continue
        current = {r["ref"]: r for r in updated["party"][group]}
        for old in rows:
            new = current.get(old["ref"])
            require(new is not None, "file")
            if new == old:
                continue
            # The correction belongs in the new edition only. No backdating,
            # expiry edits or revival of an already withdrawn row are allowed.
            require(old["withdrawnOn"] is None and new["withdrawnOn"] is not None and
                    earlier < new["withdrawnOn"] <= on and
                    {**new, "withdrawnOn": None} == old, "file")
    # Capital files are successive complete statements of standing policy and balances.
    # A replacement gets a new independent reference and a later knowledge date.
    for group, old in previous["capital"].items():
        new = updated["capital"][group]
        if group == "policy" or old == new:
            continue
        require(new["ref"] not in known_capital and earlier < new["recordedOn"] <= on, "file")


def _control_history(data):
    rows, request = data["dossiers"], data["request"]
    ctx = request["packet"]["context"]
    history = ctx["advances"]
    cutoff, action = request["cutoff"], ctx["actionDate"]
    require(isinstance(rows, list) and len(rows) <= 64, "file")
    previous = current = None
    later, seen, known_capital = 0, set(), set()
    for row in rows:
        atlas.fields(row, ("recordedOn", "ref", "reviewer", "reason", "subjectSha256",
                           "previousSha256", "party", "capital"))
        for key in ("ref", "reviewer", "reason"):
            _opaque(row[key])
        require(row["ref"] not in seen, "file")
        seen.add(row["ref"])
        on = _day(row["recordedOn"])
        require(history[0]["recordedOn"] <= on <= action, "controls")
        require(row["subjectSha256"] == _subject(request), "file")
        require(row["previousSha256"] == (sha(previous) if previous else None), "file")
        if previous:
            require(previous["recordedOn"] < on and row["reason"] != "initial", "file")
        _check_dates(row, on)
        # Check the shape of all supplied revisions, including ones kept out of this view.
        at_record = [x for x in history if x["recordedOn"] <= on][-1]
        _extra(at_record, row, on, action)
        if previous:
            _continuity(previous, row, known_capital)
        known_capital.update(x["ref"] for k, x in row["capital"].items() if k != "policy")
        if on <= cutoff:
            current = row
        else:
            later += 1
        previous = row
    return current, later


def _extra(snapshot, row, cutoff, action):
    if row is None:
        return [dict(id="buyer-file", state="open", clause="T01", refs=[],
                     title=["Buyer review file", "買方審查檔案"], owner=["Treasury", "資金部"],
                     reason=["No buyer checks are on file at this cutoff.", "截止當日尚未收到買方查核紀錄。"],
                     nextStep=["Obtain the dated counterparty and capital records.", "請取得具日期的交易對手與資金紀錄。"])]
    checks = (treasury_party.findings(snapshot, row["party"], cutoff, action)
              + treasury_capital.findings(snapshot, row["capital"], cutoff, action))
    # A12 and C5 use one employee directory in this exercise. A roster with
    # different maker/checker IDs is insufficient if the requester is the checker.
    separation = next(x for x in checks if x["id"] == "capital-independence")
    if separation["state"] == "supported":
        collisions = treasury_party.conflicting_roles(
            snapshot, row["party"], cutoff, action, row["capital"]["delegation"])
        if collisions:
            separation.update(state="open", refs=[*separation["refs"], *collisions],
                              reason=["A12 and C5. The roster overlaps the requester or supplier contact.",
                                      "A12 與 C5。製單或覆核人員與申請人或供應商聯絡人的角色重疊。"],
                              nextStep=["Get a separate reviewer and verify buyer and seller roles.",
                                        "另請獨立人員覆核，並核對買賣雙方身分。"])
    require(checks and len(checks) == len({x["id"] for x in checks}), "controls")
    for check in checks:
        require(check["state"] in ("supported", "block", "open"), "controls")
        require(check["id"].startswith(("party-", "capital-")), "controls")
        for key in ("title", "reason", "owner", "nextStep"):
            require(isinstance(check[key], list) and len(check[key]) == 2 and
                    all(atlas.string(t) for t in check[key]), "controls")
    return checks


def _check_request(data):
    _check_types(data)
    require(len(canonical(data)) <= LIMIT)
    atlas.fields(data, ("version", "request", "dossiers", "register", "profile"))
    require(data["version"] == REQUEST and data["profile"] == PROFILE)
    r = data["request"]
    require(r["packet"]["schema"] == atlas_advance.SCHEMA, "terms")
    ctx = r["packet"]["context"]
    # The buyer rosters, mandates and evidence in this profile are specific to this office.
    origin = load(DATA / "advance-reviewed.json")["context"]
    require(all(ctx[key] == origin[key] for key in ("proposal", "entity", "site", "period")), "file")
    require(0 < len(ctx["advances"]) <= 64 and len(r["packet"]["records"]) <= 1024, "terms")
    for snapshot in ctx["advances"]:
        x = snapshot["exposure"]
        require(x["currency"] == "USD", "terms")
        for k in ("advanceMinor", "existingMinor", "limitMinor", "claimedGuaranteeMinor"):
            require(x[k] is None or (type(x[k]) is int and 0 <= x[k] <= MAX_CENTS), "terms")
    reg = data["register"]
    atlas.fields(reg, ("state", "ref", "expectedSha256"))
    _opaque(reg["ref"])
    require(reg["state"] in ("matched", "newer", "unknown"), "file")
    require(re.fullmatch("[0-9a-f]{64}", reg["expectedSha256"]), "file")
    return r


def _lead(base, handoff, checks):
    if handoff == "reassess":
        return (["File owner", "檔案負責人"],
                ["Retrieve the current file and reassess. Keep this result for history only.",
                 "請取回最新檔案重新審查。本次結果只供追溯。"])
    if handoff != base["handoff"] or (not base["blocking"] and not base["open"]):
        sought = {"hold-proposal": "block", "seek-evidence": "open"}.get(handoff)
        for item in checks:
            if item["state"] == sought:
                return item["owner"], item["nextStep"]
    return base["owner"], base["nextStep"]


def _evaluate(data):
    request = _check_request(data)
    binaries = _installation()
    base = route.evaluate(request)
    require(base["workflow"] == "advance", "terms")
    native, cutoff, action = base["native"], base["cutoff"], base["actionDate"]
    snapshot = native["context"]["advances"][-1]
    current, future = _control_history(data)
    checks = _extra(snapshot, current, cutoff, action)
    file_sha = file_digest(request, data["dossiers"])
    reg = data["register"]
    stale = []
    if base["excludedLater"]:
        stale.append("later-in-file")
    if future:
        stale.append("later-buyer-review")
    if cutoff > action:
        stale.append("past-action")
    if reg["state"] != "matched":
        stale.append("register-" + reg["state"])
    if reg["expectedSha256"] != file_sha:
        stale.append("file-mismatch")
    blocking = [*base["blocking"], *(c["id"] for c in checks if c["state"] == "block")]
    opened = [*base["open"], *(c["id"] for c in checks if c["state"] == "open")]
    incomplete = bool(opened or base["manualSources"])
    flags = (bool(stale), bool(blocking), incomplete)
    handoff = treasury_guard.decide(*flags)
    dated = treasury_guard.decide(False, *flags[1:]) if stale else handoff
    # Reject a failed installation or an impossible disposition. Never route on an inner result.
    require((handoff == "reassess") == bool(stale) and dated in STATUS and
            (dated == "hold-proposal") == bool(blocking) and
            (dated == "human-review") == (not blocking and not incomplete), "engine")
    owner, step = _lead(base, handoff, checks)
    visible = [r for r in data["dossiers"] if r["recordedOn"] <= cutoff]
    result = dict(
        version=RESULT, workflow="treasury", profile=PROFILE,
        status=STATUS[dated], handoff=handoff, historicalOnly=bool(stale),
        staleReasons=stale, excludedLater=base["excludedLater"] + future,
        cutoff=cutoff, actionDate=action, blocking=blocking, open=opened,
        manualSources=base["manualSources"], owner=owner, nextStep=step,
        permissions=dict.fromkeys(route.PERMISSIONS, False),
        exposure=native["advanceReview"]["exposure"], checks=checks,
        buyerFile=current["ref"] if current else None,
        reviewedFiles=[dict(ref=r["ref"], recordedOn=r["recordedOn"], reviewer=r["reviewer"],
                            reason=r["reason"], sha256=sha(r)) for r in visible],
        base=base, fileSha256=file_sha, requestSha256=sha(data),
        visibleSha256=sha([PROFILE, cutoff, native["visiblePacketSha256"], visible]),
        execution=dict(**treasury_guard.provenance(), buyerModules=_LOADED.copy()))
    result["followUp"] = treasury_brief.follow_up(result)
    route._check_authority(result)
    require(binaries == _installation() == [native["execution"]["binarySha256"],
                                           native["execution"]["evidenceBinarySha256"],
                                           result["execution"]["binarySha256"]], "engine")
    return deepcopy(dict(**result, digest=sha(result)))


def evaluate(data):
    try:
        return _evaluate(data)
    except TreasuryError:
        raise
    except route.RouteError as exc:
        raise TreasuryError("engine" if exc.code == "engine" else "terms") from None
    except (EngineUnavailable, OSError):
        raise TreasuryError("engine") from None
    except (ValueError, TypeError, KeyError, AttributeError, IndexError, ArithmeticError, RecursionError):
        raise TreasuryError("input") from None


def verify(data, result):
    """Use a separately held original request. A self-consistent replacement is not authentication."""
    fresh = evaluate(data)
    try:
        require(canonical(result) == canonical(fresh), "receipt")
    except (TypeError, ValueError, RecursionError):
        raise TreasuryError("receipt") from None
    return fresh["handoff"]


def read(raw):
    require(0 < len(raw) <= LIMIT)
    try:
        return decode_json(raw.decode("utf-8"))
    except (ValueError, RecursionError):
        raise TreasuryError("input") from None


def main(argv=None):
    from .treasury_examples import example
    parser = argparse.ArgumentParser(prog="python -m wse.treasury", description=__doc__, allow_abbrev=False)
    parser.error = lambda _: require(False, "usage")
    parser.add_argument("file", nargs="?", help="Trusted local request or - for stdin")
    parser.add_argument("--example", choices=SAMPLES, help="Write an invented request to stdout")
    parser.add_argument("--verify", metavar="RESULT", help="Re-evaluate the request and compare the entire saved result")
    try:
        args = parser.parse_args(argv)
        require(bool(args.file) != bool(args.example) and not (args.verify and args.example), "usage")
        if args.example:
            result = example(args.example)
        else:
            if args.file == "-":
                data = read(sys.stdin.buffer.read(LIMIT + 1))
            else:
                with open(args.file, "rb") as stream:
                    data = read(stream.read(LIMIT + 1))
            if args.verify:
                with open(args.verify, "rb") as stream:
                    saved = stream.read(8 * LIMIT + 1)
                    require(len(saved) <= 8 * LIMIT, "receipt")
                result = dict(reproduced=True, handoff=verify(data, decode_json(saved.decode("utf-8"))),
                              permissions=dict.fromkeys(route.PERMISSIONS, False))
            else:
                result = evaluate(data)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False))
    except (OSError, ValueError, RecursionError, EngineUnavailable) as exc:
        error = exc if isinstance(exc, TreasuryError) else TreasuryError("input")
        print(canonical(error.response()).decode(), file=sys.stderr)
        return 1 if error.code == "engine" else 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
