"""Independent numerical controls on fictional inputs. Uses only the Python standard library."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP, localcontext
from hashlib import sha256
from itertools import product
import json
from random import Random

SEED = 4178
QUANTITIES = (
    "purchaseCommitmentMinor", "stockCostMinor", "floatingMinor", "foreignMinor",
    "undrawnMinor", "downtimeDayMinor", "replaceMinor", "energyMinor",
)
RATES = (
    "projectBps", "alternativeBps", "fxMoveBps", "commodityMoveBps",
    "energyMoveBps", "carryBps", "rateMoveBps",
)
FRACTIONS = ("cancelBps", "resaleBps", "drawBps", "pdBps", "lgdBps")
BASE = dict(
    days=365, avgAR=2_000_000, avgStock=3_000_000, avgAP=1_000_000,
    sales=36_500_000, costSales=21_900_000, purchases=18_250_000,
    valuationDays=365, creditBasis="illustration", benchmarkBps=450, yieldBps=670,
)
GRID = tuple(product(range(11), repeat=2))


def cents(value):
    """Round the requested result once. None keeps its missing-input meaning."""
    return None if value is None else int(value.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def decimal_controls(metrics, amount, gross, interruption):
    """Separate economic cash flows in decimal cents, with one display rounding per result."""
    def rate(key):
        return Decimal(metrics[key]).scaleb(-4)

    with localcontext() as context:
        context.prec = 60
        years = Decimal(metrics["valuationDays"]) / 365
        loss_eligible = metrics["creditBasis"] == "illustration" and metrics["valuationDays"] == 365
        exposure = gross + metrics["undrawnMinor"] * rate("drawBps")
        severity = rate("pdBps") * rate("lgdBps")
        # Value the alternative and the excess return from the rate difference.
        excess_rate = rate("projectBps") - rate("alternativeBps")
        purchase = Decimal(metrics["foreignMinor"])
        converted = purchase + purchase * rate("fxMoveBps")
        repriced = converted + converted * rate("commodityMoveBps")
        # Apply the recovery fraction and complementary impairment fraction separately.
        stock = Decimal(metrics["stockCostMinor"])
        commitment = Decimal(metrics["purchaseCommitmentMinor"])
        impaired = stock * (1 - rate("resaleBps"))
        fee = commitment * rate("cancelBps")
        financing = stock * rate("carryBps") * metrics["carryDays"] / 365
        cash_cost = max(financing, Decimal(0))
        impact = interruption * metrics["downtimeDayMinor"] + metrics["replaceMinor"]
        return {
            "creditBasis": "illustration" if loss_eligible else "unavailable",
            "workingCapitalMinor": 4_000_000,
            "daysSalesOutstanding": 20 if metrics["sales"] else None,
            "daysInventory": 50,
            "daysPayable": 20,
            "cashConversionDays": 50 if metrics["sales"] else None,
            "eadMinor": cents(exposure) if loss_eligible else None,
            "eadExact": str(exposure) if loss_eligible else None,
            "expectedLossMinor": cents(exposure * severity) if loss_eligible else None,
            "expectedLossExact": str(exposure * severity) if loss_eligible else None,
            "incrementalLossMinor": cents(amount * severity) if loss_eligible else None,
            "incrementalBeforeRiskMinor": cents(amount * excess_rate * years),
            "afterIllustrativeLossMinor": cents(amount * (excess_rate - severity)) if loss_eligible else None,
            "opportunityCostMinor": cents(amount * rate("alternativeBps") * years),
            "assumedProjectBenefitMinor": cents(amount * rate("projectBps") * years),
            "interruptionWithReplacementMinor": str(impact) if impact >= 2**53 else impact,
            "spreadBps": metrics["yieldBps"] - metrics["benchmarkBps"],
            "fxAndCommodityDeltaMinor": cents(repriced - purchase),
            "floatingCostDeltaMinor": cents(metrics["floatingMinor"] * rate("rateMoveBps") * years),
            "energyDeltaMinor": cents(metrics["energyMinor"] * rate("energyMoveBps")),
            "assumedAlternativeProceedsMinor": cents(stock * rate("resaleBps")),
            "strandedStockMinor": cents(impaired),
            "carryMinor": cents(financing),
            "negotiatedExitCostMinor": cents(fee),
            "exitWithCarryMinor": cents(impaired + fee + financing),
            "grossCashIfPerformanceRequiredMinor": cents(commitment + cash_cost),
            "exitCashMinor": cents(fee + cash_cost),
        }


def draw_controls(facts):
    """Exhaust both simultaneous draws, including zero. The known gross bound never exceeds 10."""
    outcomes = []
    for first, second in GRID:
        if first + second > facts["gross"]:
            continue
        if first + second > facts["cashBest"]:
            continue
        if first > facts["firstBest"] or second > facts["secondBest"]:
            continue
        if facts["relation"] == "shared" and first + second > facts["poolBest"]:
            continue
        outcomes.append((first, second))
    # Only the four ceilings may be masked in this generator. Gross is always given.
    required = ["cash", "first", "second"]
    if facts["relation"] == "shared":
        required.append("pool")
    incomplete = facts["relation"] == "unknown" or any(facts[k] is None for k in required)
    pair = facts["warehouse"], facts["production"]
    passed = pair in outcomes
    feasible_total = max(sum(x) for x in outcomes)
    other = max((y for x, y in outcomes if x == pair[0]), default=None)
    return {
        "total": sum(pair), "optimisticMinor": feasible_total,
        "maximum": None if incomplete else feasible_total,
        "otherAfterWarehouse": None if incomplete else other,
        "state": "block" if not passed else "open" if incomplete else "supported",
    }


def money_row(label, metrics, amount, gross, downtime):
    inputs = dict(metrics=metrics, request=amount, gross=gross, uncoveredDays=downtime)
    return dict(id=label, inputs=inputs, expected=decimal_controls(metrics, amount, gross, downtime))


def draws_row(label, facts):
    return dict(id=label, inputs=facts, expected=draw_controls(facts))


def generate():
    """Preserve the original two 1,000-case runs in the same order, then add fixed controls."""
    rng = Random(SEED)
    for j in range(1000):
        metrics = BASE.copy()
        for field in QUANTITIES:
            metrics[field] = rng.randint(0, 10**9)
        for field in RATES:
            metrics[field] = rng.randint(-10_000, 50_000)
        for field in FRACTIONS:
            metrics[field] = rng.randint(0, 10_000)
        metrics["carryDays"] = rng.randint(0, 36_500)
        amount = rng.randint(1, 10**8)
        gross = amount + rng.randint(0, 10**8)
        yield money_row(f"stress-{j:04d}", metrics, amount, gross, rng.randint(0, 3650))

    for j in range(1000):
        facts = {k: rng.randint(0, 10) for k in (
            "warehouse", "production", "cash", "gross", "first", "second", "pool")}
        if rng.randint(0, 1):
            facts.update(pool=None, relation="independent")
        else:
            facts.update(relation="shared")
        for k in ("cash", "first", "second", "pool"):
            facts[k + "Best"] = facts[k]
        yield draws_row(f"pair-{j:04d}", facts)

    # All 16 missingness patterns, with exactly affordable draws and one-cent breaches.
    for mask, warehouse, production in product(range(16), (3, 4), (3, 4)):
        facts = dict(warehouse=warehouse, production=production, gross=8, relation="shared")
        for i, (key, limit) in enumerate(zip(("cash", "first", "second", "pool"), (7, 4, 4, 7))):
            facts[key+"Best"] = limit
            facts[key] = None if mask & (1 << i) else limit
        yield draws_row(f"masked-{mask:02d}-{warehouse}-{production}", facts)
    for a in (0, 3, 4, 5):
        facts = dict(warehouse=a, production=4, gross=7, relation="unknown", pool=None, poolBest=None,
                     cash=9, cashBest=9, first=4, firstBest=4, second=4, secondBest=4)
        yield draws_row(f"unknown-{a}", facts)

    m = {**BASE, **dict.fromkeys(QUANTITIES + RATES + FRACTIONS, 0), "carryDays": 365}
    probes = [
        ("flat", 3_499_903, 2, dict(projectBps=665, alternativeBps=500, pdBps=300, lgdBps=5500)),
        ("tie", 1, 0, dict(projectBps=5000, alternativeBps=-5000, stockCostMinor=1, resaleBps=5000,
                           purchaseCommitmentMinor=1, cancelBps=5000)),
        ("signed", 1, 0, dict(stockCostMinor=22_000_000, purchaseCommitmentMinor=100_000,
                              carryBps=-500, cancelBps=2500, resaleBps=4000)),
        ("missing-credit", 35_000, 1, dict(creditBasis="unavailable", sales=0)),
        ("short", 35_000, 1, dict(valuationDays=364, projectBps=172, alternativeBps=244)),
        ("large", 3_500_000, 10_000, dict(downtimeDayMinor=999_999_999_999, replaceMinor=70_000)),
    ]
    for name, amount, days, changes in probes:
        yield money_row("probe-" + name, {**m, **changes}, amount, amount + 6_000_000, days)


def inventory(rows):
    digest = sha256()
    counts = Counter()
    dispositions = Counter()
    checked = 0
    for row in rows:
        digest.update(json.dumps(row, allow_nan=False, separators=(",", ":"), sort_keys=True).encode("ascii"))
        digest.update(b"\n")
        counts[row["id"].split("-")[0]] += 1
        if "state" in row["expected"]:
            dispositions[row["expected"]["state"]] += 1
        checked += len(row["expected"])
    return dict(seed=SEED, cases=dict(counts), scalarOrRatioComparisons=checked,
                expectedAllocationStates=dict(dispositions), enumeratedPairs=len(GRID)*sum(dispositions.values()),
                controlsSha256=digest.hexdigest())


if __name__ == "__main__":
    print(json.dumps(inventory(generate()), indent=2, sort_keys=True))
