"""Negative control for FY2025. Generate conditional revenue assignments, never shipment data.

Rows are initial billing categories US, Taiwan, China incl. HK, Singapore, Other.
Columns are customer HQ categories US, Taiwan, China incl. HK, Other. For scoring,
collapse the last two rows to the common residual category. All entries USD millions.
"""
from hashlib import sha256
import json

from geography import compare, require
from verify import HERE, catalog, load


def period(result, s):
    u, t, c, residual = result["billingUSDm"]
    o = residual - s
    a, b, d, r = result["headquartersUSDm"]
    early = max(0, s + d - result["worldUSDm"])
    late = min(s, d)
    # L and H are endpoints *if* the four-category minimum is imposed as an equality.
    low, high = d - c - o, d - c
    require(early == 0 <= max(low, 0) < low + r < high < late <= s, "unexpected example shape")
    need_u, need_t = a - u, b - t
    minimum = result["minimumUSDm"]
    require(minimum == need_u + need_t + high, "unexpected supply pattern")
    examples = {}
    for x in range(early, late + 1):
        # This is an existence proof. It does not estimate actual pairings.
        us_to_c = max(low - x, 0)
        o_to_r = min(r, max(0, x - low))
        o_to_c = min(o, max(0, high - x))
        o_to_u = o - o_to_c - o_to_r
        c_out = max(x - high, 0)
        c_to_u = min(c_out, need_u - o_to_u)
        c_to_t = c_out - c_to_u
        matrix = [
            [u - us_to_c, 0, us_to_c, 0],
            [0, t, 0, 0],
            [c_to_u, c_to_t, c - c_out, 0],
            [need_u + us_to_c - o_to_u - c_to_u, need_t - c_to_t, x, r - o_to_r],
            [o_to_u, 0, o_to_c, o_to_r],
        ]
        require(min(map(min, matrix)) >= 0, "negative entry")
        require(list(map(sum, matrix)) == [u, t, c, s, o], "billing changed")
        require(list(map(sum, zip(*matrix, strict=True))) == [a, b, d, r], "HQ changed")
        moves = sum(z for i, row in enumerate(matrix) for j, z in enumerate(row)
                    if min(i, 3) != j)
        require(moves == minimum + max(low - x, x - high, 0), "lower bound unattained")
        if x in (early, max(low, 0), high, late):
            examples[x] = {"changedUSDm": moves, "witnessUSDm": matrix}
    return {
        "available": result["available"],
        "billing": ["US", "TW", "CNHK", "SG", "Other"],
        "headquarters": ["US", "TW", "CNHK", "Other"],
        "unconstrainedSGandCNHKUSDm": [early, late],
        "imposingMinimumSGandCNHKUSDm": [max(low, 0), high],
        "checkedIntegerValues": late - early + 1,
        "examples": examples,
    }


def solve():
    audit = load(HERE / "verified.json")
    for name in ("tables.json", "sources.json"):
        require(sha256((HERE / name).read_bytes()).hexdigest() == audit["files"][name],
                "original presentation inputs changed")
    tables = load(HERE / "tables.json")
    docs = catalog(load(HERE / "sources.json"))
    results = compare(tables, docs)
    require(results == audit["comparisons"], "updated comparisons needed")
    sg = {key: tables[key]["USDm"]["SG"] for key in ("K25", "Q252", "Q253")}
    windows = {
        "FY25": sg["K25"][0],
        "25H1": sg["Q252"][2],
        "25Q3": sg["Q253"][0],
        "25Q4": sg["K25"][0] - sg["Q253"][2],
    }
    parts = ["25H1", "25Q3", "25Q4"]
    require(sum(windows[k] for k in parts) == windows["FY25"], "inconsistent SG split")
    for key in ("billingUSDm", "headquartersUSDm"):
        v = [sum(col) for col in zip(*(results[k][key] for k in parts), strict=True)]
        require(v == results["FY25"][key], "inconsistent FY25 split")
    require(sum(results[k]["minimumUSDm"] for k in parts) == results["FY25"]["minimumUSDm"],
            "subperiod lower bounds differ from FY25")
    proofs = {k: period(results[k], amount) for k, amount in windows.items()}
    # Sum of integer intervals is the entire interval between the sums of their endpoints.
    combined = {}
    for label in ("unconstrainedSGandCNHKUSDm", "imposingMinimumSGandCNHKUSDm"):
        combined[label] = [sum(proofs[k][label][i] for k in parts) for i in (0, 1)]
    combined["changedWhenZeroUSDm"] = sum(proofs[k]["examples"][0]["changedUSDm"] for k in parts)
    return {
        "purpose": "Counterexamples under FY2025 nominal revenue marginals only",
        "available": results["FY25"]["available"],
        "combinedH1Q3Q4": combined,
        "checkedIntegerValues": sum(p["checkedIntegerValues"] for p in proofs.values()),
        "periods": proofs,
    }


if __name__ == "__main__":
    print(json.dumps(solve(), indent=2))
