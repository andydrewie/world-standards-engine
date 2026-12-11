"""Score the preregistered Article 83(5) accessory benchmark against the Lean executable."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BENCHMARK = ROOT / "engine/cap-benchmark.json"
BENCHMARK_LOCK = ROOT / "engine/cap-benchmark.sha256"
EXECUTABLE = ROOT / ".lake/build/bin/wse-eval"


def main() -> None:
    expected_hash, locked_path = BENCHMARK_LOCK.read_text().split()
    if ROOT / locked_path != BENCHMARK or hashlib.sha256(BENCHMARK.read_bytes()).hexdigest() != expected_hash:
        raise ValueError("cap benchmark lock mismatch")
    benchmark = json.loads(BENCHMARK.read_text())
    for case in benchmark["cases"]:
        inputs = {**benchmark["base"], **case["changes"], "id": case["id"]}
        completed = subprocess.run(
            [str(EXECUTABLE), "--gdpr-cap"], input=json.dumps(inputs),
            capture_output=True, text=True, check=True, cwd=ROOT,
        )
        result = json.loads(completed.stdout)
        if result["status"] != case["status"] or result["category"] != "statutory-cap":
            raise ValueError(f"{case['id']} outcome differs from benchmark: {result}")
        amount = result["amount"]
        if "amount" in case:
            if amount is None or amount["currency"] != "EUR" or amount["unit"] != "euro-cent":
                raise ValueError(f"{case['id']} returned unexpected amount unit: {amount}")
            if [amount["numeratorMinorUnits"], amount["denominator"]] != case["amount"]:
                raise ValueError(f"{case['id']} returned unexpected exact amount: {amount}")
        elif amount is not None or case["reason"] not in result["reasonCodes"]:
            raise ValueError(f"{case['id']} returned an amount or omitted its unresolved issue: {result}")
        print(f"PASS {case['id']}")
    print(f"Cap benchmark passed {len(benchmark['cases'])}/{len(benchmark['cases'])} cases")


if __name__ == "__main__":
    main()
