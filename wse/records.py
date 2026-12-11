"""Canonical serialization and shared versioned record validation."""

import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "schemas/records-v1.json").read_text())


def load(path):
    return json.loads(Path(path).read_text())


def canonical(record):
    return json.dumps(
        record, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate(record_type, record):
    validator = Draft202012Validator(
        {"$ref": f"#/$defs/{record_type}", "$defs": SCHEMA["$defs"]},
        format_checker=FormatChecker(),
    )
    validator.validate(record)


def index_unique(records, label):
    result = {}
    for record in records:
        if record["id"] in result:
            raise ValueError(f"Duplicate {label} identity {record['id']}")
        result[record["id"]] = record
    return result
