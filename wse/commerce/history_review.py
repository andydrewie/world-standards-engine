"""Private holder review across several complete versions of the same proposal.

A trusted register travels separately. No search for undisclosed books, permission
to share, signature, inference about missing files or new business authority.
Only the current proposal is routed. Full dated records stay with their holder.
"""
from __future__ import annotations

from hashlib import sha256
from hmac import compare_digest
from pathlib import Path
import re

from . import continuity, dispositions, engine, schema, wire

VERSION = "merchant-history/1"
RESULT = "merchant-history-review/1"
MAX_REVISIONS = 24
NONE = dict(approve=False, authorize=False, execute=False, publish=False)
CHOICES = {
    "gap": ("A payment predates the second review", "第二次覆核前已有付款"),
    "trim": ("Submit the current balance", "改依最新餘額申請"),
    "correction": ("Verify a correction", "核實更正"),
}


def fixture(name):
    """A filing-date gap. Both adjacent comparisons can reach a reviewer."""
    from .library import case
    from .examples import document
    wire.need(type(name) is str and name in CHOICES, "unknown filed sequence")
    first = case("part-paid")
    second = case("older-invoice")
    second["proposal"]["amountMinor"] = first["proposal"]["amountMinor"]
    document(second, ["collection", "account"], issue=second["asOf"])
    last = case({"gap":"older-invoice", "trim":"reduced-draw",
                 "correction":"reconciled-draw"}[name])
    last["proposal"]["revision"] = 3
    return {"version":VERSION, "packets":[first, second, last]}


def _checked(request, register):
    wire.clean(request)
    wire.clean(register)
    wire.exact(request, ("version","packets"), "retained review")
    wire.need(request["version"] == VERSION, "wrong history protocol")
    files = request["packets"]
    wire.need(type(files) is list and 1 <= len(files) <= MAX_REVISIONS, "invalid review count")
    wire.need(len(wire.canonical(request)) <= wire.MAX_BYTES, "oversize history")
    wire.need(type(register) is list and len(register) == len(files), "register count mismatch")
    last = None
    for file, expected in zip(files, register, strict=True):
        wire.need(type(expected) is str and re.fullmatch("[0-9a-f]{64}", expected)
                  and compare_digest(expected,wire.sha(file)), "packet differs from registered sequence")
        schema.validate(file)
        if last is not None:
            wire.need(last["proposal"]["id"] == file["proposal"]["id"] and last["action"] == file["action"],
                      "mixed case or action")
            wire.need(last["asOf"] <= file["asOf"] and
                      last["proposal"]["revision"] < file["proposal"]["revision"],
                      "out of order date or revision")
        last = file
    return files


def _summary(report):
    wire.need(report["permissions"] == NONE, "permission escalation")
    return dict(revision=report["proposal"]["revision"], asOf=report["asOf"],
                actionDate=report["actionDate"], handoff=report["handoff"], digest=report["digest"],
                blocking=report["blocking"], open=report["open"],
                amountMinor=report["proposal"]["amountMinor"],
                ceilingMinor=report["calculations"].get("maximumMinor"),
                unpaidMinor=continuity.limit(report, "invoice-balance"))


def assess(request, register):
    """Replay every earlier submission against this candidate, O(n) comparisons.

    With one packet there is no earlier objection to inspect. A past adverse
    decision matters only to the extent its grounds persist under the ordinary
    comparison, including stricter limits previously reported on a smaller request.
    Matching a register digest cannot authenticate its entries or the register.
    """
    files = _checked(request, register)
    current = schema.report(engine.evaluate(files[-1]))
    now = _summary(current)
    comparisons = []
    stops, requests = set(), set()
    comparisons_raw = [schema.report(engine.compare(f, files[-1]), comparison=True) for f in files[:-1]]
    history = [dispositions.Filing(f, r["previous"]) for f,r in zip(files[:-1],comparisons_raw,strict=True)]
    final = dispositions.Filing(files[-1],current)
    for i, r in enumerate(comparisons_raw):
        wire.need(r["current"]["digest"] == current["digest"] and r["permissions"] == NONE,
                  "unstable evaluation")
        prior = r["previous"]
        held = dispositions.reconcile(history[i], history[i+1:], final, r)
        pending = held["remaining"]
        binding = held["binding"]
        stops.update(binding)
        requests.update(set(pending).difference(binding))
        comparisons.append(dict(prior=_summary(prior), handoff=r["handoff"],
                                digest=r["digest"], unresolvedHistory=r["unresolvedHistory"],
                                disposition=held,
                                blockingHistory=binding, retainedSupport=r["retainedSupport"],
                                reconsidered=[v["id"] for v in r["reconsidered"]]))
    handoff = ("hold-proposal" if stops or current["blocking"] else
               "reassess" if current["retrospective"] else
               "seek-evidence" if requests else current["handoff"])
    by_latest = comparisons[-1]["handoff"] if comparisons else now["handoff"]
    # Do not expose packet hashes, counts or prior issues outside the holder.
    data = dict(version=RESULT, action=current["action"], case=current["proposal"]["id"],
                current=current, comparisons=comparisons, handoff=handoff, latestPair=by_latest,
                historyChangedRoute=handoff != by_latest, blockingHistory=sorted(stops),
                openHistory=sorted(requests - stops), unresolvedHistory=sorted(stops | requests),
                permissions=dict(NONE), disclosure={"audience":"internal-review","default":"withhold"},
                limits=["The register is a separate trust assumption.",
                        "Unrecorded activity and missing originals outside the register remain unknown.",
                        "Each earlier file is compared to the candidate under the same selected policy.",
                        "Dispositions record additional questions and intervening cures. Raw comparisons are retained.",
                        "Amounts are in USD cents. A numeric ceiling alone never decides eligibility.",
                        "No action is authorized."],
                replay=dict(count=len(files), registerSha256=wire.sha(register),
                            sequenceSha256=wire.sha(request),
                            engine=current["reproducibility"]["implementationSha256"],
                            reviewerSha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                            dispositionSha256=sha256(Path(dispositions.__file__).read_bytes()).hexdigest()))
    data["digest"] = wire.sha(data)
    return wire.clean(data)
