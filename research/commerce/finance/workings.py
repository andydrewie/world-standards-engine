"""Closed synthetic finance examples for independent arithmetic review, never an evaluator."""

from decimal import Decimal as D, ROUND_HALF_UP


def cents(value):
    return value.quantize(D("0.01"), rounding=ROUND_HALF_UP)


def examples():
    """Inputs are invented. Amounts in USD except where specified. No live quotes."""
    def check(condition, name):
        if not condition:
            raise ValueError("worked example mismatch " + name)

    # Existing treasury scenario, all amounts here in integer US cents.
    cash, committed, ordinary, extra, floor = 15_000_000, 4_000_000, 2_500_000, 2_000_000, 3_000_000
    capacity = cash - committed - ordinary - extra - floor
    check(capacity == 3_500_000 and cash - 4_000_000 - committed - ordinary - extra == 2_500_000, "liquidity")
    check(cash - capacity - committed - ordinary - extra == floor, "inclusive boundary")
    check(cash - (capacity + 1) - committed - ordinary - extra == floor - 1, "cent")
    original = cash - committed - ordinary - floor
    prior, limit = 6_000_000, 10_000_000
    check(original == 5_500_000 and prior + 4_000_000 == limit, "original and gross limits")
    reserve_rows = []
    for advance, shock, days in ((4_000_000, 0, 10), (4_000_000, extra, 10), (capacity + 1, extra, 10),
                                 (capacity, extra, 10), (capacity, extra, 11)):
        now = cash - advance
        later = now - committed - ordinary - shock
        reserve_rows.append((now, later, prior + advance, max(0, days - 8)))
    check(reserve_rows == [
        (11_000_000, 4_500_000, 10_000_000, 2),
        (11_000_000, 2_500_000, 10_000_000, 2),
        (11_499_999, 2_999_999, 9_500_001, 2),
        (11_500_000, 3_000_000, 9_500_000, 2),
        (11_500_000, 3_000_000, 9_500_000, 3),
    ], "advance, remaining cash and gross exposure")
    uncovered = [max(0, days - 8) for days in (10, 11)]
    check(uncovered == [2, 3], "supplier days")

    # One confirmed invoice, comparing unrelated funding structures, never additive.
    face, period = 100_000, 45
    discount = D("0.06") * face * period / 360
    fee = 150
    proceeds = face - discount - fee
    annual_simple = (face - proceeds) / proceeds * 360 / period
    buyer_early = D("0.99") * face
    carry = buyer_early * D("0.05") * period / 360
    check((discount, proceeds, face - buyer_early - carry) == (750, 99_100, D("381.25")), "funding")
    eligible = face - (10_000 + 10_000 - 4_000)  # overlapping disputes and credits
    headroom = eligible * D(".8") - 2_500 - 50_000
    check((eligible, headroom) == (84_000, 14_700), "overlap")

    # A separate hypothetical facility. Conditional stress, positive exposure only.
    # Each state gives weight, conditional PD, fraction drawn of unused line, disposal,
    # realization costs and strictly prior claims. Recovery at t=2 on default at t=1.
    cases = [
        (D(".75"), D(".02"), D(".25"), 65_000, 3_000, 12_000),
        (D(".25"), D(".08"), D(".75"), 48_000, 8_000, 25_000),
    ]
    check(sum(row[0] for row in cases) == 1, "state weights")
    el = pv = no_credit = avg_pd = avg_ead = avg_lgd = D(0)
    claims = []
    for weight, pd, draw, sale, costs, prior in cases:
        ead = 50_000 + 40_000 * draw
        recovery = min(ead, max(0, sale - costs - prior))
        lgd = (ead - recovery) / ead
        claims.append((ead, recovery))
        el += weight * pd * (ead - recovery)
        pv += weight * pd * (ead / D("1.05") - recovery / D("1.05") ** 2)
        no_credit += weight * pd * ead
        avg_pd += weight * pd
        avg_ead += weight * ead
        avg_lgd += weight * lgd
    check(claims == [(60_000, 50_000), (80_000, 15_000)], "priority waterfall")
    check((el, cents(pv), no_credit) == (1_450, D("1428.57"), 2_500), "weighted shortfalls")
    wrong = cents(avg_pd * avg_ead * avg_lgd)
    check(wrong == D("746.48"), "dependence counterexample")

    # Average balance examples with credit purchases as the payable denominator.
    def cycle(inventory, receivables, payables, cogs, sales, purchases):
        days = 360 * (D(inventory) / cogs + D(receivables) / sales - D(payables) / purchases)
        return cents(days), inventory + receivables - payables

    regular = cycle(180_000, 200_000, 120_000, 1_080_000, 1_800_000, 1_440_000)
    constrained = cycle(225_000, 196_000, 90_000, 900_000, 1_260_000, 1_080_000)
    check((regular, constrained) == ((70, 260_000), (116, 331_000)), "working capital")
    shocks = {
        "funding": D(1_000_000) * (100 + 200) / 10_000 * 90 / 360,
        "euro": D(200_000) * (D("1.18") - D("1.10")),
        "material": 5_000 * (46 - 40),
        "power": D(400_000) * (11 - 8) / 100,
        "lostContribution": 400_000 * D(".2") * D(".3"),
    }
    check(list(shocks.values()) == [7_500, 16_000, 30_000, 12_000, 24_000], "sensitivities")
    order_margin = 120_000 - 75_000 - 20_000
    permitted_exit = 8_000 - 2_000 - 20_000
    check((order_margin, permitted_exit) == (25_000, -14_000), "order impact")

    # Strategic alternatives. Debt refinance and equity cheque are separate uses.
    equity = 1_500_000 - 450_000 + 100_000
    at_close = equity + 450_000 + 150_000 + 100_000
    factor = sum(D(1) / D("1.1") ** year for year in range(1, 5))
    purchase = cents(500_000 * factor - at_close)
    reservation = cents(240_000 * factor - 600_000)
    check((equity, at_close) == (1_150_000, 1_850_000), "sources and uses")
    check((purchase, reservation) == (D("-265067.28"), D("160767.71")), "alternatives")
    terminal_parity = cents(((at_close - 600_000) - (500_000 - 240_000) * factor) * D("1.1") ** 4)
    check(terminal_parity == 623_465, "terminal amount needed for parity")
    site = sum(n * n for n in (40, 35, 25))
    group = sum(n * n for n in (75, 25))
    check((site, group) == (3_450, 6_250), "concentration")

    return {
        "advanceRowsImmediateStressedGrossCentsAndUncoveredDays": reserve_rows,
        "reserveCapacityCents": capacity, "daysUncovered": uncovered,
        "earlyProceedsUSD": cents(proceeds), "annualSimplePct": cents(100 * annual_simple),
        "ownFundingBenefitUSD": cents(face - buyer_early - carry),
        "headroomUSD": cents(headroom), "claimAndRecoveryUSD": claims,
        "weightedLossUSD": cents(el), "discountedShortfallUSD": cents(pv),
        "noRecoveryCreditUSD": cents(no_credit), "invalidProductOfAveragesUSD": wrong,
        "cycleDaysAndNetWorkingCapitalUSD": (regular, constrained), "isolatedShocksUSD": shocks,
        "orderMarginAndLawfulExitUSD": (order_margin, permitted_exit),
        "purchaseAndReservationNPVUSD": (purchase, reservation),
        "incrementalTerminalParityUSD": terminal_parity,
        "siteAndGroupConcentrationPoints": (site, group),
    }
