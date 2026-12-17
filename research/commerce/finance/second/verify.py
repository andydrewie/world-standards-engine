"""Replay pinned numerical controls against this checkout. No network, credentials or state."""
from copy import deepcopy
from decimal import Decimal
from hashlib import sha256
import json
from math import gcd
from pathlib import Path
import sys

import oracle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RATIOS = {
    "eadExact", "expectedLossExact", "daysSalesOutstanding", "daysInventory",
    "daysPayable", "cashConversionDays",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def compare(label, expected, observed):
    """Each result must be present. Booleans, strings and integers are distinct on the wire."""
    for key, target in expected.items():
        location = f"{label} {key}"
        require(key in observed, f"{location} missing")
        value = observed[key]
        if key in RATIOS and target is not None:
            require(type(value) is dict and set(value) == {"numerator", "denominator"},
                    f"{location} malformed ratio {value!r}")
            n, d = value["numerator"], value["denominator"]
            require(type(n) is str and type(d) is str and str(int(n)) == n and str(int(d)) == d,
                    f"{location} noncanonical ratio strings {value!r}")
            n, d = int(n), int(d)
            require(d > 0 and gcd(n, d) == 1, f"{location} unreduced ratio {value!r}")
            numerator, denominator = Decimal(target).as_integer_ratio()
            equal = n * denominator == numerator * d
        else:
            equal = type(value) is type(target) and value == target
        require(equal, f"{location} expected {target!r}, received {value!r}")


def check_comparator():
    # These deliberately wrong outputs exercise rejection, outside the scored set.
    examples = [
        ({"cash": 1}, {"cash": 0}),
        ({"cash": 1}, {"cash": True}),
        ({"state": "open"}, {"state": "supported"}),
        ({"maximum": None}, {}),
        ({"expectedLossExact": "0.5"}, {"expectedLossExact": {"numerator": "1", "denominator": "3"}}),
        ({"eadExact": "0.5"}, {"eadExact": {"numerator": "2", "denominator": "4"}}),
    ]
    for target, wrong in examples:
        try:
            compare("negative control", target, wrong)
        except ValueError:
            continue
        raise ValueError(f"comparator accepted {wrong!r} as {target!r}")
    return len(examples)


def source_hashes():
    files = [HERE / name for name in ("verify.py", "oracle.py", "controls.json")]
    files.extend(ROOT / "wse" / "commerce" / name for name in ("economics.py", "facility.py"))
    return {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in files}


def run():
    before = source_hashes()
    rows = list(oracle.generate())
    require(len({row["id"] for row in rows}) == len(rows), "duplicate control identifiers")
    summary = oracle.inventory(rows)
    require(summary == json.loads((HERE / "controls.json").read_text()), "control digest or counts changed")
    negatives = check_comparator()
    sys.path.insert(0, str(ROOT))
    from wse.commerce import economics, facility
    for module in (economics, facility):
        require(Path(module.__file__).resolve().parent == ROOT / "wse" / "commerce",
                f"unexpected target {module.__file__}")
    for row in rows:
        data = deepcopy(row["inputs"])
        if "metrics" in data:
            packet = {"finance": {"metrics": data["metrics"]}, "proposal": {"amountMinor": data["request"]}}
            facts = {"grossMinor": data["gross"], "uncoveredDays": data["uncoveredDays"]}
            observed = {
                **economics._metrics(packet, facts), **economics.stranded(packet),
                "exitCashMinor": economics.exit_cash(packet),
            }
        else:
            observed = facility.allocate(data)
        compare(row["id"], row["expected"], observed)
        require(data == row["inputs"], f'{row["id"]} input mutation')
    require(source_hashes() == before, "control or target files changed during replay")
    return dict(status="pass", python=sys.version.split()[0], wrongOutputsRejected=negatives,
                sourceSha256=before, **summary)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
