"""Compare the declared transport legs of one shipment. See research/chain/freight.md."""

from decimal import Context, Decimal, Inexact, localcontext
import re

from .review_errors import require


# Fictional boxed electronics. No distance, price or factor is a carrier or issuer record.
EXAMPLE = {
    "massKg": "1000",
    "currency": "USD",
    "basis": "Illustrative well-to-wheel CO2e for transport legs only. No additional aviation multiplier.",
    "current": {
        "days": 24, "cost": "900",
        "legs": [
            {"mode": "road", "km": "150", "intensity": "100"},
            {"mode": "sea", "km": "10000", "intensity": "20"},
            {"mode": "road", "km": "50", "intensity": "100"},
        ],
    },
    "proposal": {
        "days": 4, "cost": "5400",
        "legs": [
            {"mode": "road", "km": "75", "intensity": "100"},
            {"mode": "air", "km": "8000", "intensity": "600"},
            {"mode": "road", "km": "25", "intensity": "100"},
        ],
    },
}

BAD = ("Check the shipment, shared basis and complete route fields.", "請核對貨件、共同比較基準及每段運輸資料。")
NUMBER = ("Use nonnegative decimal strings, at most 16 whole and 6 fractional digits.", "請用非負十進位字串，整數最多 16 位，小數最多 6 位。")


def _number(raw, *, positive=False):
    require(isinstance(raw, str) and re.fullmatch(r"[0-9]{1,16}(?:\.[0-9]{1,6})?", raw), NUMBER)
    value = Decimal(raw)
    require(not positive or value > 0, ("Mass and distance must be positive.", "請填寫大於零的重量和距離。"))
    return value


def _route(route, mass):
    require(isinstance(route, dict) and set(route) == {"days", "cost", "legs"}, BAD)
    require(type(route["days"]) is int and 0 <= route["days"] <= 9_007_199_254_740_991, BAD)
    cost = _number(route["cost"])
    legs = route["legs"]
    require(isinstance(legs, list) and 1 <= len(legs) <= 64, BAD)
    total = Decimal(0)
    for leg in legs:
        require(isinstance(leg, dict) and set(leg) == {"mode", "km", "intensity"}, BAD)
        require(leg["mode"] in ("air", "road", "sea", "rail"), BAD)
        distance = _number(leg["km"], positive=True)
        if leg["intensity"] is None:
            total = None
        else:
            intensity = _number(leg["intensity"])
            if total is not None:
                # Convert shipped kilograms to tonnes, then grams CO2e to kilograms CO2e.
                total += mass * distance * intensity / 1_000_000
    return total, cost


def _plain(value):
    return None if value is None else format(value.normalize(), "f")


def compare(d):
    """Proposal minus current. Days saved use the opposite sign. No rate or itinerary is inferred."""
    require(isinstance(d, dict) and set(d) == {"massKg", "currency", "basis", "current", "proposal"}, BAD)
    require(d["currency"] in ("USD", "TWD"), BAD)
    basis = d["basis"]
    require(isinstance(basis, str) and basis.strip() and basis.isprintable() and len(basis) <= 400, BAD)
    # Three 22-digit coefficients per term, at most 64 terms and exact scaling by 10^-6.
    with localcontext(Context(prec=72, traps=[Inexact])):
        mass = _number(d["massKg"], positive=True)
        current, old_cost = _route(d["current"], mass)
        proposal, new_cost = _route(d["proposal"], mass)
        delta = None if current is None or proposal is None else proposal - current
        return dict(currentKg=_plain(current), proposalKg=_plain(proposal), deltaKg=_plain(delta),
                    deltaCost=_plain(new_cost - old_cost), daysSaved=d["current"]["days"] - d["proposal"]["days"])
