"""Repeat the public Draft 7 schema experiment on locally obtained GS1 bytes."""
import argparse
from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path

from wse.commerce.epcis import _publisher, _read, SCHEMAS
from wse.commerce.wire import decode
from .fixtures import fixture

HOME = Path(__file__).resolve().parent


def check(raw):
    validator = _publisher(raw)
    digest = sha256(raw).hexdigest()
    labels = decode((HOME / "expectations.json").read_bytes())
    generated = {}
    for name in labels["schemaPositiveDocuments"]:
        data = fixture(name)
        if not validator.is_valid(decode(data)):
            raise ValueError(f"publisher rejection on {name}")
        generated[name] = {"sha256": sha256(data).hexdigest(), "bytes": len(data)}
    controls = {}
    for name in labels["schemaNegativeControls"] + labels["schemaInsufficient"]:
        doc = decode(fixture("receive"))
        event = doc["epcisBody"]["eventList"][0]
        if name == "missing-event-time":
            event.pop("eventTime")
        elif name == "unknown-action":
            event["action"] = "SHIFT"
        elif name == "altered-seal":
            event["ex:seal"] = "SEAL-9"
        elif name == "withheld-middle-unit":
            event["epcList"].pop(317)
        elif name == "other-context":
            doc["@context"][0] = "https://example.com/context"
        else:
            raise ValueError("unknown control")
        controls[name] = validator.is_valid(doc)
        if controls[name] != (name in labels["schemaInsufficient"]):
            raise ValueError(f"unexpected Draft 7 behavior for {name}")
    return {"release": SCHEMAS[digest], "schemaSha256": digest,
            "positiveDocuments": generated, "controlAccepted": controls}


def run(schemas):
    return {
        "method": "GS1 structural JSON Schema Draft 7, no optional format checks or SHACL. "
                  "The adapter independently checks restricted URI and timestamp forms.",
        "jsonschema": version("jsonschema"),
        "tests": [check(_read(path)) for path in schemas],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schema", nargs="+", type=Path)
    print(json.dumps(run(parser.parse_args().schema), indent=2, sort_keys=True))
