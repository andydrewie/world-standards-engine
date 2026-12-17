"""Compare a contract date with the issuer's summary on a separate acquisition."""
import argparse
import json

if __package__:
    from .model import _day, _cutoff, _ref, pinned
else:
    from model import _day, _cutoff, _ref, pinned


def compare(as_of='2026-11-05', *, amendment_on=None, by_buyer_group=None,
            ends_reduction_right=None, absent_at_closing=None, terms_unchanged=None):
    """One proposed entry, all conditions hypothetical. Never decide a payment."""
    _cutoff(as_of)
    if amendment_on is not None:
        _day(amendment_on)
    facts = {'byBuyerOrAffiliate': by_buyer_group,
             'endsSectionTwoReductionRight': ends_reduction_right,
             'noPermittedAmendmentByClose': absent_at_closing,
             'unchangedTerms': terms_unchanged}
    if any(v is not None and type(v) is not bool for v in facts.values()):
        raise ValueError('Use True, False or None for assumed conditions')
    data = json.loads(pinned('inputs.json'))['polaris']
    book = json.loads(pinned('sources.json'))
    keys = ('polarisOpen', 'polarisDay', 'polarisUtility', 'polarisESA', 'polarisPrice',
            'polarisCloseCalc', 'polarisTrigger', 'polarisChanges',
            'event83', 'polarisJune', 'event39', 'polarisSeptember')
    sources = [_ref(book, k) for k in keys if _ref(book, k)['knownOn'] <= as_of]
    known = {item['termId'] for item in sources}
    reported = data['statusThrough'] if 'polarisSeptember' in known else None
    close = data['closedOn'] if 'event39' in known else None
    last = data['agreementLastDay'] if 'polarisTrigger' in known else None
    included = amendment_on <= last if amendment_on and last else None
    prior = amendment_on < last if amendment_on and 'event83' in known else None
    scenario = None
    if not last:
        state = 'terms-unavailable'
    elif not close:
        state = 'closing-unconfirmed'
    elif close > last or absent_at_closing is False or (amendment_on and amendment_on <= close):
        state = 'closing-branch-review'
    elif not amendment_on or any(v is None for v in facts.values()):
        state = 'missing-evidence'
    elif not terms_unchanged:
        state = 'amendment-review'
    elif not by_buyer_group or not ends_reduction_right:
        state = 'candidate-insufficient'
    elif reported and amendment_on <= reported:
        state = 'reconcile-issuer-status'
    elif not included:
        state = 'candidate-late'
    elif included != prior:
        state = 'date-wording-review'
    else:
        state = 'conditional'
        scenario = data['grossConditionalMinor']
    return {
        'asOf': as_of, 'state': state, 'sources': sources,
        'scope': 'Hypothetical candidate under original §3.2(b), date wording compared in isolation',
        'assumptions': {'candidateEntryOn': amendment_on, **facts},
        'closedOn': close, 'issuerReportsUnsatisfiedThrough': reported,
        'agreementLastDay': last, 'withinAgreementUpperDate': included,
        'withinSummaryUpperDate': prior,
        'counterpartyTerms': {k: data[k] for k in ('buyer', 'companyParent',
                                'grossConditionalMinor', 'paymentBusinessDays')} if last else None,
        'currency': 'USD', 'minorUnit': 'cent', 'scenarioGrossMinor': scenario,
        'actualPayableMinor': None, 'actualBenefitMinor': None, 'verifiedEntryOn': None,
        'transferDeadline': None, 'permissions': {'pay': False, 'approve': False},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--as-of', default='2026-11-05')
    parser.add_argument('--amendment-on')
    parser.add_argument('--assume-qualifying', action='store_true',
                        help='Assume Buyer group, requisite change, none by close and unchanged agreement')
    args = parser.parse_args()
    assumed = True if args.assume_qualifying else None
    try:
        row = compare(args.as_of, amendment_on=args.amendment_on, by_buyer_group=assumed,
                      ends_reduction_right=assumed, absent_at_closing=assumed, terms_unchanged=assumed)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(row, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
