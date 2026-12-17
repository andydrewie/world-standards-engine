"""One realized supplier exit with no common basis for an avoided-loss estimate."""
import argparse
import json

if __package__:
    from .model import _cutoff, _ref, pinned
else:
    from model import _cutoff, _ref, pinned


def review(as_of='2026-11-05'):
    """No synthetic cost, volume, avoidance, attribution or legal premise."""
    _cutoff(as_of)
    book = json.loads(pinned('sources.json'))
    keys = ('asic', 'blockPrior', 'annualAmendment', 'blockExit', 'blockAmount',
            'blockReason', 'blockRepeat', 'blockYtd')
    sources = [_ref(book, k) for k in keys if _ref(book, k)['knownOn'] <= as_of]
    known = {s['termId'] for s in sources}
    estimated = 'blockPrior' in known
    reported = 'blockExit' in known
    # FY25 estimates displayed to $0.1m. The comparative statement uses $1,000.
    tenths = 10_000_000
    prior = 648 * tenths if estimated else None
    january = 366 * tenths if estimated else None
    return {
        'asOf': as_of, 'currency': 'USD', 'minorUnit': 'cent', 'sources': sources,
        'state': ('termination-reported' if reported else
                  'cash-estimate-only' if estimated else 'outside-record'),
        'arrangementOn': '2024-07-05' if estimated else None,
        'dec2025RemainingEstimateMinor': prior,
        'jan2026ReportedDeliveryPaymentMinor': january,
        'approximateImpliedDeferredMinor': prior - january if estimated else None,
        'reportedTerminationQuarterEnd': '2026-06-30' if reported else None,
        'recognizedLossMinor': 41_948 * 100_000 if reported else None,
        'nineMonthRepeat': 'blockYtd' in known,
        'terminationOn': None, 'terminationCashMinor': None,
        'avoidedPaymentMinor': None, 'actualBenefitMinor': None, 'verifiedSameOrder': None,
        'permissions': {'approve': False, 'pay': False},
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--as-of', default='2026-11-05')
    try:
        print(json.dumps(review(parser.parse_args().as_of), ensure_ascii=False, indent=2))
    except ValueError as exc:
        parser.error(str(exc))
