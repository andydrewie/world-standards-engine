"""Generate the synthetic EPCIS JSON documents, without reading WSE assessments."""
import argparse
from copy import deepcopy
import json
import sys


DOMAIN = "https://epcis.example.com/"
CONTEXT = ["https://ref.gs1.org/standards/epcis/2.0.0/epcis-context.jsonld", {"ex": DOMAIN + "vocab/"}]
# UUIDv4 identifiers minted once for these fictional observations. A correction
# has a fresh UUID. Its linked error declaration must repeat the one being corrected.
IDS = (
    "urn:uuid:8979e5cf-80d7-4952-b709-87544f20236b",
    "urn:uuid:87d8bd15-ab98-47e5-bc13-7c2d13af2c8d",
    "urn:uuid:3ae5189e-7b70-463d-bf1c-f05808a5102d",
    "urn:uuid:b4eed669-c6b7-4467-b770-945930fa4f84",
)
NAMES = ("commission", "dispatch", "receive", "correct", "withdraw", "alter", "declare")


def _event(index):
    day = ("2026-11-10", "2026-11-11", "2026-11-13")[index]
    observation = {
        "type": "ObjectEvent", "eventID": IDS[index],
        "eventTime": day + "T15:30:00Z", "eventTimeZoneOffset": "-05:00",
        "recordTime": day + "T15:45:00Z",
        "action": "ADD" if index == 0 else "OBSERVE",
        "bizStep": ("commissioning", "shipping", "receiving")[index],
        "readPoint": {"id": DOMAIN + "loc/" + ("DEPOT-4" if index == 2 else "FAB-1")},
        "ex:seal": "SEAL-8", "ex:basis": "reported-scan",
        "epcList": [DOMAIN + "obj/AC-8~LOT-08~" + str(n) for n in range(30101, 30901)],
    }
    if index == 0:
        observation["ex:holder"] = DOMAIN + "sd/maker"
    else:
        observation["sourceList"] = [{"type": "possessing_party", "source": DOMAIN + "sd/maker"}]
        observation["destinationList"] = [{"type": "possessing_party", "destination": DOMAIN + "sd/depot"}]
    return observation


def fixture(name):
    """Return the exact bytes delivered to the local reviewer in this example."""
    if name not in NAMES:
        raise ValueError("unknown fixture")
    index = min(NAMES.index(name), 2)
    event = _event(index)
    events = [event]
    if name in ("correct", "withdraw"):
        original = deepcopy(event)
        event["recordTime"] = "2026-12-11T18:03:00Z"
        declaration = {"declarationTime": "2026-12-11T18:00:00Z", "reason": "did_not_occur"}
        event["errorDeclaration"] = declaration
        if name == "correct":
            declaration.update(reason="incorrect_data", correctiveEventIDs=[IDS[3]])
            original.update(eventID=IDS[3], recordTime="2026-12-11T18:04:00Z")
            original["ex:seal"] = "SEAL-9"
            events.append(original)
    elif name == "alter":
        event["ex:seal"] = "SEAL-9"
    elif name == "declare":
        event["ex:basis"] = "statement"
    doc = {
        "@context": CONTEXT, "type": "EPCISDocument", "schemaVersion": "2.0",
        "creationDate": event["recordTime"][:10] + "T19:00:00Z",
        "sender": DOMAIN + "sd/" + ("depot" if index == 2 else "maker"),
        "epcisBody": {"eventList": events},
    }
    return (json.dumps(doc, indent=2) + "\n").encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", choices=NAMES)
    sys.stdout.buffer.write(fixture(parser.parse_args().document))
