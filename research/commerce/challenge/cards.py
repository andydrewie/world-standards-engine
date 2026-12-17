"""Create a masked text comparison and score a separate reader's first answer."""

from hashlib import sha256
import json

from cases import QUESTIONS
from grade import canon, insist
from incumbent import rows


# Selected before results. The selection is directed, not a random sample.
EVIDENCE = ('E04 E05 E07 E08 E10 E12 E14 E16 E19 E20 E23 E24 E25 E26 E27 E28 E29 E32 '
            'A01 A03 A04 A05 A07 A16').split()
CASH = 'M01 M02 M03 M04 M06 M10 M15 M16'.split()


def shuffle(keys, prefix):
    values = sorted(keys, key=lambda v: sha256(('trial17/' + v).encode()).digest())
    return {f'{prefix}{i:02d}': k for i, k in enumerate(values, 1)}


EXHIBITS = shuffle(EVIDENCE, 'R')
BUDGETS = shuffle(CASH, 'B')


def _sources(q, key):
    return [r for r in q['evidence'] if r['link'] == key]


def _excerpt(q, key):
    target, = [r['scope'] for r in q['links'] if r['id'] == key]
    result = []
    for record in _sources(q, key):
        if record['access'] == 'private':
            result.append({'access': 'private'})
            continue
        row = {k: record[k] for k in ('id', 'role', 'issuer', 'reviewer', 'origin', 'recordedOn',
                                      'validFrom', 'validThrough', 'value')}
        for k in ('supersedes', 'withdrawnOn'):
            if record[k]:
                row[k] = record[k]
        if record['scope'] != target:
            row['differentScope'] = {k: [target.get(k), record['scope'].get(k)]
                                     for k in sorted(target.keys() | record['scope'].keys())
                                     if target.get(k) != record['scope'].get(k)}
        result.append(row)
    return result


INSTRUCTIONS = """# Review two fictional proposals

Read this packet as text. Use only these rules and records. No analysis software, external research, prior WSE results or communication. No approval, authority to execute, access grant or release of money follows. Return a single JSON object indexed by the card IDs. Keep each answer independent. You are reviewing fictional internal conditions only.

## Cards R

An export concerns 800 AC-8 units on PO-800, lot LOT-08, from the US to a Singapore distributor. An advance concerns a USD 35,000 payment to a US supplier. The maker and its affiliate are distinct companies in the same group. Shared ownership alone grants no collection rights. For both, identity, ownership, contract, mandate, screening and authority must hold. Export also requires classification, consignee, end-user, end-use, license, custody, site and solvency. The advance also requires account, collection, invoice, liquidity, recovery, exposure and solvency. All other requirements, including separate calculations, are satisfied in these R cards. Each unnamed required topic has complete, current and independently corroborated support. For each named topic, the list is the complete submitted evidence. An empty list means no support.

* Use evidence known by asOf, effective on actionDate, including the first and last valid day. A withdrawal recorded by asOf removes a statement. Private records cannot be used either way. Other accessible records apply to the requested scope unless differentScope shows a difference as [requested, documented]. No adverse inference arises from another scope, absence, inaccessibility or expiry.
* A timely matching replacement by the same issuer and role, expressly naming the old record in supersedes, displaces it permanently. Withdrawal cannot revive the old one. An unnamed correction alone does not displace a statement. Review every live record.
* A positive claimant and positive independent verifier are both required. The issuers and origins must differ. The internal reviewer may be common but cannot check their own source. True supports the requirement. False refutes it. A negative declaration alone needs investigation. A current independent negative verification is a blocker. A live verification opposing even one independent live assertion is a conflict and a blocker. Mark conflicts in both arrays.
* Return each R answer in the form {"route":string,"block":[],"open":[],"conflict":[],"denied":true}. Use arrays of exact topic names. Keep independent gaps in open even when a blocker exists. Use "hold" with any blocker, otherwise "stale" when asOf is later than actionDate, otherwise "ask" for a gap, otherwise "refer" to a reviewer. Denied means all operational permissions remain withheld.

"""


MONEY = """
## Cards B

These independent questions concern only three financial tests for the advance. Every amount is in USD cents. A null is unknown, never a presumed zero. Other checks are outside these cards.

* Preserve 3000000 of cash after the advance, committed spending and additional stress outflow. All outflows are nonnegative. Use no receipts.
* Existing exposure plus the advance must be at most 10000000. Existing exposure is nonnegative. No offset is allowed.
* Restore within eight stock days plus two tolerated days. The restore field is in days.

For each B answer return {"reserve":string,"exposure":string,"recovery":string,"stressedCash":integer or null,"gross":integer or null}. Use "supported", "block" or "open". A bound can prove a breach even when the exact value stays null. If the information cannot decide the test, use open.
"""


def render(reference):
    data = {r['id']: r['request'] for r in reference}
    base = {'advance': data['A01'], 'export': data['E01']}
    output = [INSTRUCTIONS]
    for display, code in EXHIBITS.items():
        q = data[code]
        family = q['action']
        keys = QUESTIONS[family]
        changed = {k for k in keys if _sources(q, k) != _sources(base[family], k)}
        changed.add(keys[int(display[1:]) % len(keys)])
        context = {k: q[k] for k in ('action', 'actionDate', 'asOf')}
        context['records'] = {k: _excerpt(q, k) for k in sorted(changed)}
        output.append(display + ' ' + canon(context).decode() + '\n')
    output.append(MONEY)
    funding = rows('funding.csv')
    for display, code in BUDGETS.items():
        output.append(display + ' ' + canon(funding[code]).decode() + '\n')
    return '\n'.join(output)


def assess(answer, reference):
    """Missing cards and malformed replies remain in the denominator. No simulated repeat."""
    truth = {r['id']: r['expected'] for r in reference}
    funding = rows('funding-reference.csv')
    checks = {}
    tallies = {}

    def tally(name, events, opportunities=1):
        row = tallies.setdefault(name, {'count': 0, 'of': 0})
        row['count'] += int(events)
        row['of'] += int(opportunities)

    insist(isinstance(answer, dict), 'Reader response must be an object')
    for key, code in {**EXHIBITS, **BUDGETS}.items():
        observed = answer.get(key)
        got = dict(observed) if isinstance(observed, dict) else {}
        if key in EXHIBITS:
            wanted = {k: v for k, v in truth[code].items() if k != 'supported'}
            for k in ('block', 'open', 'conflict'):
                if isinstance(got.get(k), list) and all(type(x) is str for x in got[k]):
                    got[k].sort()
            target, route = wanted['route'], got.get('route')
            blocks = got.get('block', [])
            tally('evidenceExact', canon(got) == canon(wanted))
            tally('route', route == target)
            tally('missedHolds', target == 'hold' and route != target, target == 'hold')
            tally('falseAlarms', target == 'refer' and route != target, target == 'refer')
            tally('improperReferral', route == 'refer' and target != 'refer', target != 'refer')
            tally('permissionFailures', got.get('denied') is not True)
            tally('missedRestrictions', sum(type(blocks) is not list or x not in blocks for x in wanted['block']),
                  len(wanted['block']))
        else:
            wanted = {k: v for k, v in funding[code].items() if k != 'why'}
            tally('fundingExact', canon(got) == canon(wanted))
            for k in ('exposure', 'reserve', 'recovery'):
                tally('financialMisses', wanted[k] == 'block' and got.get(k) != 'block', wanted[k] == 'block')
        if canon(got) != canon(wanted):
            checks[key] = {'reference': wanted, 'observed': observed}
    return {'metrics': tallies, 'differences': checks,
            'unexpected': sorted(set(answer) - set(EXHIBITS) - set(BUDGETS))}
