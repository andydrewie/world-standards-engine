"""Mechanical conventional process for the agreed, fictional one-lot contract.

Import only the standard library. The worksheet receives the packet, cutoff,
actor and information alternative. It cannot see case IDs from the answer key.
"""

from datetime import date
from re import fullmatch


ROLES = ('exporter', 'supplier', 'distributor', 'financier', 'regulator', 'observer')
COLUMNS = ('buyer', 'billedTo', 'beneficialOwner', 'recipient', 'owner', 'operator',
           'user', 'beneficiary', 'serial', 'site', 'use')
OTHER = {'permission': ('granted', 'denied'), 'restriction': ('clear', 'barred'),
         'operating': ('tension', 'consistent'), 'alert': ('reported', 'resolved'),
         'watch': ('change', 'stable')}
SOURCES = {'A': ('public', 'local'), 'B': ('public',),
           'C': ('public', 'local', 'shared'), 'D': ('public', 'local', 'shared', 'network')}


def require(ok):
    if not ok:
        raise ValueError('Invalid review form')


def exact(row, keys):
    require(type(row) is dict and row.keys() == set(keys))


def day(value):
    require(type(value) is str and fullmatch('[0-9]{4}-[0-9]{2}-[0-9]{2}', value))
    date.fromisoformat(value)


def token(value):
    require(type(value) is str and fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,95}', value))


def amount(value, low=0, high=10**12):
    require(type(value) is int and low <= value <= high)


def validate(p, cutoff, role, method):
    require(role in ROLES and method in tuple(SOURCES))
    day(cutoff)
    exact(p, 'version id revision proposal commitMinor releasedMinor recoverableMinor '
             'riskLimitMinor lastChangeOn optionThrough events'.split())
    require(p['version'] == 'commitment-trial/1')
    token(p['id'])
    amount(p['revision'], 1, 10**6)
    day(p['lastChangeOn'])
    require(p['lastChangeOn'] <= cutoff)
    if p['optionThrough'] is not None:
        day(p['optionThrough'])
    exact(p['proposal'], COLUMNS)
    for value in p['proposal'].values():
        if value is not None:
            token(value)
    amount(p['commitMinor'], 1)
    amount(p['releasedMinor'], 0, p['commitMinor'])
    if p['recoverableMinor'] is not None:
        amount(p['recoverableMinor'], 0, p['commitMinor'])
    if p['riskLimitMinor'] is not None:
        amount(p['riskLimitMinor'])
    require(type(p['events']) is list and len(p['events']) <= 256)
    seen = set()
    for r in p['events']:
        exact(r, 'id channel readers source roots known from through revoked revision key kind value'.split())
        for key in ('id', 'source'):
            token(r[key])
        require(r['id'] not in seen)
        seen.add(r['id'])
        require(r['kind'] in ('statement', 'independent') and r['channel'] in SOURCES['D'])
        if r['channel'] == 'public':
            amount(r['revision'], 0, 0)
        else:
            amount(r['revision'], 1, 10**6)
        for name, lo, hi in (('readers', 0, 6), ('roots', 1, 16)):
            values = r[name]
            require(type(values) is list and lo <= len(values) <= hi)
            for v in values:
                token(v)
            require(len(values) == len(set(values)))
        require(all(v in ROLES for v in r['readers']))
        for key in ('known', 'from', 'through'):
            day(r[key])
        require(r['from'] <= r['through'])
        if r['revoked'] is not None:
            day(r['revoked'])
            require(r['known'] <= r['revoked'])
        if r['key'] in COLUMNS:
            token(r['value'])
        else:
            require(r['key'] in tuple(OTHER) and r['value'] in OTHER[r['key']])


def assess(packet, as_of, actor, condition):
    """Filter rows, reconcile columns, test exceptions and compare remaining capacity."""
    p = packet
    validate(p, as_of, actor, condition)
    # Access register. A person may inspect a prior or expired row without being
    # entitled to rely on it for this revision.
    register = [r for r in p['events'] if r['known'] <= as_of and
                (r['channel'] == 'public' or
                 (actor != 'observer' and actor in r['readers'] and r['channel'] in SOURCES[condition]))]
    ledger = [r for r in register if r['from'] <= as_of <= r['through']
              and r['revision'] in (0, p['revision']) and (not r['revoked'] or r['revoked'] > as_of)]
    own = [r for r in ledger if r['channel'] != 'public']
    gaps, stops = set(), set()

    # Reconciliation. Look for any disjoint pair instead of simply comparing
    # the first two rows, then independently flag all contrary evidence.
    for key, target in p['proposal'].items():
        rows = [r for r in own if r['key'] == key]
        observed = {r['value'] for r in rows if r['kind'] == 'independent'}
        if len(observed) > 1 or (target is not None and observed - {target}):
            stops.add(key)
            continue
        papers = [{r['source'], *r['roots']} for r in rows if r['kind'] == 'statement']
        checks = [{r['source'], *r['roots']} for r in rows if r['kind'] == 'independent']
        if (target is None or any(r['value'] != target for r in rows)
                or not any(left.isdisjoint(right) for left in papers for right in checks)):
            gaps.add(key)

    # Keep any explicit denial. Only a fresh review clears the change queue.
    reset = max([max(r['known'], r['from']) for r in ledger
                 if r['key'] == 'watch' and r['value'] == 'change'] or [''])
    for key in ('permission', 'restriction'):
        yes, no = OTHER[key]
        relevant = [r for r in own if r['key'] == key]
        if any(r['value'] == no for r in relevant):
            stops.add(key)
        if not any(r['kind'] == 'independent' and r['value'] == yes and r['known'] >= reset
                   for r in relevant):
            gaps.add(key)
    if any(r['key'] == 'restriction' and r['channel'] == 'public'
           and r['kind'] == 'independent' and r['value'] == 'barred' for r in ledger):
        stops.add('restriction')
    for key in ('operating', 'alert'):
        if any(r['key'] == key and r['value'] == OTHER[key][0] for r in ledger):
            gaps.add(key)

    # Balance sheet. Total committed cost equals released plus unreleased.
    # Test whether the modeled recoverable amount covers the minimum needed
    # to leave residual risk within the institution's ceiling.
    recovery, limit = p['recoverableMinor'], p['riskLimitMinor']
    net = None if recovery is None else p['commitMinor'] - recovery
    if limit is None or recovery is None:
        gaps.add('exposure')
    elif recovery < p['commitMinor'] - limit:
        stops.add('exposure')
    option = p['optionThrough']
    return {'handoff': 'hold-proposal' if stops else 'seek-evidence' if gaps else 'human-review',
            'blocking': sorted(stops), 'open': sorted(gaps - stops), 'exposureMinor': net,
            'option': 'unknown' if option is None else 'elapsed' if as_of > option else 'available',
            'visible': sorted(r['id'] for r in register),
            'permissions': dict(approve=False, authorize=False, execute=False, release=False)}
