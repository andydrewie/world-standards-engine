"""Canonical serialization and shared versioned record validation."""

import hashlib
import json
import math
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON member {key!r}")
        result[key] = value
    return result


def _reject_nonfinite(token):
    raise ValueError(f"Non-finite JSON number {token!r}")


def _finite_float(token):
    value = float(token)
    if not math.isfinite(value):
        _reject_nonfinite(token)
    return value


def decode_json(document):
    """Decode JSON without silently replacing repeated members or non-finite numbers."""
    return json.loads(
        document, object_pairs_hook=_unique_object,
        parse_constant=_reject_nonfinite, parse_float=_finite_float,
    )


def load(path):
    return decode_json(Path(path).read_text(encoding="utf-8"))


SCHEMA = load(ROOT / "schemas/records-v1.json")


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
