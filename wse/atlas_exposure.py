"""Compare declared gross exposure with one buyer limit in the same minor units."""

import re


_FIELDS = ("currency", "advanceMinor", "existingMinor", "limitMinor",
           "claimedGuaranteeMinor", "guaranteeRef")


def validate_exposure(data):
    """Reject mixed units, implied offsets, and missing or ambiguous amounts."""
    if not isinstance(data, dict) or data.keys() != set(_FIELDS):
        raise ValueError(f"Expected only exposure fields {list(_FIELDS)}")
    if not isinstance(data["currency"], str) or not re.fullmatch(r"[A-Z]{3}", data["currency"]):
        raise ValueError("Exposure currency must be three uppercase letters")
    for key in ("advanceMinor", "existingMinor", "limitMinor", "claimedGuaranteeMinor"):
        amount = data[key]
        if amount is None and key in ("existingMinor", "limitMinor"):
            continue
        if type(amount) is not int or amount < 0:
            raise ValueError(f"{key} must be a nonnegative integer in minor units")
    ref = data["guaranteeRef"]
    if data["claimedGuaranteeMinor"] > 0:
        if not isinstance(ref, str) or not ref or ref != ref.strip() or not ref.isprintable():
            raise ValueError("Supply a guaranteeRef for the claimed guarantee")
    elif ref is not None:
        raise ValueError("guaranteeRef must be null when no guarantee is claimed")


def exposure_summary(data):
    """A guarantee claim cannot reduce gross exposure or establish recoverability."""
    validate_exposure(data)
    advance = data["advanceMinor"]
    existing = data["existingMinor"]
    limit = data["limitMinor"]
    gross = None if existing is None else existing + advance
    lower = advance if gross is None else gross
    # Unknown exposure cannot support a within-limit finding, even at equality.
    status = "unknown"
    if limit is not None:
        if lower > limit:
            status = "exceeded"
        elif gross is not None:
            status = "within"
    return {
        **{field: data[field] for field in _FIELDS},
        "grossMinor": gross,
        "lowerBoundMinor": lower,
        "limitStatus": status,
        "minimumExcessMinor": None if limit is None else max(0, lower - limit),
        "guaranteeCreditedMinor": 0,
    }
