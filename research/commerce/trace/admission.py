"""Can adding a withheld record hide an existing physical disagreement?"""
import json

from wse.commerce import evaluate
from wse.commerce.epcis import Delivery, demonstration, project
from wse.commerce.examples import example
from wse.commerce.wire import sha


def rerun():
    packet = example("export")
    packet["custody"]["current"] = "maker"
    batch = demonstration()
    private = Delivery(b"unknown", "2026-11-20", "private")
    report = {"templateSha256": sha(packet)}
    for name, deliveries in (("without", batch), ("with", batch + [private])):
        parcel = project(packet, deliveries)
        result = evaluate(parcel["packet"])
        report[name] = {
            "adapterSha256": parcel["trace"]["adapterSha256"],
            "engineSha256": result["reproducibility"]["implementationSha256"],
            "requestSha256": result["requestSha256"], "handoff": result["handoff"],
            "permissions": result["permissions"], "resultDigest": result["digest"],
            "current": parcel["packet"]["custody"]["current"],
            "reasons": {r["id"]: r["reason"] for r in result["checks"]
                        if r["id"] in ("custody-chain", "custody")},
        }
    return report


if __name__ == "__main__":
    print(json.dumps(rerun(), sort_keys=True, indent=2))
