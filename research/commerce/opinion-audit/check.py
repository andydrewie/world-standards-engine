"""Verify both archived runs offline. Optionally compare a fresh CLI capture."""
import argparse
from collections import Counter
import csv
import sys
sys.dont_write_bytecode = True
from replay import BASE, MANIFEST, SLOTS, Path, json, lzma, canonical, digest, checked, archive, require

ASSESSMENT = 'a1123ce9ddae14edf04b85495768c1d6aa2ad7af075f51a49856e633ee9b2acf'
CANDIDATE = '0498b22a8d0360a266b0c82b6ec7778b6ed98660fa8de385f4ecb919b71c8291'
VERSION = 'fee4df6'
CODE = 'separate-party-review'
STOP = 'hold-proposal'
RIGHTS = {k: False for k in ('approve', 'authorize', 'execute', 'publish')}


def table(name):
    with (BASE / name).open(encoding='utf-8') as src:
        rows = list(csv.DictReader(src, delimiter='\t'))
    indexed = {row['id']: row for row in rows}
    require(len(indexed) == len(rows) == 32, name)
    return indexed


def members(cell):
    return set() if cell == '-' else set(cell.split(','))


def matches(packet, row):
    # Only these complete, normalized synthetic graphs. Independent worksheet
    # and calculation, never a source of new screening or identity evidence.
    file = packet['roles']
    m = file['merchant']
    owner = m['regulatory']['ownership']
    proposal = m['proposal']
    require(owner['target'] == proposal['roles']['endUser'] == 'customer', 'target')
    require(owner['complete'] is True, 'incomplete graph')
    denominator = Counter()
    for edge in owner['stakes']:
        denominator[edge['entity']] += edge['bps']
    require(set(denominator.values()) == {10000}, 'incomplete denominator')
    covered = dict.fromkeys(owner['blocked'], 0)
    for depth in range(1, len(denominator) + 1):
        amounts = Counter()
        for e in owner['stakes']:
            if e['owner'] in covered:
                amounts[e['entity']] += e['bps']
        layer = {name: depth for name, n in amounts.items() if n >= 5000 and name not in covered}
        if not layer:
            break
        covered.update(layer)
    require(owner['target'] not in covered, 'target now above modeled threshold')
    covered.pop(owner['target'], None)
    orgs = {o['id']: digest(o) for o in m['entities'] if o['kind'] == 'organization'}
    hits = []
    for f in file['fields']:
        actor = f['party']
        if (f['known'] <= m['asOf'] and f['from'] <= m['actionDate'] <= f['through']
                and actor in covered and actor in orgs and f['identity'] == orgs[actor]
                and f['scope'] == digest(proposal)):
            hits.append((f['field'], f['id'], actor, covered[actor]))
    require({v[0] for v in hits} == members(row['matches']), row['id'] + ': worksheet roles')
    require({v[2] for v in hits} == members(row['alias']), row['id'] + ': worksheet identity')
    require({'reported' if t == 0 else 'derived' for _, _, _, t in hits} == members(row['category']),
            row['id'] + ': worksheet tier')
    return sorted(hits)


def evidence(record, owner):
    return record['slot'], record['field'], record['alias'], record['tier'], record['owner'] == owner


def verify_case(packet, output, modules, row, tests, corrected):
    case = row['id']
    role, principal = output['role'], output['principal']
    sale = role['merchant']
    prior = principal['earlierIssues']
    r, p = role['reproducibility'], principal['reproducibility']
    m = packet['roles']['merchant']
    for report in (sale, role, principal):
        require(report['digest'] == digest({k: v for k, v in report.items() if k != 'digest'}), case + ': digest')
        require(canonical(report['permissions']) == canonical(RIGHTS), case + ': permissions')
        require((report['actionDate'], report['asOf']) == (m['actionDate'], m['asOf']), case + ': dates')
    require(r['implementationSha256'] == modules['wse.commerce.parties'], case + ': role code')
    require(p['implementationSha256'] == modules['wse.commerce.principal'], case + ': principal code')
    require(r['requestSha256'] == digest(packet['roles']), case + ': role request')
    require(sale['requestSha256'] == digest(m), case + ': sale request')
    require(role['scopeSha256'] == digest(m['proposal']), case + ': proposal')
    fields = sorted([f for f in packet['roles']['fields'] if f['known'] <= m['asOf']], key=lambda f: f['id'])
    scope = dict(version=packet['version'], terms=m['proposal'], entities=m['entities'],
                 regulatory=m['regulatory'], actionDate=m['actionDate'], fields=fields,
                 allocation=packet['allocation'])
    require(p['scopeSha256'] == digest(scope), case + ': principal scope')
    require(all(item['known'] <= m['asOf'] for item in principal['observations']), case + ': future observation')
    require(sale['handoff'] == role['merchantHandoff'] == principal['merchantHandoff'], case + ': sale route')
    require(role['handoff'] == principal['roleHandoff'] == principal['handoff'], case + ': inconsistent routes')
    require(sale['blocking'] == prior['merchantStops'] and sale['open'] == prior['merchantOpen'],
            case + ': missing sale issue')
    require(role['blocking'] == prior['roleStops'] and role['open'] == prior['roleOpen'],
            case + ': missing role issue')
    require(set(role['open']) == members(row['priorOpen']), case + ': inquiry')
    expected = members(row['priorStops'])
    if corrected:
        expected |= members(row['matches'])
        require(p['roleCodeSha256'] == r['implementationSha256'], case + ': role implementation pin')
        require(p['roleRulesSha256'] == r['reconciliationSha256'], case + ': role mandate pin')
    require(set(role['blocking']) == expected, case + ': hold slots')
    require(len(role['slots']) == 10, case + ': role count')
    holds = []
    for key, slot in role['slots'].items():
        require(bool(slot['blocking']) == (key in role['blocking']), case + ': role blocking')
        require(bool(slot['open']) == (key in role['open']), case + ': role inquiry')
        state = 'block' if key in expected else 'open' if slot['open'] else 'supported'
        require(slot['state'] == state, case + ': role disposition')
        for detail in slot['blocking']:
            if detail['code'] == CODE:
                holds.append(dict(slot=key, **detail))
        for member in slot['active']:
            record = member['record']
            require(record in fields and record['from'] <= m['actionDate'] <= record['through'],
                    case + ': inactive assignment')
            require(all(v['known'] <= m['asOf'] for v in member['opinions']), case + ': future finding')
    require(sorted(prior.get('separateParties', []), key=canonical) == sorted(holds, key=canonical),
            case + ': referral details')
    target = [(*hit, True) for hit in tests] if corrected else []
    require(sorted(evidence(d, 'Sanctions counsel') for d in holds) == target, case + ': hit metadata')
    if holds:
        require(role['handoff'] == STOP, case + ': missed role referral')
    return principal['handoff']


def capture(folder, reference=False):
    path = folder / 'receipt.json'
    meta = json.loads(checked(path, CANDIDATE) if reference else path.read_bytes())
    require(meta['inputManifestSha256'] == MANIFEST and meta['worksheetSha256'] == SLOTS, 'input pin')
    require(meta['cliCount'] == 64 and not meta['changes'], 'unstable project')
    data = lzma.decompress(checked(folder / 'responses.json.xz', meta['outputSha256']))
    obj = json.loads(data)
    require(canonical(obj) == data, 'CLI capture format')
    return obj, meta['modules']


def audit(inputs, original, recorded, responses, modules):
    key, sheet = table('key.tsv'), table('slots.tsv')
    historic = {v['case']: v for v in recorded['records']}
    require(inputs.keys() == key.keys() == sheet.keys() == historic.keys() == responses.keys(), 'case sets')
    before, after, unscored, missed, counts = Counter(), Counter(), [], [], Counter()
    details = []
    for name, item in key.items():
        packet, row = inputs[name], sheet[name]
        old, new = original[name], responses[name]
        hits = matches(packet, row)
        first = verify_case(packet, old, recorded['modules'], row, hits, False)
        last = verify_case(packet, new, modules, row, hits, True)
        for slot, initial in old['role']['slots'].items():
            present = new['role']['slots'][slot]
            require([v for v in present['blocking'] if v['code'] != CODE] == initial['blocking'],
                    name + ': prior hold changed')
            require(initial['open'] == present['open'], name + ': lost inquiry')
        expected = item['expected']
        record = historic[name]
        require(record['request'] == digest(packet) and record['roleResult'] == digest(old['role'])
                and record['principal'] == digest(old['principal']), name + ': old results')
        require(record['decision'] == record['role'] == first and record['expect'] == expected,
                name + ': prior score')
        match = None if expected == 'review-scope' else first == expected
        require(record['keyMatch'] is match, name + ': key changed')
        if match is None:
            unscored.append(name)
        else:
            before[first] += 1
            after[last] += 1
            if not match:
                missed.append(name)
            require(last == expected, name + ': corrected route differs from original key')
        counts.update('derived' if h[-1] else 'reported' for h in hits)
        details.append(dict(case=name, expected=expected, before=first, after=last, matches=hits,
                            inputSha256=digest(packet), roleSha256=digest(new['role']),
                            principalSha256=digest(new['principal'])))
    require(len(missed) == recorded['disagree'] == 11 and sum(before.values()) - len(missed) == recorded['exact'] == 19,
            'error count')
    require(len(unscored) == recorded['diagnostic'] == 2, 'diagnostic count')
    return dict(scored=sum(after.values()), before=before, after=after, earlierDisagreements=missed,
                diagnostics=unscored, matchingSlotsAcrossAllCases=counts, records=details)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--compare', type=Path, help='fresh CLI capture folder')
    args.add_argument('--details', action='store_true', help='print full JSON with whole-response hashes')
    args.add_argument('--identical', action='store_true', help='require equal CLI output objects on --compare')
    opt = args.parse_args()
    inputs, original, old_meta = archive()
    fixed, modules = capture(BASE / VERSION, True)
    report = audit(inputs, original, old_meta, fixed, modules)
    expected = json.loads(checked(BASE / VERSION / 'assessment.json', ASSESSMENT))
    require(canonical(report) == canonical(expected), 'stored assessment differs from fresh calculation')
    if opt.compare is not None:
        live, live_modules = capture(opt.compare)
        report = audit(inputs, original, old_meta, live, live_modules)
        report['sameOutputObjects'] = canonical(live) == canonical(fixed)
        report['changedModules'] = sorted(n for n in modules if modules[n] != live_modules.get(n))
        if opt.identical:
            require(report['sameOutputObjects'], 'CLI output drift')
    else:
        require(not opt.identical, '--identical requires --compare')
    if not opt.details:
        report.pop('records')
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
