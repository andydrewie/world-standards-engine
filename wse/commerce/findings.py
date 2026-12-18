"""A check includes the basis used for a fresh result, including the reasoning version."""
from .wire import STATES, need, sha


def check(key, state, code, owner, why, follow, *, rule, basis, scope=None, refs=(),
          reads=(), question="", zh="", sources=(), basis_kind="interpretation"):
    need(state in STATES, "invalid state")
    return {
        "id": key, "state": state, "reason": code, "rule": rule,
        "owner": owner, "question": question, "zh": zh, "explanation": why, "next": follow,
        "kind": basis_kind, "refs": sorted(set(refs)), "inputs": sorted(set(reads)),
        "sources": sorted(set(sources)),
        "scopeSha256": sha(scope if scope is not None else [key, rule]),
        "basisSha256": sha([rule, basis]),
    }
