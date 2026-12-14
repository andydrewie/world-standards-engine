"""Optional buyer policy for a single supplier advance. No bank, bureau or registry connector."""

from copy import deepcopy

from .atlas_exposure import exposure_summary, validate_exposure
from .records import canonical, digest

POLICY = "wse-advance"
SCHEMA = "wse-source-review/3"
BASE = ("supplierId", "contractRef", "marketsRef")
PAYMENT = ("beneficiaryId", "accountToken", "providerId", "instructionRef")
DETAILS = (*BASE, "ownershipRef", "operationsRef", *PAYMENT)
# Unlisted questions (including supplemental external sources) depend on the
# entire transaction. Every core question depends on seller, terms and markets.
EXTRA = {
    "identity": (),
    "ownership": ("ownershipRef",),
    "restrictions": ("ownershipRef", "operationsRef", *PAYMENT, "exposure"),
    "conduct": ("ownershipRef", "operationsRef", "beneficiaryId", "providerId"),
    "capacity": ("ownershipRef", "operationsRef", "exposure"),
    "operations": ("ownershipRef", "operationsRef"),
    "exposure": ("ownershipRef", "exposure"),
    "recourse": ("ownershipRef", "beneficiaryId", "exposure"),
    "provider": PAYMENT + ("exposure",),
    "account": PAYMENT + ("exposure",),
    "discharge": PAYMENT + ("exposure",),
    "authority": ("ownershipRef", "operationsRef", *PAYMENT, "exposure"),
}


def validate_history(ctx):
    from .atlas import day, fields, input_names, require
    history = ctx["advances"]
    require(isinstance(history, list) and history, "Missing advance snapshot")
    last = None
    for row in history:
        fields(row, (*DETAILS, "recordedOn", "exposure"))
        input_names(row, DETAILS)
        when = day(row["recordedOn"])
        require(when <= ctx["actionDate"], "Advance recorded after proposed payment")
        if last is not None:
            require(when > last["recordedOn"], "Use one ordered snapshot per day")
            require(any(row[k] != last[k] for k in (*DETAILS, "exposure")), "Unchanged advance")
        validate_exposure(row["exposure"])
        require(row["exposure"]["advanceMinor"] > 0, "Enter a positive advance")
        if row["exposure"]["guaranteeRef"] is not None:
            input_names(row["exposure"], ("guaranteeRef",))
        last = row


def scope_history(history, key):
    """Pin the transitions so reverting to an earlier account cannot revive an old yes."""
    sid, _, check = key.partition(".")
    keys = (*BASE, *EXTRA[check]) if sid == POLICY else (*DETAILS, "exposure")
    events = []
    for row in history:
        values = {k: row[k] for k in keys}
        if not events or events[-1][1] != values:
            events.append([row["recordedOn"], values])
    return digest(canonical(events))


def revise(packet, directory, replacement):
    from .atlas import require, validate
    validate(packet, directory)
    require(packet["schema"] == SCHEMA, "Start with --advance before revising")
    updated = deepcopy(packet)
    updated["context"]["advances"].append(deepcopy(replacement))
    validate(updated, directory)
    require(all(r["recorded"] < replacement["recordedOn"] for r in packet["records"]),
            "Revision must follow the previous review day. Preserve the earlier packet.")
    return updated


def check_record(ctx, row):
    from .atlas import day, require
    require(row["recorded"] >= ctx["advances"][0]["recordedOn"], "Record predates advance")
    if row["lane"] == "evidence" and row["state"] == "yes":
        require(day(row["validThrough"]) >= row["recorded"], "Evidence expired before it was recorded")


def decision(report):
    """Summarize the existing Lean findings and buyer limit. Never confer approval."""
    snapshot = report["context"]["advances"][-1]
    exposure = exposure_summary(snapshot["exposure"])
    blockers, open_items = [], []
    for f in report["findings"]:
        key = f["ruleId"]
        if f["evaluation"] == "condition-unmet" or f["evidenceReview"].get("reportedAdverse"):
            blockers.append(key)
        elif f["evaluation"] != "satisfied" and (
                f["sourceId"] == POLICY or f["evaluation"] != "not-applicable"):
            open_items.append(key)
    if exposure["limitStatus"] == "exceeded":
        blockers.append("gross-limit")
    elif exposure["limitStatus"] != "within":
        open_items.append("gross-limit")
    if report["cutoff"] > report["context"]["actionDate"]:
        open_items.append("past-action-date")
    status = ("hold" if blockers else "investigate" if open_items or report["coverageGaps"]
              else "human-review")
    return {
        "policy": POLICY, "status": status, "blocking": blockers, "open": open_items,
        "manualSources": list(report["coverageGaps"]),
        "exposure": exposure, "supplierId": snapshot["supplierId"],
        "beneficiaryId": snapshot["beneficiaryId"],
        "thirdPartyPayee": snapshot["supplierId"] != snapshot["beneficiaryId"],
        "changedFields": changed_fields(report["context"]["advances"]),
        "executionAuthorized": False,
    }


def changed_fields(history):
    if len(history) < 2:
        return []
    last, current = history[-2:]
    return [k for k in (*DETAILS, "exposure") if last[k] != current[k]]


def replay_example():
    """Generate only the public fictional example, never a user's transaction."""
    from .atlas import catalog, review
    from .records import ROOT, load
    folder = ROOT / "research/atlas"
    sources = catalog()
    packet = load(folder / "advance-reviewed.json")
    for name in ("advance-affiliate.json", "advance-increase.json"):
        packet = revise(packet, sources, load(folder / name))
    views = []
    for snapshot in packet["context"]["advances"]:
        result = review(packet, sources, snapshot["recordedOn"])
        views.append(dict(day=result["cutoff"], counts=dict(result["counts"]),
                          packetSha256=result["visiblePacketSha256"], **result["advanceReview"]))
    return views


if __name__ == "__main__":
    import json
    print(json.dumps(replay_example(), ensure_ascii=False, indent=2, sort_keys=True))
