"""Two further cases discovered after the first five were repaired."""
import json

from wse.commerce import evaluate
from wse.commerce.examples import example, observation
from wse.commerce.wire import sha


def rerun():
    seal = example("export")
    seal["custody"]["events"][1]["seal"] = None
    seal["custody"]["events"][2]["seal"] = "SEAL-0"
    correction = example("export")
    original = observation(correction, "custody")
    original.update(value=False, recordedOn="2026-11-01")
    correction["evidence"].extend([
        {**original, "id": "early", "value": True, "recordedOn": "2026-11-12",
         "supersedes": [original["id"]]},
        {**original, "id": "later", "value": True, "recordedOn": "2026-11-15"},
    ])
    report = {}
    for name, packet in (("missing-middle-seal", seal), ("premature-replacement", correction)):
        out = evaluate(packet)
        report[name] = {
            "inputSha256": sha(packet), "resultDigest": out["digest"],
            "engineSha256": out["reproducibility"]["implementationSha256"],
            "handoff": out["handoff"], "permissions": out["permissions"],
            "checks": {r["id"]: [r["state"], r["reason"]] for r in out["checks"]
                       if r["id"] in ("custody", "custody-chain")},
        }
    return report


if __name__ == "__main__":
    print(json.dumps(rerun(), sort_keys=True, indent=2))
