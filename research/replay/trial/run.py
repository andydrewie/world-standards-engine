"""Offline historical comparison. Keep the later packet with a separate custodian."""
import argparse
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import re

from research.commitment.pilot.score import code, day, fields, require
from wse.records import canonical, digest, load
from wse.retrospective import economics

HERE = Path(__file__).resolve().parent


def _utc(value):
    require(type(value) is str, "UTC timestamp required")
    stamp = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    require(stamp.strftime("%Y-%m-%dT%H:%M:%SZ") == value, "Use whole seconds UTC")
    return value


def _packet(record):
    fields(record, "known sha256")
    mark = record["sha256"]
    require(type(mark) is str and re.fullmatch("[0-9a-f]{64}", mark), "Missing packet hash")
    return day(record["known"])


def freeze(plan):
    fields(plan, "format kind case permission sponsor cutoff horizon frozenAt packet "
                 "controls usual assisted basis scenario")
    require(plan["format"] == "wse-replay-trial/1" and plan["kind"] in ("synthetic", "authorized"),
            "Unknown trial type")
    require(plan["kind"] == "synthetic" or plan["permission"] != "fiction-only",
            "An authorized trial needs an independent permission reference")
    for key in ("case", "permission", "sponsor", "controls", "basis"):
        code(plan[key])
    for arm in ("usual", "assisted"):
        fields(plan[arm], "plan action")
        code(plan[arm]["plan"])
        code(plan[arm]["action"])
    # The simulated cutoff precedes the outcome period. The exercise can run years later.
    require(_packet(plan["packet"]) <= day(plan["cutoff"]) < day(plan["horizon"])
            < _utc(plan["frozenAt"])[:10], "Use only available evidence for a closed horizon")
    fields(plan["scenario"], "currency loss low high cost")
    return dict(plan=deepcopy(plan), hypothetical=economics(**plan["scenario"]),
                executionAuthorized=False, wseSavings=None)


def reveal(frozen, later, expected):
    require(digest(canonical(frozen)) == expected and freeze(frozen["plan"]) == frozen,
            "Changed trial or arithmetic. Preserve the original.")
    plan = frozen["plan"]
    fields(later, "case kind cutoff horizon revealedAt outcome action currency observedLoss followUp")
    require(all(later[k] == plan[k] for k in ("case", "kind", "cutoff", "horizon")) and
            later["currency"] == plan["scenario"]["currency"], "Wrong trial, period or currency")
    require(plan["frozenAt"] < _utc(later["revealedAt"]) and
            plan["horizon"] <= _packet(later["outcome"]) <= later["revealedAt"][:10] and
            later["outcome"]["sha256"] != plan["packet"]["sha256"], "Invalid outcome or reveal order")
    loss = later["observedLoss"]
    require(loss is None or type(loss) is int and loss >= 0, "Use whole currency units or null")
    if later["action"] is not None:
        code(later["action"])
    follow = later["followUp"]
    if follow is not None:
        fields(follow, "at reviewer finding secondPacket")
        require(later["revealedAt"] <= _utc(follow["at"]), "Premature follow-up")
        code(follow["reviewer"])
        code(follow["finding"])
        if follow["secondPacket"] is not None:
            code(follow["secondPacket"])
            require(follow["secondPacket"] != plan["case"], "Repeat of the same proposal")
    return dict(parentSha256=expected, kind=plan["kind"], later=deepcopy(later),
                proposedActionDiffers=plan["usual"]["action"] != plan["assisted"]["action"],
                hypothetical=deepcopy(frozen["hypothetical"]), wseSavings=None,
                executionAuthorized=False, adoptionVerified=False)


def _write(path, record):
    with path.open("x", encoding="utf-8") as out:
        json.dump(record, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(digest(canonical(record)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("demo")
    before = modes.add_parser("freeze")
    before.add_argument("plan", type=Path)
    before.add_argument("output", type=Path)
    after = modes.add_parser("reveal")
    after.add_argument("frozen", type=Path)
    after.add_argument("outcome", type=Path)
    after.add_argument("output", type=Path)
    after.add_argument("--expect", required=True)
    args = parser.parse_args()
    try:
        if args.mode == "demo":
            original = freeze(load(HERE / "plan.json"))
            mark = digest(canonical(original))
            result = reveal(original, load(HERE / "outcome.json"), mark)
            print(json.dumps(dict(before=original, after=result), indent=2))
        elif args.mode == "freeze":
            _write(args.output, freeze(load(args.plan)))
        else:
            _write(args.output, reveal(load(args.frozen), load(args.outcome), args.expect))
    except (KeyError, ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
