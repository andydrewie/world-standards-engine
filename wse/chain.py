"""A local, append-only supply review. Leaf checks resolve in Lean, as do their conjunctions."""

import argparse
import json

from . import board, freight
from .decision import shape, text
from .portfolio import day
from .records import ROOT, canonical, digest, index_unique, load
from .review_errors import message, require
from .service import evaluate

RESEARCH = ROOT / "research/chain"
POLICY = load(ROOT / "cases/chain/policy.json")
CHECKS = index_unique(POLICY["checks"], "check")
PROMISES = index_unique(POLICY["promises"], "promise")
VERSION = POLICY["version"]
POLICY_HASH = digest(canonical(POLICY))
IDENTITY = "entity buyer site item order terms date market"
COMPONENTS = "feed processor pack adhesive equipment route service"
BAD = ("Check the order, review fields and version.", "請核對訂單、審查欄位與版本。")
INVALID = ("This history does not reproduce. Reopen an intact export.", "紀錄無法重現，請開啟完整的匯出檔。")
DATES = ("Check dates against the policy date, cutoff and action date.", "請核對政策日期、截止日與行動日。")


def sources():
    items = index_unique([r for name in ("upstream", "assembly", "product", "distribution", "freight-sources")
                         for r in load(RESEARCH / (name + ".json"))], "source")
    needed = {k for row in CHECKS.values() for k in row["sources"]}
    require(needed == set(POLICY["sourceBindings"]) and all(
        k in items and digest(canonical(items[k])) == POLICY["sourceBindings"][k] for k in needed
    ), ("Source receipt changed. Verify the policy before replay.", "來源紀錄已變更，請先核對政策。"))
    return items


def packet_for(case):
    """The order, original configuration and buyer commitments are fixed for a review."""
    shape(case, IDENTITY + " current commitments example")
    require(type(case["example"]) is bool and all(text(case[k]) for k in IDENTITY.split()), BAD)
    require(day(case["date"]) >= POLICY["asOf"], DATES)
    validate_config(case["current"])
    validate_keys(case["commitments"])
    require(case["commitments"], BAD)
    return dict(version=VERSION, policy=POLICY_HASH, case=case, steps=[])


def validate_config(config):
    shape(config, COMPONENTS)
    require(all(text(v) for v in config.values()), BAD)


def validate_keys(keys):
    require(isinstance(keys, list) and all(text(k) and k in PROMISES for k in keys)
            and len(set(keys)) == len(keys), BAD)


def boundary(config, shipping, which):
    """Keep the commercial quote out of technical bindings."""
    parts = {k: v for k, v in config.items() if k != "route"}
    parts.update(lane=[config["route"]], days=None, factors=None)
    if shipping is not None:
        route = shipping[which]
        parts["lane"].extend([shipping["massKg"], [[leg["mode"], leg["km"]] for leg in route["legs"]]])
        parts["days"] = route["days"]
        parts["factors"] = [shipping["basis"], [leg["intensity"] for leg in route["legs"]]]
    return parts


def selection(case, step, proposed):
    base = boundary(case["current"], step["freight"], "current")
    changed = sorted(k for k in base if base[k] != proposed[k])
    routes = {key: [] for key in PROMISES}
    for k in case["commitments"]:
        routes[k].append("order")
    for field in changed:
        for target in POLICY["triggers"].get(field, []):
            routes[target].append("change." + field)
    # Extra reviews can only extend the declared or change-triggered scope.
    required = {k for k in routes if routes[k]}
    for k in routes:
        if not routes[k] and (step["mode"] == "all" or k in step["extra"]):
            routes[k].append(step["mode"])
    return changed, routes, required


def evaluate_step(case, step, ledger, previous):
    shape(step, "proposal cutoff mode extra add freight")
    validate_config(step["proposal"])
    validate_keys(step["extra"])
    require(step["mode"] in ("auto", "custom", "all") and
            (step["mode"] == "custom" or not step["extra"]), BAD)
    cutoff = day(step["cutoff"])
    require(POLICY["asOf"] <= cutoff <= case["date"], DATES)
    quote = None if step["freight"] is None else freight.compare(step["freight"])
    proposed = boundary(step["proposal"], step["freight"], "proposal")
    changed, selection_by_id, required = selection(case, step, proposed)
    checks, rules, facts, groups = {}, [], {}, []
    identity = {k: case[k] for k in IDENTITY.split()}
    scopes = {k: digest(canonical([POLICY_HASH, identity, k, {s: proposed[s] for s in check["bind"]}]))
              for k, check in CHECKS.items()}
    require(isinstance(step["add"], list) and len(step["add"]) + len(ledger) <= 200, BAD)
    for event in step["add"]:
        shape(event, "check state ref recorded")
        key = event["check"]
        require(text(key) and key in CHECKS and CHECKS[key]["basis"] != "calculation"
                and event["state"] in ("yes", "no", "unknown", "withdrawn")
                and text(event["ref"]), BAD)
        require(day(event["recorded"]) <= cutoff, DATES)
        row = dict(**event, scope=scopes[key])
        ledger.append(dict(**row, id=digest(canonical(row))))
    index_unique(ledger, "record")
    for key, check in CHECKS.items():
        if check["basis"] == "calculation":
            continue
        rows = [e for e in ledger if e["check"] == key]
        subject = dict(entity=case["entity"], site=case["site"], period=case["date"])
        groups.append(dict(id=key, **subject, scope=scopes[key], records=[
            dict(**subject, scope=r["scope"], recorded=r["recorded"], state=r["state"]) for r in rows]))
        latest = max((r["recorded"] for r in rows if r["recorded"] <= cutoff), default=None)
        checks[key] = dict(scope=scopes[key], refs=[r["id"] for r in rows if r["recorded"] == latest])
    checks, resolver, permission = board.resolve_groups(cutoff, "none", groups, checks)
    complete = quote is not None and quote["proposalKg"] is not None
    checks["figures"] = dict(state="yes" if complete else "unknown", fit="computed" if complete else "missing",
                             scope=scopes["figures"], refs=[])
    facts.update({k: v["state"] for k, v in checks.items()})
    for key, promise in PROMISES.items():
        facts["in." + key] = "yes" if selection_by_id[key] else "no"
        rules.append(dict(id=key, profiles=["supply"], domains=[promise["domain"]], effect="block",
                          interpretationId=f"supply.{key}.v1", applies={"op":"fact", "key":"in." + key},
                          requires={"op":"all", "args":[{"op":"fact", "key":k} for k in promise["needs"]]}))
    wire = dict(schemaVersion="1.0.0", decisionId="Supply-" + digest(canonical([case, step, ledger])),
                profile="supply", actionDate=case["date"], knowledgeDate=cutoff, coverageGaps=[],
                proposedAlternativeId="order", rules=rules, alternatives=[
                    dict(id="order", label="Selected review", facts=facts, costs=[]),
                    dict(id="required", label="Order and changed activities", facts={
                        **facts, **{"in." + k:"no" for k in PROMISES if k not in required}}, costs=[])])
    result, evaluator = evaluate(wire)
    all_checks, minimum = result["alternatives"]
    outcomes = {}
    for finding in all_checks["findings"]:
        key = finding["ruleId"]
        needs = PROMISES[key]["needs"]
        outcomes[key] = dict(**finding, required=key in required, triggeredBy=selection_by_id[key],
                             scope="included" if selection_by_id[key] else "outside-review",
                             gaps=[k for k in needs if facts[k] != "yes"] if selection_by_id[key] else [])
    requests = []
    for k, entry in checks.items():
        entry["affects"] = [p for p, value in outcomes.items() if selection_by_id[p] and k in PROMISES[p]["needs"]]
        if entry["affects"] and entry["state"] != "yes":
            requests.append(dict(**CHECKS[k], **entry))
    delta = dict(changedChecks=[], preserved=[], reopened=[], changedPromises=[])
    if previous is not None:
        for k, row in checks.items():
            before = previous["checks"][k]
            if any(before[f] != row[f] for f in ("state", "fit", "scope", "refs")):
                delta["changedChecks"].append(k)
            elif row["state"] == "yes" and row["affects"] and before["affects"]:
                delta["preserved"].append(k)
        for k, row in outcomes.items():
            old = previous["promises"][k]
            if row != old:
                delta["changedPromises"].append(k)
            if old["evaluation"] == "satisfied" and row["evaluation"] in ("blocked", "unresolved"):
                delta["reopened"].append(k)
    # An amendment to a source calls for a scoped re-review, never automatic adoption.
    dependencies = {}
    for key, row in checks.items():
        if not row["affects"]:
            continue
        for source in CHECKS[key]["sources"]:
            dependencies.setdefault(source, {})[key] = row["affects"]
    original = boundary(case["current"], step["freight"], "current")
    differences = {key:dict(before=original[key], proposed=proposed[key]) for key in changed}
    answer = dict(cutoff=cutoff, changedInputs=changed, changes=differences,
                  previousDigest=previous["digest"] if previous else None,
                  sourceDependencies=dependencies, status=all_checks["status"],
                  requiredStatus=minimum["status"], promises=outcomes, checks=checks, requests=requests,
                  excluded=[r["id"] for r in ledger if r["recorded"] > cutoff], delta=delta,
                  freight=quote, wire=wire, executionAuthorized=permission, publicationAuthorized=False)
    return dict(**answer, digest=digest(canonical(answer)), execution={**resolver, **evaluator})


def review(packet, append=None):
    """Reconstruct bindings from the revision at which each event was recorded."""
    shape(packet, "version policy case steps checksum")
    require(packet["checksum"] == digest(canonical({k:v for k,v in packet.items() if k != "checksum"})), INVALID)
    case = packet["case"]
    fresh = packet_for(case)
    require(packet["version"] == VERSION and packet["policy"] == POLICY_HASH and isinstance(packet["steps"],list)
            and 1 <= len(packet["steps"]) + (append is not None) <= 24, INVALID)
    history, ledger = [], []
    steps = packet["steps"] + ([] if append is None else [dict(input=append, digest=None)])
    baseline = None
    for i, entry in enumerate(steps):
        shape(entry, "input digest")
        step = entry["input"]
        shape(step, "proposal cutoff mode extra add freight")
        shipping = step["freight"]
        if shipping is not None:
            shape(shipping, "current proposal currency massKg basis")
        initial = None if shipping is None else {k:v for k,v in shipping.items() if k != "proposal"}
        if i == 0:
            baseline = initial
        require(initial == baseline, INVALID)
        answer = evaluate_step(case, step, ledger, history[-1] if history else None)
        if i < len(packet["steps"]):
            require(entry["digest"] == answer["digest"], INVALID)
        fresh["steps"].append(dict(input=step, digest=answer["digest"]))
        history.append(answer)
    fresh["checksum"] = digest(canonical(fresh))
    report = dict(packet=fresh, model=POLICY, sources=sources(), ledger=ledger, history=history,
                actions=action_list(case, step, history[-1]),
                limits=["reviewed-inputs-only","no-lot-inference","no-legal-clearance","no-publication",
                        "no-private-terms-inferred","no-personal-tracking"])
    from .brief import supply
    report["brief"] = supply(report)
    return report


def material_hold(gaps):
    """A change of processor cannot resolve a gap attached to the lot."""
    if "origin" in gaps:
        if "processor" in gaps:
            en, zh = "Verify its origin and custody.", "核實該批次的來源及保管鏈。"
        else:
            en, zh = "Verify its origin.", "核實該批次的來源。"
    elif "processor" in gaps:
        en, zh = "Confirm custody for this lot with a qualified processor.", "向合格加工廠確認該批次的保管鏈。"
    else:
        return None
    if set(gaps) - {"origin", "processor"}:
        en += " Resolve the other open checks too."
        zh += "其餘未決項目也須處理。"
    return ["Hold the affected material. " + en, "暫緩使用受影響的材料。" + zh]


def fallback(key, changes, definition, gaps):
    """Use the commitment's active gaps, even when only the estimate was selected."""
    hold = material_hold(gaps)
    if hold:
        if key == "footprint":
            return [hold[0] + " " + definition["alternative"][0], hold[1] + definition["alternative"][1]]
        return hold
    if key == "material" and "part" in gaps:
        return ["Hold the affected material until component approval covers this lot.",
                "確認零件認可涵蓋本批次前，暫緩使用受影響的材料。"]
    if key == "material" and "terms" in gaps:
        return ["Pause the commitment until the buyer confirms coverage.", "確認買方條款的適用範圍前，暫緩承諾。"]
    if key == "material" and "feed" not in changes:
        return ["Hold the affected material until its origin and custody are confirmed.",
                "確認來源及保管紀錄前，暫緩使用受影響的材料。"]
    return definition["alternative"]


def action_list(case, step, result):
    """A projection for the receiving team. Never infer work from a change log."""
    active, outside = {}, []
    for key, row in result["promises"].items():
        if row["scope"] == "outside-review":
            outside.append(key)
            continue
        active[key] = {field: row[field] for field in ("required", "evaluation", "triggeredBy", "gaps")}
        active[key]["name"] = PROMISES[key]["name"]
        if row["gaps"]:
            active[key]["alternative"] = fallback(key, result["changes"], PROMISES[key], row["gaps"])
    fields = "id owner ask basis sources affects state fit".split()
    tasks = [{k: row[k] for k in fields} for row in result["requests"]]
    freight_delta = result["freight"]
    if freight_delta is not None:
        freight_delta = dict(freight_delta, currency=step["freight"]["currency"],
                             massKg=step["freight"]["massKg"], boundary="transport-legs-only")
    return dict(version="supply-actions/1", policy=VERSION, policyHash=POLICY_HASH,
                assessment=result["digest"], previous=result["previousDigest"],
                case={k: case[k] for k in "entity buyer site market order item date example".split()},
                cutoff=result["cutoff"], mode=step["mode"], languages=["en", "zh-Hant"],
                requiredStatus=result["requiredStatus"], status=result["status"],
                changes=result["changes"], reopened=result["delta"]["reopened"],
                preservedChecks=result["delta"]["preserved"], commitments=active, outside=outside,
                tasks=tasks, freight=freight_delta, executionAuthorized=result["executionAuthorized"],
                publicationAuthorized=result["publicationAuthorized"], replayable=False)


def start(case, step):
    fresh = packet_for(case)
    return review(dict(**fresh, checksum=digest(canonical(fresh))), step)


def submit(body):
    """A first intake, an additional step, or a saved export."""
    require(isinstance(body, dict), BAD)
    if "case" in body:
        shape(body, "case step")
        return start(body["case"], body["step"])
    if "step" in body:
        shape(body, "packet step")
        return review(body["packet"], body["step"])
    shape(body, "packet")
    return review(body["packet"])


def unpack(data):
    """Only replay inputs. Previously rendered conclusions cannot become evidence."""
    require(isinstance(data, dict), INVALID)
    require(data.get("version") not in ("supply-actions/1", "decision-brief/1"),
            ("Task list only. Open the saved review or full result.", "此為工作清單，請開啟已儲存的審查或完整結果。"))
    if "history" in data:
        # Older full exports did not include the derived action list.
        shape(data, "packet model sources ledger history limits" + (" actions" if "actions" in data else "")
              + (" brief" if "brief" in data else ""))
        require(isinstance(data["packet"], dict) and "checksum" in data["packet"], INVALID)
        return data["packet"]
    return data


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--catalog", action="store_true", help="Describe the reviewed policy and source IDs")
    cli.add_argument("file", nargs="?", help="Intake, request, saved packet or exported review")
    cli.add_argument("--append", help="Path to a new revision")
    cli.add_argument("--actions", action="store_true", help="Export current tasks and affected commitments only")
    args = cli.parse_args()
    if args.catalog:
        if args.file or args.append or args.actions:
            cli.error("Choose a review or --catalog")
        print(json.dumps(dict(policy=POLICY, policyHash=POLICY_HASH, sources=sources()),
                         ensure_ascii=False, indent=2))
        return
    if not args.file:
        cli.error("Provide a review file or --catalog")
    try:
        data = unpack(load(args.file))
        if "checksum" in data:
            data = {"packet":data}
        if args.append:
            shape(data, "packet")
            data["step"] = load(args.append)
        report = submit(data)
    except (ValueError, OSError, KeyError, TypeError, OverflowError, RecursionError) as error:
        cli.error(" / ".join(message(error)))
    print(json.dumps(report["actions"] if args.actions else report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
