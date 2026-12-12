"""Append-only proposal records. Replay verifies meaning and receipts, never identity."""
from copy import deepcopy
from datetime import date
import re

from .records import canonical, digest


BUILDS = ("binarySha256", "evidenceBinarySha256")
EVENTS = {
    "create": {"proposal"},
    "revise": {"proposal", "reason"},
    "comment": {"kind", "target", "author", "text"},
    "decision": {"option", "state", "owner", "rationale", "tasks"},
    "task": {"id", "state", "ref"},
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def _blank():
    return dict(schemaVersion="1.0.0", versions=[], events=[], comments=[], decision=None,
                tasks=[], head=None, needsReview=False, executionAuthorized=False)


def _findings(assessment):
    return {(a["id"], f["ruleId"]): f for a in assessment["alternatives"] for f in a["findings"]}


def _changed(left, right):
    return sorted(k for k in left.keys() | right.keys()
                  if k not in left or k not in right or canonical(left[k]) != canonical(right[k]))


def _diff(prior, proposal, assessment):
    """Compare by stable option and rule, not by array position or shared run identifiers."""
    if prior is None:
        return dict(changes=[], changedInputs=[], unchangedFindings=0)
    old = prior["proposal"]
    inputs = _changed(old, proposal)
    if "options" in inputs:
        inputs.remove("options")
        a, b = ({x["id"]: x for x in p["options"]} for p in (old, proposal))
        if list(a) != list(b):
            inputs.append("options.order")
        for name in _changed(a, b):
            if name not in a or name not in b:
                inputs.append("options." + name)
            else:
                for key in _changed(a[name], b[name]):
                    prefix = "options." + name + "." + key
                    if key == "inputs":
                        inputs.extend(prefix + "." + field for field in _changed(a[name][key], b[name][key]))
                    else:
                        inputs.append(prefix)
    before, after = _findings(prior["assessment"]), _findings(assessment)
    changes = []
    for option, rule in _changed(before, after):
        previous = before.get((option, rule), {})
        current = after.get((option, rule), {})
        if not previous or not current:
            kind = "added" if current else "removed"
        elif previous["evaluation"] != current["evaluation"]:
            kind = "evaluation"
        else:
            kind = "evidence"
        changes.append(dict(option=option, ruleId=rule, before=previous.get("evaluation"),
                            after=current.get("evaluation"), kind=kind,
                            fields=_changed(previous, current)))
    return dict(changes=changes, changedInputs=sorted(inputs),
                unchangedFindings=len(before.keys() | after.keys()) - len(changes))


def _assess(p, vote, entry, original, inherited):
    from .board import assess

    result = assess(deepcopy(p), decision=vote, _inherited=inherited)
    require(result["executionAuthorized"] is False, "A simulation cannot authorize execution")
    # Reconstruct the historical receipt only after a fresh evaluation. Host-specific
    # executable bytes may differ. Every input digest, finding and other field must
    # reproduce. A subsequent revision always uses this host's measured digests.
    measured = {k: result["execution"][k] for k in BUILDS}
    builds = measured if original is None else original.get("builds")
    require(isinstance(builds, dict) and set(builds) == set(BUILDS) and
            all(isinstance(h, str) and re.fullmatch("[0-9a-f]{64}", h) for h in builds.values()),
            "Invalid executable receipts")
    result["execution"].update(builds)
    entry.update(builds=builds, assessmentSha256=digest(canonical(result)))
    return result


def _version(doc, event, entry, original):
    p = event["proposal"]
    require(isinstance(p, dict), "Expected a proposal")
    prior = doc["versions"][-1] if doc["versions"] else None
    if prior:
        old = prior["proposal"]
        require(_text(event["reason"]), "A revision needs a reason")
        require(all(p.get(k) == old[k] for k in ("id", "family")), "Create a separate proposal for a new ID or family")
        require(_text(p.get("cutoff")) and p["cutoff"] >= old["cutoff"], "Cannot move a revision cutoff backwards")
        rows, previous = p.get("records"), old["records"]
        require(isinstance(rows, list) and canonical(rows[:len(previous)]) == canonical(previous),
                "Keep earlier evidence, including retired options. Append a correction or withdrawal.")
    vote = doc["decision"]["state"] if doc["decision"] else "none"
    result = _assess(p, vote, entry, original, len(previous) if prior else 0)
    doc["versions"].append(dict(version=entry["version"], proposal=p, assessment=result,
                                reason=event.get("reason", ""), **_diff(prior, p, result)))


def _new_tasks(items, existing):
    require(isinstance(items, list), "Decision tasks must be a list")
    ids = {t["id"] for t in existing}
    for task in items:
        require(isinstance(task, dict) and set(task) == {"id", "owner", "phase", "due", "text"}
                and all(_text(v) for v in task.values()), "Incomplete task")
        require(task["id"] not in ids, "A task ID cannot replace an existing obligation")
        ids.add(task["id"])
        require(task["phase"] in ("before", "after"), "Unknown task phase")
        require(date.fromisoformat(task["due"]).isoformat() == task["due"], "Expected an ISO due date")


def _pending(tasks):
    return any(t["phase"] == "before" and t["state"] == "open" for t in tasks)


def _decision(doc, event, stamp, entry, original):
    version = doc["versions"][-1]
    vote, option = event["state"], event["option"]
    require(vote in ("conditional", "approved", "deferred", "declined"), "Unknown decision")
    require(_text(event["rationale"]) and _text(event["owner"]), "Identify the decision owner and rationale")
    _new_tasks(event["tasks"], doc["tasks"])
    plans = {a["id"]: a for a in version["assessment"]["alternatives"]}
    require(_text(option) and option in plans, "Select a current alternative")
    new = [dict(t, **stamp, option=option, state="open", ref=None) for t in event["tasks"]]
    pending = _pending(doc["tasks"] + new)
    if vote == "approved":
        eligible = version["assessment"]["recommendation"]["eligibleIds"]
        require(option in eligible and plans[option]["status"] == "ready-within-assessed-scope" and not pending,
                "Approval requires an eligible option and completion of the preconditions")
    if vote == "conditional":
        require(any(t["phase"] == "before" and t["state"] == "open" and t["option"] == option
                    for t in doc["tasks"] + new), "Specify a pending precondition for this option")
    # Pass the actual vote through the executed Lean permission boundary.
    _assess(version["proposal"], vote, entry, original, len(version["proposal"]["records"]))
    # Preserve the preference screen the reviewer actually saw. A vote may
    # depart from that screen. A vote cannot change the compliance finding.
    policy = version["assessment"]["recommendation"]
    row = next(r for r in version["assessment"]["finance"]["estimates"] if r["id"] == option)
    doc["decision"] = dict(event, **stamp, simulated=True, executionAuthorized=False,
                           recommendedOption=policy["alternativeId"], budgetFit=row["capFit"],
                           recommendationStatus=policy["status"])
    doc["tasks"].extend(new)


def _apply(doc, event, original=None):
    require(isinstance(event, dict) and _text(event.get("type")), "Expected a board event")
    kind = event["type"]
    require(kind in EVENTS and set(event) == EVENTS[kind] | {"type"}, "Unknown or incomplete board event")
    require((kind == "create") == (not doc["versions"]), "Create the proposal exactly once")
    version = len(doc["versions"]) + int(kind in ("create", "revise"))
    entry = dict(sequence=len(doc["events"]) + 1, version=version, event=event, previous=doc["head"])
    if kind in ("create", "revise"):
        _version(doc, event, entry, original)
    else:
        assessment = doc["versions"][-1]["assessment"]
        stamp = dict(version=version, decisionId=assessment["decisionId"],
                     knowledgeDate=assessment["knowledgeDate"])
        if kind == "comment":
            require(event["kind"] in ("fact", "interpretation", "preference", "dissent", "question")
                    and _text(event["author"]) and _text(event["text"]), "Incomplete or unsupported comment")
            targets = {"proposal", "assumptions"} | {a + "/" + r for a, r in _findings(assessment)}
            require(_text(event["target"]) and event["target"] in targets, "Unknown comment target at this revision")
            doc["comments"].append(dict(event, **stamp))
        elif kind == "decision":
            _decision(doc, event, stamp, entry, original)
        else:
            task = next((t for t in doc["tasks"] if t["id"] == event["id"]), None)
            require(task is not None, "Unknown task")
            require(event["state"] in ("open", "done") and task["state"] != event["state"]
                    and _text(event["ref"]), "A task change needs a distinct state and reference")
            task.update(state=event["state"], ref=event["ref"], updatedVersion=version)
    choice = doc["decision"]
    # A task receipt is neither evidence of compliance nor a new human decision.
    doc["needsReview"] = choice is not None and (
        choice["version"] != version or choice["state"] == "conditional"
        or (choice["state"] == "approved" and _pending(doc["tasks"])))
    entry["hash"] = digest(canonical(entry))
    doc["head"] = entry["hash"]
    doc["events"].append(entry)


def reopen(doc, *, expected_head=None):
    """Rebuild all projections. A separately held head also detects replacement or truncation."""
    require(isinstance(doc, dict) and isinstance(doc.get("events"), list) and doc["events"],
            "Expected a nonempty decision history")
    if expected_head is not None:
        require(expected_head == doc.get("head"), "Decision history does not match the trusted head")
    rebuilt = _blank()
    for entry in deepcopy(doc["events"]):
        require(isinstance(entry, dict), "Invalid event receipt")
        _apply(rebuilt, entry.get("event"), original=entry)
        require(canonical(entry) == canonical(rebuilt["events"][-1]), "Event receipt failed replay")
    require(canonical(doc) == canonical(rebuilt), "Saved decision differs from the replayed history")
    return rebuilt


def step(doc, event):
    """Return a new document and leave the caller's prior snapshot intact."""
    updated = _blank() if doc is None else reopen(doc)
    _apply(updated, deepcopy(event))
    return updated
