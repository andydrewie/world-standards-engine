"""Resolve co-scoped factual claims without granting a source overwrite power."""

from .records import canonical


def resolve_states(states):
    known = set(states) - {"unknown"}
    if len(known) > 1:
        return "conflict"
    return next(iter(known), "unknown")


def mapped_claims(source, record, **reference):
    provenance = {
        "source": source,
        "sourceState": record.get("state", "available"),
        **{key: value for key, value in reference.items() if value is not None},
    }
    return {
        key: [{**provenance, "state": state}]
        for key, state in record["facts"].items()
    }


def resolve_fact_claims(*claims_by_source):
    """Return evaluator facts and the exact claims used for each state."""
    combined = {}
    for claims in claims_by_source:
        for key, contributions in claims.items():
            combined.setdefault(key, []).extend(contributions)
    resolution = {}
    for key, contributions in sorted(combined.items()):
        contributors = sorted(contributions, key=canonical)
        states = [item["state"] for item in contributors]
        state = resolve_states(states)
        resolution[key] = {
            "state": state,
            "method": "four-valued-consensus-v1",
            "contributors": contributors,
        }
    return {key: result["state"] for key, result in resolution.items()}, resolution
