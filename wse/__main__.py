"""Command-line entry point for the same decision service used by the explorer."""

import argparse
import json
import sys
from pathlib import Path

from jsonschema.exceptions import ValidationError

from .records import decode_json
from .service import EngineUnavailable, list_scenarios, run_scenario
from .workbench_registry import workbench_ids


def main():
    parser = argparse.ArgumentParser(prog="python -m wse")
    parser.add_argument("scenario", nargs="?")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--company", choices=("tsmc", "umc"))
    parser.add_argument("--workflow", choices=workbench_ids())
    parser.add_argument("--variant")
    parser.add_argument("--inputs", metavar="JSON", help="Explicit choice fields for the selected Taiwan workflow.")
    parser.add_argument("--language", choices=("en", "zh-Hant"), default="en")
    parser.add_argument("--brief", type=Path)
    parser.add_argument("--validate-xbrl", type=Path)
    parser.add_argument("--profile")
    parser.add_argument("--action-date")
    parser.add_argument("--knowledge-date")
    parser.add_argument("--configuration")
    parser.add_argument("--without-bom", action="store_true")
    parser.add_argument("--without-report", action="store_true")
    parser.add_argument("--scoped-question", action="store_true")
    parser.add_argument("--xbrl-output", type=Path)
    args = parser.parse_args()
    if args.validate_xbrl:
        from adapters.xbrl import validate_report

        validation = validate_report(args.validate_xbrl)
        print(json.dumps(validation, ensure_ascii=False, indent=2, sort_keys=True))
        return 0 if validation["valid"] else 1
    if args.company or args.workflow or args.inputs is not None:
        if not args.company or not args.workflow:
            parser.error("provide both --company and --workflow")
        from .taiwan import assess, decision_brief
        options = {"variant": args.variant, "actionDate": args.action_date, "knowledgeDate": args.knowledge_date}
        try:
            parameters = {key: value for key, value in options.items() if value is not None}
            if args.inputs is not None:
                parameters["inputs"] = decode_json(args.inputs)
            result = assess(args.company, args.workflow, parameters)
            if args.brief:
                args.brief.write_text(decision_brief(result, args.language), encoding="utf-8")
        except (EngineUnavailable, ValueError, KeyError, ValidationError, OSError) as exc:
            print(str(exc), file=sys.stderr)
            return 1
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    if args.list:
        for scenario in list_scenarios():
            print(f"{scenario['id']}  {scenario['label']}")
        return 0
    if not args.scenario:
        parser.error("provide a scenario or --list")
    overrides = {
        "profile": args.profile, "actionDate": args.action_date, "knowledgeDate": args.knowledge_date,
        "configuration": args.configuration, "includeBom": not args.without_bom,
        "includeReport": not args.without_report, "includeCoverageGaps": not args.scoped_question,
    }
    try:
        result = run_scenario(args.scenario, {key: value for key, value in overrides.items() if value is not None})
        if args.xbrl_output:
            from adapters.xbrl import write_result

            write_result(result, args.xbrl_output)
    except (EngineUnavailable, ValueError, KeyError, ValidationError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
