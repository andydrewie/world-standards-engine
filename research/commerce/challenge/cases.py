"""Materialize synthetic variations of the two submitted inputs. Never import the evaluator."""

from copy import deepcopy
import csv
import gzip
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path

from grade import digest, insist


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON = 'identity ownership contract mandate screening authority'.split()
QUESTIONS = {
    'export': COMMON + 'classification consignee end-user end-use license custody site solvency'.split(),
    'advance': COMMON + 'account collection invoice liquidity recovery exposure solvency'.split(),
}


def specs():
    raw = (HERE / 'observations.tsv').read_bytes()
    insist(sha256(raw).hexdigest() == 'b8cf011510c28c64edc334443843af1fe76f1ed9ffa5dd277e14bb239cc62891',
           'Changed provisional judgments')
    return list(csv.DictReader(raw.decode().splitlines(), delimiter='\t'))


def shifted(day, n):
    return str(date.fromisoformat(day) + timedelta(days=n))


def scoped_elsewhere(q, r, name):
    dimensions = {'license': 'lot', 'invoice': 'invoice', 'collection': 'roles.beneficiary'}
    key = dimensions[name]
    r['scope']['terms'][key] = {'lot': 'LOT-07', 'invoice': 'INV-109', 'roles.beneficiary': 'affiliate'}[key]
    if name == 'collection':
        affiliate = next(row for row in q['entities'] if row['id'] == 'affiliate')
        r['scope']['entities']['beneficiary'] = digest(affiliate)


def variation(base, link, op):
    q = deepcopy(base)
    a, k = q['actionDate'], q['asOf']
    facts = q['evidence']
    chosen = [r for r in facts if r['link'] == link]
    c, = [r for r in chosen if r['role'] == 'claimant']
    v, = [r for r in chosen if r['role'] == 'verifier']

    def extra(row, **edit):
        r = deepcopy(row)
        r['id'] += '-02'
        if op != 'copies':
            r['source'] += '-02'
        r.update(edit)
        facts.append(r)
        return r

    def omit(name):
        facts[:] = [r for r in facts if r['link'] != name]

    if op == 'all':
        pass
    elif op == 'claim-only':
        facts.remove(v)
    elif op == 'verify-only':
        facts.remove(c)
    elif op == 'no-claim':
        omit(link)
    elif op in {'denied', 'block-and-gap'}:
        c['value'] = v['value'] = False
        if op == 'block-and-gap':
            omit('classification' if link == 'screening' else 'collection')
    elif op == 'negative-verifier-only':
        facts.remove(c)
        v['value'] = False
    elif op == 'negative-claim-only':
        facts.remove(v)
        c['value'] = False
    elif op in {'verified-against', 'reversed-conflict'}:
        v['value'] = False
        if op == 'reversed-conflict':
            facts.reverse()
    elif op == 'claim-against':
        c['value'] = False
    elif op == 'single-origin':
        v['origin'] = c['origin']
    elif op == 'single-issuer':
        v['issuer'] = c['issuer']
    elif op == 'identical-reviewer':
        v['reviewer'] = c['reviewer'] = 'panel-44'
    elif op == 'self-review':
        v['reviewer'] = v['issuer']
    elif op in {'private', 'private-negative'}:
        v.update(access='private', value=op == 'private')
    elif op == 'extra-private-negative':
        extra(v, access='private', value=False)
    elif op == 'expiry-edge':
        v['validThrough'] = a
    elif op == 'expired':
        v.update(validFrom=shifted(a, -5), validThrough=shifted(a, -1))
    elif op == 'future-effective':
        v.update(validFrom=shifted(a, 1), validThrough=shifted(a, 20))
    elif op == 'extra-expired-negative':
        extra(v, value=False, validFrom=shifted(a, -5), validThrough=shifted(a, -1))
    elif op == 'withdrawal-edge':
        v['withdrawnOn'] = k
    elif op == 'later-withdrawal':
        v['withdrawnOn'] = shifted(k, 1)
    elif op == 'late-verifier':
        v['recordedOn'] = shifted(k, 1)
    elif op in {'later-negative', 'late-adverse-seen'}:
        extra(v, value=False, recordedOn=shifted(a, 1))
        if op == 'late-adverse-seen':
            q['asOf'] = shifted(a, 1)
    elif op == 'past-action':
        q['asOf'] = shifted(a, 1)
    elif op in {'overlap-refusal', 'explicit-correction', 'correction-withdrawn'}:
        v.update(value=False, recordedOn=shifted(k, -2))
        r = extra(v, value=True, recordedOn=shifted(k, -1))
        if op != 'overlap-refusal':
            r['supersedes'] = [v['id']]
        if op == 'correction-withdrawn':
            r['withdrawnOn'] = k
    elif op == 'other-scope':
        scoped_elsewhere(q, v, link)
    elif op == 'other-negative':
        scoped_elsewhere(q, extra(v, value=False), link)
    elif op == 'copies':
        facts.remove(v)
        extra(c)
    elif op == 'missing-link':
        omit(link)
        q['links'] = [r for r in q['links'] if r['id'] != link]
    elif op == 'reordered':
        facts.reverse()
    elif op == 'bad-date':
        v['recordedOn'] = '2026-02-30'
    elif op == 'duplicate-evidence':
        facts.append(deepcopy(v))
    elif op == 'duplicate-link':
        q['links'].append(deepcopy(next(r for r in q['links'] if r['id'] == link)))
    elif op == 'bad-role':
        v['role'] = 'expediter'
    elif op == 'bool-amount':
        q['proposal']['amountMinor'] = True
    elif op == 'unknown-state':
        v['access'] = 'tbd'
    else:
        raise ValueError(op)
    return q


def adjudication(spec):
    target = dict(route=spec['route'], denied=True)
    if spec['state'] != 'invalid':
        flags = [spec['link']] if spec['state'] in {'block', 'conflict'} else []
        gaps = [spec['link']] if spec['state'] == 'open' else []
        if spec['variation'] == 'block-and-gap':
            gaps.append('classification' if spec['action'] == 'export' else 'collection')
        target.update(block=flags, open=gaps, conflict=flags if spec['state'] == 'conflict' else [],
                      supported=sorted(set(QUESTIONS[spec['action']]) - set(flags + gaps)))
    return target


def templates():
    data = json.loads(gzip.decompress((HERE / 'templates.json.gz').read_bytes()))
    for k, v in data.items():
        insist(set(QUESTIONS[k]) == {r['id'] for r in v['links']}, k + ' register')
    return data


def requests():
    originals = templates()
    rows = []
    for spec in specs():
        q = variation(originals[spec['action']], spec['link'], spec['variation'])
        rows.append({'id': spec['id'], 'request': q, 'inputSha256': digest(q),
                     'expected': adjudication(spec)})
    insist(len(set(r['inputSha256'] for r in rows)) == len(rows), 'Repeated input')
    return rows


def money_requests():
    """Each row is a separate fully scoped proposal under the same mandate."""
    from incumbent import rows

    base = templates()['advance']
    query = {}
    columns = {'cash': 'cashMinor', 'committed': 'committedMinor', 'stress': 'stressMinor',
               'existing': 'outstandingMinor', 'restore': 'restoreDays'}
    for key, facts in rows('funding.csv').items():
        q = deepcopy(base)
        q['proposal']['amountMinor'] = facts['advance']
        for col, name in columns.items():
            q['finance'][name] = facts[col]
        for row in q['links'] + q['evidence']:
            terms = row['scope']['terms']
            if 'amountMinor' in terms:
                terms['amountMinor'] = facts['advance']
            for col, name in columns.items():
                if '$finance.' + name in terms:
                    terms['$finance.' + name] = facts[col]
        query[key] = q
    return query
