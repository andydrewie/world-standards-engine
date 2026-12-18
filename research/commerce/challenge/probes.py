"""Separate cases selected after reading the candidate. Never add them to the blind score."""

from copy import deepcopy
from pathlib import Path

from capture import files, record, stamp
from grade import digest


def probes():
    from wse.commerce.examples import example, document

    for reference, senior, haircut, expected in (
        ('W01', 1_500_001, None, 'hold-proposal'),
        ('W02', 1_500_000, None, 'seek-evidence'),
        ('W03', 1_500_000, 0, 'human-review'),
    ):
        q = example('factor')
        q['terms'].update(security='junior', seniorMinor=senior, haircutBps=haircut)
        yield reference, document(q), expected, 'security-limit'

    for reference, amount, known, expected in (
        ('W04', 1, '2026-12-16', 'human-review'),
        ('W05', 1, '2026-12-15', 'hold-proposal'),
    ):
        q = example('advance')
        q['finance']['ladder'].append(dict(id='extra-1', kind='outflow', amountMinor=amount,
                                          basis='committed', on='2026-12-16', recordedOn=known, source='payable-1'))
        yield reference, q, expected, 'capital-stress'

    for reference, known, who, expected in (
        ('W06', '2026-12-16', 'bank', 'human-review'),
        ('W07', '2026-12-15', 'bank', 'hold-proposal'),
        ('W08', '2026-12-15', 'other-bank', 'hold-proposal'),
    ):
        q = example('factor')
        q['terms']['claims'].append(dict(id='lien-a', asset='INV-8', creditor=who, facility='LINE-4',
                                         amountMinor=2_000_000, state='active', effective='2026-12-13',
                                         recordedOn=known, source='filing-1', verified=True))
        yield reference, q, expected, 'competing-claims'

    q = example('export')
    q['custody']['events'].append(dict(q['custody']['events'][-1], id='E-4', recordedOn='2026-12-16'))
    yield 'W09', q, 'human-review', 'custody'

    q = example('advance')
    next(e for e in q['entities'] if e['id'] == 'backup')['country'] = 'SG'
    yield 'W10', q, 'seek-evidence', 'recovery'

    q = example('advance')
    q['proposal']['roles']['beneficiary'] = 'affiliate'
    yield 'W11', q, 'seek-evidence', 'beneficiary-right'

    q = example('advance')
    q['finance']['metrics'].update(creditBasis='unavailable', projectBps=30_000)
    q['terms']['restriction'] = 'barred'
    yield 'W12', q, 'hold-proposal', 'legal-direction'


def run():
    from wse.commerce import evaluate
    from wse.commerce.engine import ROOT

    result = dict(startedUtc=stamp(), stamp=files(ROOT), cases=[])
    for key, q, expected, issue in probes():
        first = record(evaluate, q)
        again = record(evaluate, q)
        reply = first.get('result', {})
        route = reply.get('handoff', 'error')
        counts = {'hold-proposal': 'blocking', 'seek-evidence': 'open'}
        named = expected not in counts or issue in reply.get(counts[expected], [])
        credit_ok = key != 'W12' or reply['calculations']['sensitivity']['expectedLossMinor'] is None
        denied = reply.get('permissions') == dict(approve=False, authorize=False, execute=False, publish=False)
        repeated = digest(first) == digest(again)
        passed = route == expected and named and credit_ok and denied and repeated
        result['cases'].append(dict(id=key, inputSha256=digest(q), request=q, expected=expected, issue=issue,
                                    first=first, replaySha256=digest(again), passed=passed))
        print(key, 'OK' if passed else 'FAIL', route, reply.get('blocking'), reply.get('open'))
    result.update(finishedUtc=stamp(), stable=files(ROOT) == result['stamp'])
    return result


if __name__ == '__main__':
    from grade import canon
    import lzma
    import sys
    with Path(sys.argv[1]).open('xb') as fp:
        fp.write(lzma.compress(canon(run()), preset=3))
