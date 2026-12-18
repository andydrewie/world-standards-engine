"""A mechanical representation of a conventional control sheet, with no WSE imports."""

from datetime import date


def financing(v):
    """Work backwards from a reserve and maximum exposure to permissible advance sizes."""
    amount = v['advance']
    outflows = (v['committed'], v['stress'])
    spending = sum(a for a in outflows if a is not None)
    remaining_limit = None if v['cash'] is None else v['cash'] - 3_000_000 - spending
    reserve = 'open'
    if remaining_limit is not None:
        if amount > remaining_limit:
            reserve = 'block'
        elif None not in outflows:
            reserve = 'supported'
    ceiling = 10_000_000 - (v['existing'] or 0)
    exposure = ('block' if amount > ceiling else 'open' if v['existing'] is None else 'supported')
    recovery = ('open' if v['restore'] is None else 'block' if v['restore'] > 8 + 2 else 'supported')
    gross = None if v['existing'] is None else 10_000_000 - ceiling + amount
    known = remaining_limit is not None and None not in outflows
    cash = remaining_limit + 3_000_000 - amount if known else None
    return dict(reserve=reserve, exposure=exposure, recovery=recovery, gross=gross, stressedCash=cash)


def _date(value):
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError('date')


def _inspect(q):
    """Check basic format and unambiguous records, including inactive entries."""
    for group in ('links', 'evidence'):
        if len({r['id'] for r in q[group]}) != len(q[group]):
            raise ValueError('duplicate record')
    for r in q['evidence']:
        for k in ('recordedOn', 'validFrom', 'validThrough'):
            _date(r[k])
        if r['withdrawnOn'] is not None:
            _date(r['withdrawnOn'])
        if r['validFrom'] > r['validThrough'] or r['access'] not in {'review', 'private'}:
            raise ValueError('record')
        if r['role'] not in {'claimant', 'verifier'} or type(r['value']) is not bool:
            raise ValueError('role or statement')
    if type(q['proposal']['amountMinor']) is not int:
        raise ValueError('amount')


def _judgment(rows, as_of, action):
    """Review contemporaneous sources, any adverse finding and affirmative corroboration."""
    rows = [r for r in rows if r['recordedOn'] <= as_of and r['validFrom'] <= action]
    replaced = {old['id'] for old in rows for new in rows
                if old['id'] in new['supersedes'] and new['recordedOn'] > old['recordedOn']
                and (old['issuer'], old['role']) == (new['issuer'], new['role'])}
    current = [r for r in rows if r['id'] not in replaced and r['validThrough'] >= action
               and (r['withdrawnOn'] is None or r['withdrawnOn'] > as_of)
               and r['access'] == 'review' and r['reviewer'] != r['issuer']]
    declarations = [r for r in current if r['role'] == 'claimant']
    reviews = [r for r in current if r['role'] == 'verifier' and
               all(r['reviewer'] != d['issuer'] for d in declarations)]
    for review in reviews:
        for row in current:
            if review['issuer'] == row['issuer'] or review['origin'] == row['origin']:
                continue
            if review['value'] != row['value']:
                return 'conflict'
    if any(not r['value'] for r in reviews):
        return 'block'
    for claim in declarations:
        if claim['value'] and any(v['issuer'] != claim['issuer'] and v['origin'] != claim['origin']
                                  for v in reviews):
            return 'supported'
    return 'open'


def decide(q, questions):
    """All declared questions remain on the checklist, even if an entire link is absent."""
    try:
        _inspect(q)
    except ValueError:
        return {'route': 'reject', 'denied': True}
    states = {}
    for name in questions:
        links = [r for r in q['links'] if r['id'] == name]
        applicable = [r for r in q['evidence'] if r['link'] == name and links and
                      r['scope'] == links[0]['scope']]
        states[name] = _judgment(applicable, q['asOf'], q['actionDate'])
    flags = sorted(k for k, v in states.items() if v in {'block', 'conflict'})
    gaps = sorted(k for k, v in states.items() if v == 'open')
    decision = 'hold' if flags else 'stale' if q['actionDate'] < q['asOf'] else 'ask' if gaps else 'refer'
    return dict(route=decision, denied=True, block=flags, open=gaps,
                supported=sorted(k for k, v in states.items() if v == 'supported'),
                conflict=sorted(k for k, v in states.items() if v == 'conflict'))
