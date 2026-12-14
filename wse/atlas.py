"""A source index and a scoped, offline evidence review. No automatic legal applicability."""

import argparse
import csv
from copy import deepcopy
from collections import Counter, defaultdict
from datetime import date
import json
import re
import sys
from urllib.parse import urlsplit

from . import atlas_advance as advance
from .board import resolve_groups
from .records import ROOT, canonical, decode_json, digest, load
from .service import EngineUnavailable, evaluate

SNAPSHOT = "2026-12-14"
SCHEMA = "wse-source-review/1"
INTENT_SCHEMA = "wse-source-review/2"
KINDS = ("law", "standard", "guidance", "buyer", "policy", "framework", "protocol", "consideration")
CONTEXT = ("proposal", "entity", "site", "period", "actionDate")
ASSERTION = ("entity", "site", "period", "scope", "recorded", "state")
STATES = ("yes", "no", "unknown", "conflict", "withdrawn")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(obj, keys):
    require(isinstance(obj, dict) and obj.keys() == set(keys), f"Expected only {sorted(keys)}")


def string(value):
    return isinstance(value, str) and value == value.strip() and bool(value) and value.isprintable()


def names(obj, keys):
    for key in keys:
        require(string(obj[key]), f"Invalid or empty {key}")


def input_names(obj, keys):
    names(obj, keys)
    placeholders = {"?", "-", "unknown", "tbd", "n/a", "n.a.", "none", "nil", "null", "nan", "undefined", "missing",
                    "unspecified", "pending", "未提供", "未知", "不明", "待確認", "無", "不適用"}
    for key in keys:
        require(obj[key].casefold() not in placeholders, f"Specify {key} before review")


def day(value):
    require(string(value) and date.fromisoformat(value).isoformat() == value, "Use YYYY-MM-DD")
    return value


def bilingual(value):
    require(isinstance(value, list) and len(value) == 2 and all(map(string, value))
            and re.search(r"[\u3400-\u9fff]", value[1]), "Expected English and Traditional Chinese")


def identifier(value):
    require(string(value) and re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", value), f"Invalid ID {value!r}")


def catalog():
    domains = {d["id"] for d in load(ROOT / "catalog/domains.json")["domains"]}
    result = {}
    required = "id name title issuer kind region edition domain url locator limit".split()
    for path in sorted((ROOT / "catalog/atlas").glob("*.json")):
        data = load(path)
        fields(data, ("version", "sources"))
        require(data["version"] == "wse-sources/1" and isinstance(data["sources"], list), path.name)
        for src in data["sources"]:
            fields(src, [*required, "question"] + (["checks"] if "checks" in src else []))
            sid = src["id"]
            identifier(sid)
            require(sid not in result and src["domain"] in domains and src["kind"] in KINDS, sid)
            try:
                names(src, required)
                url = urlsplit(src["url"])
                require(url.scheme == "https" and url.hostname and not url.username, "Use a publisher URL")
                bilingual(src["question"])
                seen = set()
                require(isinstance(src.get("checks", []), list), "Invalid checks")
                for check in src.get("checks", []):
                    fields(check, ("id", "locator", "question", "need"))
                    identifier(check["id"])
                    require(check["id"] not in seen and string(check["locator"]), check["id"])
                    seen.add(check["id"])
                    bilingual(check["question"])
                    bilingual(check["need"])
            except ValueError as error:
                raise ValueError(f"{sid}: {error}") from error
            result[sid] = src
    require(result, "No source files available")
    return dict(sorted(result.items()))


def search(items, terms):
    for item in items:
        text = canonical(item).decode().casefold()
        if all(word.casefold() in text for word in terms):
            yield item


def review_checks(sources):
    return {f"{sid}.{q['id']}": q for sid, src in sources.items() for q in src.get("checks", [])}


def pin(src):
    return {"id": src["id"], "edition": src["edition"], "sha256": digest(canonical(src))}


def validate_intent(intent, action_date):
    labels = ("purpose", "objective", "version", "owner", "authorityRef", "affected",
              "preference", "reconsiderWhen")
    fields(intent, (*labels, "declaredOn", "values", "dependencies"))
    input_names(intent, labels)
    require(day(intent["declaredOn"]) <= action_date, "Intent declared after proposed action")
    values = intent["values"]
    require(isinstance(values, list) and values, "Supply the sponsor's values")
    for value in values:
        input_names({"value": value}, ("value",))
    require(isinstance(intent["dependencies"], list), "Expected a dependency list")
    seen = set()
    for dep in intent["dependencies"]:
        keys = ("supplier", "kind", "resource")
        fields(dep, (*keys, "ref"))
        input_names(dep, (*keys, "ref"))
        for key in keys:
            identifier(dep[key])
        link = tuple(dep[k] for k in keys)
        require(link not in seen, "Duplicate supplier dependency")
        seen.add(link)


def schema_for(ctx):
    if "advances" in ctx:
        return advance.SCHEMA
    return INTENT_SCHEMA if "intent" in ctx else SCHEMA


def start(context, selected, directory):
    if "advances" in context and advance.POLICY not in selected:
        selected = [*selected, advance.POLICY]
    require(selected and len(set(selected)) == len(selected), "Select each source exactly once")
    require(all(s in directory for s in selected), "Unknown source ID. Use find first.")
    schema = schema_for(context)
    packet = dict(schema=schema, context=deepcopy(context), sources=[pin(directory[s]) for s in sorted(selected)],
                  records=[])
    validate(packet, directory)
    return packet


def validate(packet, directory):
    fields(packet, ("schema", "context", "sources", "records"))
    require(packet["schema"] in (SCHEMA, INTENT_SCHEMA, advance.SCHEMA), "Unknown review version")
    ctx = packet["context"]
    require(isinstance(ctx, dict) and packet["schema"] == schema_for(ctx), "Review version mismatch")
    with_intent = "intent" in ctx
    with_advance = "advances" in ctx
    fields(ctx, CONTEXT + (("intent",) if with_intent else ()) + (("advances",) if with_advance else ()))
    input_names(ctx, CONTEXT)
    day(ctx["actionDate"])
    if with_intent:
        validate_intent(ctx["intent"], ctx["actionDate"])
    if with_advance:
        advance.validate_history(ctx)
    require(isinstance(packet["sources"], list) and packet["sources"], "No selected sources")
    selected = {}
    for entry in packet["sources"]:
        fields(entry, ("id", "edition", "sha256"))
        sid = entry["id"]
        identifier(sid)
        require(sid in directory and sid not in selected, f"Duplicate or unavailable source {sid}")
        require(entry == pin(directory[sid]), f"Changed source {sid}. Restore the pinned catalog or review again.")
        selected[sid] = directory[sid]
    keys = review_checks(selected)
    if with_advance:
        core = {q["id"] for q in selected.get(advance.POLICY, {}).get("checks", [])}
        require(core == advance.EXTRA.keys(), "Incomplete advance policy")
    require(isinstance(packet["records"], list), "Expected a record array")
    seen = set()
    for r in packet["records"]:
        keys_expected = ("key", "lane", "ref", "reviewer", *ASSERTION)
        if with_advance and isinstance(r, dict) and r.get("state") == "yes" and r.get("lane") == "evidence":
            keys_expected = (*keys_expected, "validThrough")
        fields(r, keys_expected)
        names(r, keys_expected)
        require(r["key"] in keys and r["lane"] in ("scope", "evidence"), "Unknown check or lane")
        require(r["state"] in STATES and re.fullmatch(r"[0-9a-f]{64}", r["scope"]), "Invalid binding or state")
        day(r["recorded"])
        if with_intent:
            require(r["recorded"] >= ctx["intent"]["declaredOn"], "Review predates intent")
        input_names(r, ("entity", "site", "period", "ref", "reviewer"))
        if with_advance:
            advance.check_record(ctx, r)
            as_recorded = {**ctx, "advances": [v for v in ctx["advances"] if v["recordedOn"] <= r["recorded"]]}
            src = selected[r["key"].partition(".")[0]]
            expected = binding(as_recorded, src, r["key"], r["lane"])
            require(r["scope"] == expected["scope"], "Assertion does not match its dated advance")
        encoded = canonical(r)
        require(encoded not in seen, "Duplicate assertion")
        seen.add(encoded)
    return selected


def binding(ctx, src, key, lane):
    # Lean distinguishes entity, site and period errors. The digest binds the rest.
    schema = schema_for(ctx)
    scope = [schema, pin(src), ctx["proposal"], ctx["actionDate"], key, lane]
    if "intent" in ctx:
        scope.append(digest(canonical(ctx["intent"])))
    if "advances" in ctx:
        scope.append(advance.scope_history(ctx["advances"], key))
    return {**{k: ctx[k] for k in ("entity", "site", "period")}, "scope": digest(canonical(scope))}


def assertion_binding(ctx, src, key, lane, *, evidence_entity=None,
                      evidence_site=None, evidence_period=None):
    """Preserve what the reviewer says the source covers, independently of the target."""
    result = binding(ctx, src, key, lane)
    for field, value in (("entity", evidence_entity), ("site", evidence_site),
                         ("period", evidence_period)):
        if value is not None:
            require(lane == "evidence", "Evidence context belongs on an evidence row")
            result[field] = value
    return result


def record(packet, directory, *, key, lane, state, recorded, ref, reviewer,
           evidence_entity=None, evidence_site=None, evidence_period=None, valid_through=None):
    sources = validate(packet, directory)
    require(key in review_checks(sources), "Choose a selected source.check ID")
    src = sources[key.partition(".")[0]]
    row = dict(key=key, lane=lane, state=state, recorded=recorded, ref=ref, reviewer=reviewer,
               **assertion_binding(packet["context"], src, key, lane,
                                   evidence_entity=evidence_entity, evidence_site=evidence_site,
                                   evidence_period=evidence_period))
    if "advances" in packet["context"]:
        require(recorded >= packet["context"]["advances"][-1]["recordedOn"],
                "Review predates the latest snapshot")
    if valid_through is not None:
        row["validThrough"] = valid_through
    result = {**packet, "records": [*packet["records"], row]}
    validate(result, directory)
    return deepcopy(result)


def review(packet, directory, cutoff):
    packet = deepcopy(packet)
    sources = deepcopy(validate(packet, directory))
    require(day(cutoff) >= SNAPSHOT, "This research catalog was assembled on 2026-12-14. Use a later or equal cutoff.")
    checks = review_checks(sources)
    ctx = packet["context"]
    if "intent" in ctx:
        require(cutoff >= ctx["intent"]["declaredOn"], "Cutoff predates intent")
    history = ctx.get("advances")
    if history is not None:
        ctx["advances"] = [v for v in history if v["recordedOn"] <= cutoff]
        require(ctx["advances"], "Cutoff predates advance")
    streams = defaultdict(list)
    visible = []
    for row in packet["records"]:
        if row["recorded"] <= cutoff:
            streams[row["key"], row["lane"]].append(row)
            visible.append(row)
    groups, support, rules = [], {}, []
    for key in checks:
        src = sources[key.partition(".")[0]]
        for lane in ("scope", "evidence"):
            stream = key + "." + lane
            records = streams[key, lane]
            latest = max((r["recorded"] for r in records), default=None)
            # Preserve the assertion and its reference. An expired positive row
            # contributes unknown to the resolver, never a fallback to an older yes.
            through = max(cutoff, ctx["actionDate"])
            wire_records, expired = [], []
            for r in records:
                assertion = {k: r[k] for k in ASSERTION}
                if r.get("validThrough", through) < through:
                    assertion["state"] = "unknown"
                    if r["recorded"] == latest:
                        expired.append(r["ref"])
                wire_records.append(assertion)
            expected = binding(ctx, src, key, lane)
            groups.append(dict(id=stream, **expected, records=wire_records))
            current = [r for r in records if r["recorded"] == latest]
            support[stream] = {"latest": current}
            if "advances" in ctx and lane == "evidence" and src["id"] == advance.POLICY:
                # A buyer may pause on an adverse record even when the scope
                # is contested. This does not rewrite the evaluator's finding.
                adverse = [r["ref"] for r in current if r["state"] == "no"
                           and all(r[k] == v for k, v in expected.items())]
                if adverse:
                    support[stream]["reportedAdverse"] = adverse
            if expired:
                support[stream]["expired"] = expired
        rules.append(dict(id=key, interpretationId="atlas.v1." + key, profiles=["atlas"],
                          domains=[src["domain"]], effect="condition",
                          applies={"op": "fact", "key": key + ".scope"},
                          requires={"op": "fact", "key": key + ".evidence"}))
    claims, resolver, permission = resolve_groups(cutoff, "none", groups, support)
    manual = [sid for sid, src in sources.items() if not src.get("checks")]
    wire = dict(schemaVersion="1.0.0", decisionId="Atlas-" + digest(canonical(ctx)),
                actionDate=ctx["actionDate"], knowledgeDate=cutoff, profile="atlas",
                coverageGaps=manual, proposedAlternativeId="review", rules=rules,
                alternatives=[dict(id="review", label="Evidence review", costs=[],
                                   facts={key: v["state"] for key, v in claims.items()})])
    result, execution = evaluate(wire)
    findings = []
    for item in result["alternatives"][0]["findings"]:
        key = item["ruleId"]
        prompt = checks[key]
        scope, evidence = (claims[key + "." + lane] for lane in ("scope", "evidence"))
        if scope["state"] in ("unknown", "conflict"):
            next_step = ["Resolve applicability for this activity, edition and date.", "請確認活動、版本與日期的適用性。"]
        elif item["evaluation"] in ("not-applicable", "satisfied"):
            next_step = None
        else:
            next_step = prompt["need"]
        if evidence.get("reportedAdverse") and item["evaluation"] != "condition-unmet":
            next_step = ["Resolve the adverse record and confirm scope before referral.", "送核前請釐清不利紀錄與適用範圍。"]
        elif "advances" in ctx and key.startswith(advance.POLICY + ".") and scope["state"] == "no":
            next_step = ["Resolve the scope disagreement before referral.", "送核前請釐清適用範圍爭議。"]
        elif ("expired" in evidence and scope["state"] == "yes" and evidence["fit"] == "unknown"
              and all(r["state"] == "yes" for r in evidence["latest"])):
            # Renewal alone cannot fix another subject, a withdrawal or a disputed record.
            next_step = ["Renew evidence through the payment date and review cutoff.", "更新佐證，效期須涵蓋付款日與審查截止日。"]
        findings.append(dict(**item, sourceId=key.partition(".")[0], locator=prompt["locator"],
                             question=prompt["question"], scopeReview=scope, evidenceReview=evidence,
                             nextStep=next_step))
    require({f["ruleId"] for f in findings} == checks.keys(), "Incomplete evaluation")
    report = dict(schema="wse-source-result/1", catalogDate=SNAPSHOT, context=ctx, cutoff=cutoff,
                  sources=[{**pin(s), **{k: v for k, v in s.items() if k != "checks"}}
                           for s in sources.values()], coverageGaps=manual, findings=findings,
                  counts=Counter(f["evaluation"] for f in findings), executionAuthorized=permission,
                  excludedLater=len(packet["records"]) - len(visible),
                  visiblePacketSha256=digest(canonical({**packet, "records": visible})),
                  execution={**resolver, **execution},
                  limits=["Selected evidence questions only. Applicability and records are reviewer inputs.",
                          "僅審查所選佐證問題。適用性與紀錄由審查者提供。"])
    if "intent" in ctx:
        from .atlas_intent import brief
        report["schema"] = "wse-source-result/2"
        report["decisionBrief"] = brief(report)
    if history is not None:
        report["schema"] = "wse-source-result/3"
        # A revision can change the payee or amount without a new assertion.
        # Keep this routing signal outside the as-of determination and its digest.
        report["excludedLaterSnapshots"] = len(history) - len(ctx["advances"])
        report["advanceReview"] = advance.decision(report)
    return report


def assess(packet, directory, cutoff, compare_from=None):
    current = review(packet, directory, cutoff)
    if compare_from:
        require(day(compare_from) < cutoff, "Comparison cutoff must be earlier")
        prior = review(packet, directory, compare_from)
        old = {r["ruleId"]: r for r in prior["findings"]}
        delta = []
        for f in current["findings"]:
            key = f["ruleId"]
            before = old[key]
            lanes = [lane for lane in ("scopeReview", "evidenceReview") if f[lane] != before[lane]]
            if lanes:
                delta.append(dict(key=key, changed=lanes, previous=before, current=f))
        current["comparison"] = dict(fromCutoff=compare_from, previousSha256=prior["visiblePacketSha256"],
                                     changed=delta, unchanged=len(old) - len(delta))
        if "advanceReview" in current:
            current["comparison"]["previousAdvanceReview"] = prior["advanceReview"]
            current["comparison"]["previousExcludedLater"] = prior["excludedLater"]
            current["comparison"]["previousExcludedLaterSnapshots"] = prior["excludedLaterSnapshots"]
    return current


def dispatch(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("browser", help="Write a standalone, bilingual search page")
    p.add_argument("--output", required=True)
    for name in ("find", "rules"):
        p = commands.add_parser(name, help="Search source entries" if name == "find" else "Search registered decision rules")
        p.add_argument("terms", nargs="*")
        p.add_argument("--domain")
        if name == "find":
            p.add_argument("--kind", choices=KINDS)
            p.add_argument("--region")
            p.add_argument("--checkable", action="store_true")
    p = commands.add_parser("start", help="Create a review without any positive assumptions")
    for key in CONTEXT:
        p.add_argument("--action-date" if key == "actionDate" else "--" + key, dest=key, required=True)
    p.add_argument("--intent", help="Local JSON file describing the sponsor's intent and dependencies")
    p.add_argument("--advance", help="Local supplier advance JSON. Adds the WSE advance policy.")
    selection = p.add_mutually_exclusive_group()
    selection.add_argument("--task", action="append", help="Select a task's sources. Repeat to combine tasks.")
    selection.add_argument("--source", action="append")
    selection.add_argument("--domain")
    selection.add_argument("--all", action="store_true")
    p = commands.add_parser("revise-advance", help="Append a dated advance snapshot and preserve earlier assessments")
    p.add_argument("packet")
    p.add_argument("snapshot")
    p = commands.add_parser("worksheet", help="Write a blank local spreadsheet for the pinned packet")
    p.add_argument("packet")
    p.add_argument("--output", required=True)
    p.add_argument("--language", choices=["en", "zh-Hant"], default="en")
    p = commands.add_parser("import-sheet", help="Add dated reviews from a matching UTF-8 CSV file")
    p.add_argument("packet")
    p.add_argument("sheet")
    p = commands.add_parser("record", help="Append a dated reviewer assertion to a copy")
    p.add_argument("packet")
    for key in ("key", "recorded", "ref", "reviewer"):
        p.add_argument("--" + key, required=True)
    for field in ("entity", "site", "period"):
        p.add_argument("--evidence-" + field, help=f"Actual {field} covered by the evidence if different")
    p.add_argument("--valid-through", help="Last valid day for positive advance evidence")
    p.add_argument("--lane", choices=["scope", "evidence"], required=True)
    p.add_argument("--state", choices=STATES, required=True)
    p = commands.add_parser("assess", help="Run the evidence and rule evaluators")
    p.add_argument("packet")
    p.add_argument("--cutoff", required=True)
    p.add_argument("--compare-from")
    args = parser.parse_args(argv)
    if args.command == "browser":
        from .atlas_browser import write_browser
        return {"file": str(write_browser(args.output))}
    if args.command == "rules":
        from .coverage import load_validated
        rows = load_validated()["rules"].values()
        return list(search((r for r in rows if not args.domain or args.domain in r["domains"]), args.terms))
    directory = catalog()
    if args.command == "find":
        return list(search((s for s in directory.values()
                            if (not args.domain or s["domain"] == args.domain)
                            and (not args.kind or s["kind"] == args.kind)
                            and (not args.region or s["region"].casefold() == args.region.casefold())
                            and (not args.checkable or s.get("checks"))), args.terms))
    if args.command == "start":
        if args.task is not None:
            from .atlas_browser import TASKS
            require(all(t in TASKS for t in args.task), "Choose a task from docs/standards/tasks.md")
            selected = sorted({sid for t in args.task for sid in TASKS[t]["ids"]})
        else:
            selected = args.source or [sid for sid, src in directory.items()
                                       if args.all or args.domain == src["domain"]]
        context = {key: getattr(args, key) for key in CONTEXT}
        if args.intent is not None:
            context["intent"] = load(args.intent)
        if args.advance is not None:
            context["advances"] = [load(args.advance)]
            require(selected or args.domain is None, "Unknown domain")
        return start(context, selected, directory)
    packet = decode_json(sys.stdin.read()) if args.packet == "-" else load(args.packet)
    if args.command == "revise-advance":
        return advance.revise(packet, directory, load(args.snapshot))
    if args.command == "worksheet":
        from .atlas_sheet import worksheet
        return worksheet(packet, directory, args.language, args.output)
    if args.command == "import-sheet":
        from .atlas_sheet import apply_sheet
        return apply_sheet(packet, directory, args.sheet)
    if args.command == "record":
        return record(packet, directory, **{k: v for k, v in vars(args).items() if k not in ("command", "packet")})
    return assess(packet, directory, args.cutoff, args.compare_from)


def main():
    try:
        print(json.dumps(dispatch(sys.argv[1:]), ensure_ascii=False, indent=2))
    except (ValueError, EngineUnavailable, OSError, csv.Error) as error:
        raise SystemExit(f"Review stopped / 審查中止 — {error}") from error


if __name__ == "__main__":
    main()
