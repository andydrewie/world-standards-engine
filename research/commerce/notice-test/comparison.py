"""Post hoc controls. Neither the developer comparator nor its shared projector is used here."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trial

ROLES = {'dispatch': 'maker', 'grant': 'rights-office', 'delivery': 'inbox',
         'acknowledgement': 'reseller', 'verification': 'field-examiner',
         'disposition': 'reseller-officer', 'closure': 'docket-reviewer'}
ORDER = ('dispatch', 'delivery', 'acknowledgement', 'verification', 'disposition', 'closure')
PURPOSE = 'distribution-review'


def canonical(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')


def anchor(book, packet):
    identity = {k: packet[k] for k in ('version', 'policyId', 'action', 'actionDate',
                                       'proposal', 'entities', 'terms')}
    return sha256(canonical([book['version'], 'maker', 'reseller', PURPOSE, identity])).hexdigest()


def docket(book, packet, when, desk, merchant):
    """Read the authored events without receiving the scenario name or candidate findings."""
    if merchant == 'H':
        return 'H'
    subject = anchor(book, packet)
    if subject != book['scope']:
        return 'E'
    pending, alerts, acknowledged = set(), set(), {}
    seen = False
    for ticket in book['entries']:
        ref = ticket['request']
        if ticket['sent'] > when:
            continue
        seen = True
        pending.add(ref)
        valid = {}
        for event in ticket['events']:
            role = event['step']
            if (event['known'] <= when and event['by'] == ROLES[role] and
                    event['request'] == ref and event['scope'] == subject and
                    event['action'] == 'export' and event['to'] == 'reseller' and
                    event['purpose'] == PURPOSE):
                valid[role] = event

        def current(k, at):
            event = valid[k]
            return (event['known'] <= at <= event['through'] and
                    (not event['withdrawn'] or at < event['withdrawn']))

        if 'dispatch' not in valid or valid['dispatch']['on'] != ticket['sent']:
            continue
        letter = valid['dispatch']
        pause = letter['value'] == 'stop'
        # A recipient needs both permission and receipt to learn the dispatch.
        if pause and desk == 'exporter':
            alerts.add(ref)
        if not {'grant', 'delivery'} <= valid.keys():
            continue
        received = valid['delivery']
        if max(letter['known'], valid['grant']['known']) >= received['on']:
            continue
        if not all(current(k, received['known']) for k in ('dispatch', 'grant', 'delivery')):
            continue
        if pause:
            alerts.add(ref)
        if not current('grant', when) or valid['grant']['through'] < trial.FINAL:
            continue
        # Track the greatest prefix of dated tasks signed by the designated desks.
        done = []
        for step in ORDER:
            if (step not in valid or not current(step, when) or valid[step]['through'] < trial.FINAL
                    or (done and valid[step]['on'] <= done[-1])):
                break
            done.append(valid[step]['known'])
            if valid[step]['value'] == 'stop':
                alerts.add(ref)
        if pause and len(done) >= 3:
            acknowledged[ref] = done[2]
        if len(done) != len(ORDER) or ref in alerts:
            continue
        if letter['value'] == 'correction':
            source = letter['corrects']
            if (source not in alerts or source not in acknowledged or
                    acknowledged[source] >= ticket['sent']):
                continue
            alerts.remove(source)
            pending.discard(source)
        pending.remove(ref)
    return 'H' if alerts else 'E' if pending or not seen else merchant


def receipt_tests(n):
    """These challenges use the actual public comparison with an independently expected request."""
    refs = {}
    for case in ('complete', 'merchant-hold'):
        report = n.demo(case, trial.FINAL, 'distributor')
        refs[case] = (report['receipt'], report['key'], n.register(case)['scope'], report)
    def probe(source, destination, spent=False, purpose=PURPOSE):
        record = refs[source][0]
        dest = refs[destination]
        try:
            result = n.check_receipt(destination, record, on=trial.FINAL, request=dest[1],
                                     recipient='reseller', purpose=purpose, used=[dest[1]] if spent else [])
        except ValueError:
            return False
        return result is True
    return dict(revisions={k: x[3]['merchant']['proposal']['revision'] for k, x in refs.items()},
                differentScopes=refs['complete'][2] != refs['merchant-hold'][2],
                equalReceipts=refs['complete'][0] == refs['merchant-hold'][0],
                acceptedSame=[probe(k, k) for k in refs],
                acceptedAcross=[probe('complete', 'merchant-hold'), probe('merchant-hold', 'complete')],
                acceptedAgainWithEmptyHistory=probe('complete', 'complete'),
                acceptedSpent=probe('complete', 'complete', spent=True),
                acceptedWrongPurpose=probe('complete', 'complete', purpose='other'),
                heldIndependently=refs['merchant-hold'][3]['handoff'] == 'hold-proposal')


def compare(ref):
    with TemporaryDirectory(prefix='docket-') as tmp:
        n = trial.load(Path(tmp).resolve(), ref)
        cache, rows, diff = {}, {}, []
        total, end = Counter(), Counter()
        for name in sorted(n.CASES):
            # The two procedures start from the same authored events and merchant facts.
            # Neither the example label nor the experimental truth enters the docket.
            book = n.register(name)
            base = {'merchant-hold':'opposed', 'changed-user':'changed-user'}.get(name, 'export')
            columns = {}
            for actor in trial.ACTORS:
                series = ''
                for on in trial.DAYS:
                    if (base, on) not in cache:
                        p = {**n.library.case(base), 'asOf': on}
                        merchant = n.engine.evaluate(p)['handoff']
                        cache[base, on] = p, trial.LABELS[merchant]
                    packet, merchant = cache[base, on]
                    independent = docket(book, packet, on, actor, merchant)
                    response = n.demo(name, on=on, actor=actor)
                    reported = trial.LABELS[response['handoff']]
                    if independent != reported:
                        diff.append([name, actor, on, independent, reported])
                    series += independent
                columns[actor] = series
                total.update(series)
                end.update(series[-1])
            rows[name] = columns
        return dict(commit=ref, moduleSha256=trial.digest(Path(n.__file__).read_bytes()),
                    scriptSha256=trial.digest(Path(__file__).read_bytes()), receipt=receipt_tests(n),
                    matched=sum(total.values()) - len(diff), differences=diff, independent=rows,
                    total=dict(total), deadline=dict(end), sensitivity=delay(rows))


def delay(rows):
    """A stale daily report counterfactual using the unchanged eight selected files only."""
    comparisons = {}
    for days in (1, 2):
        moves, end = Counter(), Counter()
        for name in trial.NAMES:
            for actor, series in rows[name].items():
                stale = (series[0] * days + series)[:len(series)]
                moves.update(a + '/' + b for a, b in zip(series, stale))
                end.update([series[-1] + '/' + stale[-1]])
        comparisons[str(days)] = dict(currentVersusStale=dict(moves), deadline=dict(end))
    return comparisons


if __name__ == '__main__':
    print(json.dumps(compare(trial.FIRST), sort_keys=True, indent=2))
