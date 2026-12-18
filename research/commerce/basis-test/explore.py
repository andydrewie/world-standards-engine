"""Exploratory probes designed after first score. Never pool with the sealed cases."""
from copy import deepcopy
import json

from score import locked, run, encode


def build():
    _, book = locked()
    examples = {c["id"]: c["data"] for pool in book.values() for c in pool}
    out = []

    def add(base, issue, *edits):
        d = deepcopy(examples[base])
        for path, value in edits:
            node = d
            keys = path.split(".")
            for key in keys[:-1]:
                node = node[int(key)] if key.isdigit() else node[key]
            node[keys[-1]] = value
        out.append(dict(id=f"A{len(out)+1:02d}", base=base, issue=issue, edits=edits, data=d))

    # Scope of an existing receipt at planning.
    add("D02", "Dispatch, visible conflicting receipt", ("groups.0.receipt.proof", "conflict"))
    add("D02", "Same conflict at planning", ("groups.0.receipt.proof", "conflict"), ("stage", "plan"))
    add("D20", "Confirmation reused across two visible groups at planning", ("stage", "plan"))
    add("D02", "Conflict in a receipt under a copied parent group",
        ("groups.0.receipt.proof", "conflict"), ("groups.0.proof", "copied"))

    # Current action date and planned movement dates ask different questions.
    add("D11", "Final air movement exactly on the through date", ("schedule.through", "2026-12-22"))
    add("D11", "Final air movement the next day after the through date", ("schedule.through", "2026-12-21"))
    add("D02", "Review after the scheduled departure",
        ("at", "2026-12-15T16:01Z"))
    add("D02", "Reviewer deadline one minute too generous for stipulated air departure",
        ("groups.0.due", "2026-12-15T14:01Z"), ("groups.0.receipt.given", "2026-12-15T14:01Z"))
    add("D02", "Reviewer deadline after scheduled departure, citation itself timely",
        ("groups.0.due", "2026-12-15T17:00Z"))

    # Isolate the two dimensions, then add independent live-register evidence.
    add("D23", "Currency unresolved, explicit device mismatch", ("groups.1.parts.0.units", 5))
    add("D24", "Unit unresolved, explicit USD mismatch",
        ("groups.1.parts.0.drawCents", 400001), ("groups.1.licensedCents", 400001))
    add("D23", "Unreviewed currency should not be converted by numeric coincidence",
        ("groups.1.parts.0.drawCents", 400001), ("groups.1.licensedCents", 400001))
    add("D24", "No carton conversion supplied", ("groups.1.parts.0.units", 2))
    add("D32", "Release received on the decision day, time unspecified",
        ("schedule.entries.2.known", "2026-12-15"))
    add("D32", "Release learned tomorrow", ("schedule.entries.2.known", "2026-12-16"))
    add("D32", "Release absent", ("schedule.entries", examples["D32"]["schedule"]["entries"][:2]))
    return out


def execute(module, revision):
    return encode(dict(revision=revision, stage="exploratory",
                       calls=[dict(base=x["base"], issue=x["issue"], edits=x["edits"],
                                   **run(x, module.check)) for x in build()]))
