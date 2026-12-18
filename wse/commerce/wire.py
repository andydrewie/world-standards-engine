"""Bounded JSON subset for economic and evidential records. No floating point inputs."""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from datetime import date

PROTOCOL = "wse.commerce/1"
POLICY = "merchant/2"
MAX_BYTES = 2_000_000
MAX_INTEGER = (1 << 53) - 1
ACTIONS = ("export", "advance", "reserve", "factor", "inventory", "po", "credit", "guarantee", "acquire")
FUNDED = ("advance", "reserve", "factor", "inventory", "po", "acquire")
INSTRUMENTS = ("credit", "guarantee")
ROLES = ("buyer", "seller", "payer", "beneficiary", "consignee", "owner", "operator", "endUser",
         "controller", "financier")
STATES = ("supported", "open", "block", "conflict", "outside")
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,95}")
KINDS = ("fact", "declaration", "estimate", "assumption", "forecast", "interpretation", "decision")


def need(test, message):
    if not test:
        raise ValueError(message)


def _object(pairs):
    out = {}
    for key, value in pairs:
        need(key not in out, "duplicate member in JSON input")
        out[key] = value
    return out


def _bad_number(_):
    raise ValueError("use integer minor units, basis points or an exact fraction")


def clean(value, depth=0):
    need(depth <= 24, "record nesting exceeds limit")
    if type(value) is dict:
        need(len(value) <= 512, "object too large")
        for key, field in value.items():
            need(type(key) is str and key not in {"__proto__", "prototype", "constructor"},
                 "invalid object key")
            clean(key, depth + 1)
            clean(field, depth + 1)
    elif type(value) is list:
        need(len(value) <= 2048, "array too large")
        for field in value:
            clean(field, depth + 1)
    elif type(value) is str:
        need(len(value) <= 8192 and unicodedata.is_normalized("NFC", value) and
             not any(unicodedata.category(c) in {"Cs", "Cf", "Cc"} for c in value),
             "use printable NFC text")
    elif type(value) is int:
        need(abs(value) <= MAX_INTEGER, "integer outside exact interoperable range")
    else:
        need(value is None or type(value) is bool, "unsupported scalar")
    return value


def decode(raw):
    if type(raw) is str:
        raw = raw.encode("utf-8")
    need(type(raw) is bytes and len(raw) <= MAX_BYTES, "packet larger than two million bytes")
    try:
        value = json.loads(raw.decode("utf-8"), parse_float=_bad_number, parse_constant=_bad_number,
                           object_pairs_hook=_object)
    except (UnicodeError, RecursionError, json.JSONDecodeError):
        raise ValueError("invalid UTF-8 JSON record") from None
    return clean(value)


def canonical(obj):
    """UTF-8, Python Unicode scalar key order, compact, no escapes for non-ASCII."""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def sha(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def day(value, field="date"):
    try:
        need(type(value) is str and date.fromisoformat(value).isoformat() == value,
             "invalid date")
    except ValueError:
        raise ValueError(f"{field} requires an ISO calendar date") from None
    return value


def get(obj, path):
    for key in path.split("."):
        if not isinstance(obj, dict) or key not in obj:
            return None
        obj = obj[key]
    return obj


def exact(obj, keys, where):
    need(type(obj) is dict and set(keys) == obj.keys(), f"wrong fields in {where}")


def token(value, field):
    need(type(value) is str and ID.fullmatch(value), f"invalid {field}")
    return value


def integer(value, field, lower=0, upper=10**12):
    need(type(value) is int and lower <= value <= upper, f"out-of-range integer for {field}")
    return value


def unique(rows, name, cap, index="id"):
    need(type(rows) is list and len(rows) <= cap, f"invalid {name} collection")
    seen = {}
    for item in rows:
        need(type(item) is dict and index in item, f"invalid {name} entry")
        key = token(item[index], name)
        need(key not in seen, f"duplicate {name} identity")
        seen[key] = item
    return seen
