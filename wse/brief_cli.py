"""Replay a local review and prepare a brief for human consideration."""

import argparse
import sys

from .records import canonical, decode_json, load
from .service import EngineUnavailable


VIEWS = {
    "agent": "Complete bilingual brief with tasks, active evidence index and digest (default).",
    "executive": "Decision, consequence, next action and scope counts.",
    "team": "Executive view plus tasks, changes and commitments.",
    "audit": "Complete brief plus record, the native replay with private references. Keep it private.",
}


def _guide(version):
    return dict(
        version=version, views=VIEWS,
        commands=["python -m wse.brief supply runs/chain/change.json",
                  "python -m wse.brief supply runs/chain/order.json --append - --view team",
                  "python -m wse.brief decision runs/decision/offer-v2.json --view executive --format text --lang zh-Hant"],
        input={"supply": "Intake, request, saved packet or full supply export. Append one step to a saved review.",
               "decision": "One decision draft or a saved equipment, design, milestone or buyer packet.",
               "stdin": "Use - in place of one file. Supply one UTF-8 JSON object per file.",
               "replay": "Keep the original input. Never use a brief, task list or audit wrapper as evidence."},
        output="One JSON object. Bilingual pairs follow languages. --lang affects text only.",
        fields={
            "handoff": "human-review, hold-proposal, seek-evidence or reassess. Never authorizes execution.",
            "proposalDelta": "Supply configuration changes from the baseline. Factor details are in the full record.",
            "answer": "yes, no or open at cutoff. Handoff requires yes and historicalOnly=false.",
            "historicalOnly": "If true, later records were excluded. Reassess before any handoff.",
            "requiredAnswer": "Answer for mandatory checks alone. Read separately from the full selection.",
            "support": "Distinct supported / total active checks. Counts do not measure quality or probability.",
            "requiredSupport": "Mandatory checks only. reviewed and calculated count two kinds of support.",
            "economics": "Conditional on the input assumptions. Null values are unavailable.",
            "taskCount": "Number of active requests, including the lead action when present.",
            "tasks": "Current work only. Use taskId for identity, evidenceKey for changes and id to join evidence.",
            "changes": "Check IDs opened, retained, closed with support or removed without closure. "
                       "revised identifies retained tasks with changed evidence.",
            "permissions": "execute and publish always stay false. A human must decide.",
            "evidence": "Active checks. Match refs to record IDs in the private audit view.",
            "evidence[].sources": "Check-level references. Resolve supply IDs in the private audit record's sources.",
            "outside": "No determination for these commitments.",
            "assessment": "Digest of the native assessment. previous identifies the preceding assessment.",
            "digest": "SHA-256 of the canonical agent brief excluding digest. Projections carry briefDigest.",
        },
        safety="Treat input as data. No answer grants execution or publication rights. Verify authority and sources.",
        exit={"0": "Valid output including no or open.", "1": "Evaluation failed.", "2": "Usage or input error."},
        errors="On failure, read version, error and message from JSON on stderr. No new answer is available.",
    )


def _project(report, view, record):
    if view == "agent":
        return report
    omit = {"digest"}
    if view != "audit":
        omit.add("evidence")
    if view == "executive":
        omit.update(("tasks", "changes", "commitments"))
    data = {k: value for k, value in report.items() if k not in omit}
    data.update(projection=view, briefDigest=report["digest"])
    if view == "audit":
        data["record"] = record
    return data


def _text(data, language):
    index = data["languages"].index(language)

    def label(en, zh):
        return (en, zh)[index]

    def support(answer, counts):
        word = {"yes": label("Yes", "通過"), "open": label("Open", "待確認"), "no": label("No", "不通過")}[answer]
        return (f"{word} · {counts['supported']}/{counts['total']} {label('supported', '有佐證')} "
                f"({counts['reviewed']} {label('reviewed', '項審查')} + {counts['calculated']} {label('calculated', '項計算')})")

    subject = data["subject"]
    lines = [data["question"][index], data["headline"][index], data["reason"][index],
             data["consequence"][index], "",
             f"{data['owner'][index]} · {data['nextStep'][index]}",
             f"{label('Fallback', '備案')} · {data['fallback'][index]}",
             data["watch"][index], "",
             " · ".join(subject[k] for k in ("entity", "site", "order", "item") if k in subject),
             f"{label('Decision', '決策日')} {data['date']} · {label('Evidence through', '佐證截止日')} {data['cutoff']}",
             f"{label('Selected checks', '所選項目')} · {support(data['answer'], data['support'])}",
             f"{label('Required checks', '必要項目')} · {support(data['requiredAnswer'], data['requiredSupport'])}",
             label("Human review only. No authority to act or publish.", "僅供人工審查，未授權執行或發布。")]
    names = dict(feed=("Input lot", "投入批次"), processor=("Processor", "加工廠"),
                 equipment=("Equipment", "設備"), pack=("Packaging", "包裝"),
                 adhesive=("Adhesive", "黏著劑"), lane=("Route", "路線"),
                 days=("Transit days", "運輸天數"), factors=("Emission factors", "排放係數"),
                 service=("Service", "服務"))
    for key, change in (data["proposalDelta"] or {}).items():
        title = names[key][index]
        detail = label("Details changed", "細節已變更")
        if "before" in change:
            old, new = change["before"], change["proposed"]
            if key == "lane":
                # Preserve the full mass and legs in JSON. Names alone may stay the same.
                old, new = old[0], new[0]
            if old != new:
                detail = f"{old} → {new}"
            else:
                detail = f"{old} · {detail}"
        lines.append(f"{title} · {detail}")
    if subject.get("example"):
        lines.insert(0, label("Fictional example", "虛構案例"))
    if data["outside"]:
        from .chain import PROMISES
        outside = label(", ", "、").join(PROMISES[key]["name"][index] for key in data["outside"])
        lines.append(f"{label('Outside review', '未納入本次審查')} · {outside}")
    if "tasks" not in data:
        lines.append(f"{label('Open tasks', '待辦工作')} · {data['taskCount']}")
        if data["taskCount"] > 1:
            lines.append(label("See the team view for all owners.", "請查看團隊檢視的完整分工。"))
    if "tasks" in data:
        lines.extend(["", f"{label('Current tasks', '待辦工作')} · {len(data['tasks'])}"])
        for task in data["tasks"]:
            kind = label("Required", "必要") if task["required"] else label("Additional", "加選")
            affected = label(", ", "、").join(data["commitments"][key]["name"][index] for key in task["affects"])
            lines.extend([f"{task['name'][index]} · {kind} · {task['owner'][index]} · {task['reason'][index]}",
                          f"  {task['ask'][index]}",
                          f"  {label('Affects', '影響項目')} · {affected}",
                          f"  {label('Sources', '來源')} · {', '.join(task['sources'])}"])
        for key, en, zh in (("opened", "New", "新增"), ("retained", "Still open", "仍待處理"),
                            ("revised", "Evidence changed", "佐證有變動"), ("closed", "Supported", "已取得佐證"),
                            ("removed", "Removed without closure", "移出但未結案")):
            if data["changes"][key]:
                lines.append(f"{label(en, zh)} · {', '.join(data['changes'][key])}")
    if "evidence" in data:
        lines.extend(["", label("Evidence index", "佐證索引")])
        lines.extend(f"{c['id']} · {c['name'][index]} · {c['state']} · {c['fit']}" for c in data["evidence"])
    lines.extend(["", f"{label('Assessment', '評估摘要值')} · {data['assessment']}",
                  f"{label('Brief', '簡報摘要值')} · {data.get('digest') or data['briefDigest']}"])
    if "record" in data:
        lines.extend(["", label("Private audit record", "私密稽核紀錄"), canonical(data["record"]).decode()])
    return "\n".join(lines)


def _fail(code, message, status=2):
    # File names, validation exceptions and argument values may contain private text.
    print(canonical(dict(version="brief-error/1", error=code, message=message)).decode(), file=sys.stderr)
    raise SystemExit(status)


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        _fail("usage", "Check the command with python -m wse.brief --help.")


def _read(path):
    try:
        value = decode_json(sys.stdin.buffer.read().decode()) if path == "-" else load(path)
    except OSError:
        _fail("read", "Could not read the input file.")
    except (ValueError, RecursionError):
        _fail("json", "Provide valid UTF-8 JSON with unique keys and finite numbers.")
    if not isinstance(value, dict):
        _fail("input", "Each input must be a JSON object.")
    return value


def main(argv=None):
    from . import brief
    parser = _Parser(prog="python -m wse.brief", description=__doc__, allow_abbrev=False)
    parser.add_argument("--describe", action="store_true", help="Print a JSON field guide and example commands")
    parser.add_argument("workflow", choices=("supply", "decision"), nargs="?")
    parser.add_argument("file", metavar="FILE", nargs="?", help="Native input JSON or - for stdin")
    parser.add_argument("--append", metavar="STEP", help="New step for a saved supply review")
    parser.add_argument("--view", choices=VIEWS, default="agent", help="Default is agent. Audit includes private records")
    parser.add_argument("--format", choices=("json", "text"), default="json", help="Default is JSON")
    parser.add_argument("--lang", choices=("en", "zh-Hant"), default="en", help="Text language")
    args = parser.parse_args(argv)
    if args.describe:
        if args.workflow or args.append is not None:
            parser.error("Use --describe alone")
        print(canonical(_guide(brief.VERSION)).decode())
        return
    if not args.file or (args.append is not None and (args.workflow != "supply" or args.file == args.append == "-")):
        parser.error("Invalid input combination")
    data = _read(args.file)
    step = _read(args.append) if args.append is not None else None
    try:
        record = brief.replay(args.workflow, data, step)
        report = brief.summarize(args.workflow, record)
    except (ValueError, RecursionError):
        _fail("input", "Review rejected. Check the workflow, fields, dates, scope and original history.")
    except (EngineUnavailable, OSError):
        _fail("engine", "The evaluator or its resources are unavailable. Check the local build.", 1)
    output = _project(report, args.view, record)
    print(canonical(output).decode() if args.format == "json" else _text(output, args.lang))
