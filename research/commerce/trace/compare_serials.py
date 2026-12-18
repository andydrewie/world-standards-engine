"""Replicate the finite inventory experiment specified in comparison.md."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from wse.commerce.epcis import _units
from wse.commerce.evidence import custody
from wse.commerce.examples import example
from wse.commerce.wire import decode
from .fixtures import fixture


def compare():
    plan = Path(__file__).with_name("comparison.md")
    expected = {f"https://epcis.example.com/obj/AC-8~LOT-08~{i}" for i in range(30101, 30901)}
    intact = decode(fixture("receive"))["epcisBody"]["eventList"][0]["epcList"]
    if sorted(intact) != sorted(expected):
        raise ValueError("fixture no longer exercises the specified range")
    packet = example("export")
    results = {}
    for field in ("deletion", "duplicate", "rotation"):
        attempts = {"endpoints": Counter(), "checklist": Counter(), "adapterAndChain": Counter()}
        for i in range(800):
            data = list(intact)
            if field == "deletion":
                del data[i]
            elif field == "duplicate":
                data[i] = intact[(i + 1) % 800]
            else:
                data = data[i:] + data[:i]
            numbers = [int(item.rsplit("~", 1)[1]) for item in data]
            end_match = min(numbers) == 30101 and max(numbers) == 30900
            attempts["endpoints"]["supported" if end_match else "conflict"] += 1
            members = set(data)
            if len(data) != len(members):
                attempts["checklist"]["invalid"] += 1
            else:
                attempts["checklist"]["supported" if members == expected else "conflict"] += 1
            try:
                fields = _units(data)
            except ValueError as exc:
                if str(exc) != "repeated stock serial":
                    raise
                attempts["adapterAndChain"]["invalid"] += 1
            else:
                packet["custody"]["events"][-1].update(fields)
                attempts["adapterAndChain"][custody(packet)[0]["state"]] += 1
        results[field] = attempts
    return {"planSha256": sha256(plan.read_bytes()).hexdigest(), "counts": results}


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2, sort_keys=True))
