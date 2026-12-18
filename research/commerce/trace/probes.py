"""Five independent synthetic custody stress cases, outside the release benchmark.

Run from the root with python -m research.commerce.trace.probes.  This script
constructs adverse examples. It is never called by the native importer.
"""
from hashlib import sha256
from pathlib import Path
import json

from wse.commerce import evaluate
from wse.commerce.examples import example, document, observation
from wse.commerce.wire import sha


def stress(name):
    packet = example("export")
    events = packet["custody"]["events"]
    if name == "restricted-event":
        events.append({**events[-1], "id": "adverse", "seal": "BROKEN", "access": "private"})
    elif name == "restricted-verification":
        packet["evidence"].append({**observation(packet, "custody"), "id": "adverse",
                                   "value": False, "access": "private"})
    elif name == "pre-observation":
        for record in packet["evidence"]:
            if record["link"] == "custody":
                record["recordedOn"] = "2026-11-01"
    elif name == "ambiguous-order":
        events[1]["observedOn"] = events[0]["observedOn"]
        document(packet, ["custody"])  # Simulate both reviewers overlooking a tie
    elif name == "unobserved-move":
        events[1]["site"] = "other-than-fab"
        document(packet, ["custody"])  # Simulate both reviewers overlooking the gap
    else:
        raise ValueError("unknown synthetic probe")
    return packet


PROBES = ("restricted-event", "restricted-verification", "pre-observation",
          "ambiguous-order", "unobserved-move")


def replay():
    results = {}
    for name in PROBES:
        packet = stress(name)
        out = evaluate(packet)
        results[name] = {
            "inputSha256": sha(packet), "resultDigest": out["digest"],
            "handoff": out["handoff"], "permissions": out["permissions"],
            "checks": {r["id"]: [r["state"], r["reason"]] for r in out["checks"]
                       if r["id"] in ("custody", "custody-chain")},
        }
    binary = Path(__file__).resolve().parents[3] / ".lake/build/bin/wse-commerce"
    return {"binarySha256": sha256(binary.read_bytes()).hexdigest(), "results": results}


if __name__ == "__main__":
    print(json.dumps(replay(), sort_keys=True, indent=2))
