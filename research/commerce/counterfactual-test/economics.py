"""Illustrative switching thresholds. No issuer values, probabilities or deployment claims."""

from fractions import Fraction


def overlap(total, observed, relevant):
    """Possible intersection of two sets given only their sizes."""
    if not 0 <= observed <= total or not 0 <= relevant <= total:
        raise ValueError('Invalid count')
    return max(0, observed + relevant - total), min(observed, relevant)


def intersection(total, sizes):
    """Sharp bounds without an independence assumption."""
    if not sizes or any(n < 0 or n > total for n in sizes):
        raise ValueError('Invalid margins')
    return max(0, sum(sizes) - (len(sizes) - 1) * total), min(sizes)


def cost(fixed, requests, unit, extra_reviews, review, waiting_days, day):
    """All fictional costs are incremental to the specified alternative."""
    return fixed + requests * unit + extra_reviews * review + waiting_days * day


def threshold(spend, extra_changes):
    """Per additional successful change required to break even, in whole USD."""
    if extra_changes < 0 or spend < 0:
        raise ValueError('Negative scenario')
    return None if extra_changes == 0 else -(-spend // extra_changes)


def run():
    total, seen, relevant = 10_000, 9_900, 100
    print('Relevant records observed if coverage is 9,900 of 10,000', overlap(total, seen, relevant))
    print('All five conditions together', intersection(100, (80,) * 5))
    print('Expected intersection if independent', round(float(100 * Fraction(4, 5) ** 5), 3))
    for name, base in [('low', (20_000, total, 2, 100, 100, 20, 500)),
                       ('high', (100_000, total, 10, 500, 200, 200, 500))]:
        amount = cost(*base)
        print(name, 'total USD', amount, 'minimum USD per extra successful change',
              {n: threshold(amount, n) for n in (0, 1, 2, 10, 100)})
    # The five 80-member sets may coincide or exclude a different fifth of the population.
    close = [set(range(80)) for _ in range(5)]
    separate = [set(range(100)) - set(range(20 * i, 20 * (i + 1))) for i in range(5)]
    assert len(set.intersection(*close)) == 80 and len(set.intersection(*separate)) == 0
    assert overlap(10_000, 9_900, 100) == (0, 100)
    assert overlap(10_000, 9_950, 100) == (50, 100)
    assert intersection(100, [80] * 5) == (0, 80)
    assert threshold(60_000, 0) is None and threshold(100, 3) == 34
    assert cost(20_000, total, 2, 100, 100, 20, 500) == 60_000
    assert cost(100_000, total, 10, 500, 200, 200, 500) == 400_000


if __name__ == '__main__':
    run()
