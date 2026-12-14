"""Review one capital assumption with the shared Lean resolver and rule evaluator."""
import argparse
from copy import deepcopy
import json
import re
import sys
from pathlib import Path

from .atlas import STATES, day, fields, input_names, require
from .board import resolve_groups
from .records import ROOT, canonical, decode_json, digest, load
from .service import EngineUnavailable, evaluate

SCHEMA = 'wse-diligence/1'
EXAMPLES = ROOT / 'cases/diligence'
BASE = ('buyerId', 'subjectId', 'dealRef', 'period', 'actionDate', 'preparedOn')
EVENT = ('key', 'scope', 'recorded', 'validThrough', 'state', 'ref', 'reviewer')


def model_for(packet):
    fields(packet, ('schema', 'case', 'context', 'records'))
    require(packet['schema'] == SCHEMA, 'Unsupported diligence schema')
    if packet['case'] == 'acquisition':
        from . import diligence_acquisition as model
    elif packet['case'] == 'bond':
        from . import diligence_credit as model
    else:
        raise ValueError('Choose acquisition or bond')
    c = packet['context']
    require(isinstance(c, dict) and set(BASE) <= c.keys(), 'Missing proposal fields')
    input_names(c, BASE)
    require(day(c['preparedOn']) <= day(c['actionDate']), 'Action predates proposal')
    model.validate(c)
    return model


def scope(packet, key):
    """Bind the claim to an immutable proposal, including all numerical inputs."""
    return digest(canonical([SCHEMA, packet['case'], packet['context'], key]))


def _resolve(packet, model, cutoff):
    ctx = packet['context']
    through = ctx['actionDate']
    require(ctx['preparedOn'] <= day(cutoff) <= through, 'Review outside the proposal window')
    require(isinstance(packet['records'], list), 'Expected a list of records')
    visible = []
    for r in packet['records']:
        fields(r, EVENT)
        input_names(r, ('key', 'ref', 'reviewer', 'scope'))
        require(r['key'] in model.EVIDENCE and r['state'] in STATES, 'Unknown evidence key or state')
        require(re.fullmatch('[0-9a-f]{64}', r['scope']), 'Expected a scope digest')
        require(ctx['preparedOn'] <= day(r['recorded']) <= day(r['validThrough']),
                'Check the record and expiry dates')
        if r['recorded'] <= cutoff:
            visible.append(r)

    # The legal entity and instrument identify the review. Evidence references
    # are human assertions. The scope digest detects reuse across proposals.
    common = dict(entity=ctx['subjectId'], site=ctx['dealRef'], period=ctx['period'])
    groups, support = [], {}
    for key, (owner, owner_zh, ask, ask_zh) in model.EVIDENCE.items():
        rows = [r for r in visible if r['key'] == key]
        latest = max((r['recorded'] for r in rows), default=None)
        current = [r for r in rows if r['recorded'] == latest]
        expected = scope(packet, key)
        support[key] = dict(owner=[owner, owner_zh], question=[ask, ask_zh],
                            expectedScope=expected, latest=current,
                            expired=[r['ref'] for r in current if r['validThrough'] < through])
        wire = [dict(**common, scope=r['scope'], recorded=r['recorded'],
                     state=r['state'] if r['validThrough'] >= through or r['state'] == 'withdrawn'
                     else 'unknown') for r in rows]
        groups.append(dict(id=key, **common, scope=expected, records=wire))
    evidence, receipt, _ = resolve_groups(cutoff, 'none', groups, support)
    return visible, evidence, receipt


def review(packet, cutoff):
    model = model_for(packet)
    ctx = packet['context']
    visible, evidence, receipt = _resolve(packet, model, cutoff)
    states = {key: v['state'] for key, v in evidence.items()}
    derived, metrics = model.analyze(ctx, states)
    require(not states.keys() & derived.keys(), 'Derived fact shadows evidence')
    rules = [dict(id=k, interpretationId='diligence.v1.' + k, profiles=[packet['case']],
                  domains=['corporate-governance'], effect='condition',
                  applies={'op': 'true'}, requires=expr)
             for k, (_, _, expr) in model.RULES.items()]
    decision = digest(canonical([SCHEMA, packet['case'], ctx]))
    wire = dict(schemaVersion='1.0.0', decisionId='Diligence-' + decision,
                actionDate=ctx['actionDate'], knowledgeDate=cutoff, profile=packet['case'],
                coverageGaps=[], proposedAlternativeId='assumption', rules=rules,
                alternatives=[dict(id='assumption', label='Committee review of one assumption',
                                   costs=[], facts={**states, **derived})])
    results, runtime = evaluate(wire)
    findings = results['alternatives'][0]['findings']
    require({f['ruleId'] for f in findings} == model.RULES.keys(), 'Incomplete rule evaluation')
    for f in findings:
        en, zh, expr = model.RULES[f['ruleId']]
        f.update(label=[en, zh], requires=expr)
    blocked = [f['ruleId'] for f in findings if f['evaluation'] in ('condition-unmet', 'blocked')]
    open_ids = [f['ruleId'] for f in findings if f['evaluation'] == 'unresolved']
    require(all(f['evaluation'] == 'satisfied' or f['ruleId'] in blocked + open_ids for f in findings),
            'Unexpected finding')
    status = 'hold' if blocked else 'investigate' if open_ids else 'human-review'
    report = dict(schema='wse-diligence-result/1', case=packet['case'], cutoff=cutoff,
                context=ctx, proposalSha256=decision,
                visiblePacketSha256=digest(canonical({**packet, 'records': visible})),
                status=status,
                handoff={'investigate': 'seek-evidence', 'hold': 'challenge-assumption',
                         'human-review': 'refer-to-committee'}[status],
                blocking=blocked, open=open_ids, metrics=metrics, derived=derived,
                findings=findings, evidence=evidence, engine={**receipt, **runtime},
                coverage='single-assumption-only', executionAuthorized=False,
                permissions=dict(execute=False, publish=False))
    # Editing an exported brief must never mutate the caller’s packet or the rule definitions.
    return deepcopy(report)


def compare(packet, cutoff, previous=None):
    result = review(packet, cutoff)
    if previous is not None:
        require(day(previous) < cutoff, 'Earlier cutoff required')
        before = review(packet, previous)
        old = {f['ruleId']: f['evaluation'] for f in before['findings']}
        changed = [f['ruleId'] for f in result['findings'] if old[f['ruleId']] != f['evaluation']]
        result['comparison'] = dict(
            cutoff=previous, previousStatus=before['status'], previousSha256=before['visiblePacketSha256'],
            changedFindings=changed, unchangedFindings=[k for k in old if k not in changed],
            changedEvidence=[k for k, v in result['evidence'].items() if v != before['evidence'][k]],
            changedMetrics=[k for k, v in result['metrics'].items() if v != before['metrics'][k]])
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('packet', help='JSON path, - for stdin, or example acquisition / bond')
    cli.add_argument('--cutoff', help='Knowledge date. Defaults to the proposal preparation date.')
    cli.add_argument('--previous', help='Earlier knowledge date for comparison')
    cli.add_argument('--scopes', action='store_true', help='Print scope IDs for a new packet with no records or dates on the command line')
    args = cli.parse_args()
    try:
        if args.packet in ('acquisition', 'bond'):
            packet = load(EXAMPLES / (args.packet + '.json'))
        elif args.packet == '-':
            packet = decode_json(sys.stdin.read())
        else:
            packet = load(Path(args.packet))
        model = model_for(packet)
        if args.scopes:
            if args.cutoff or args.previous or packet['records'] != []:
                cli.error('Use --scopes with a new proposal containing an empty records array and no date flags.')
            out = {key: scope(packet, key) for key in model.EVIDENCE}
        else:
            out = compare(packet, args.cutoff or packet['context']['preparedOn'], args.previous)
        print(json.dumps(out, ensure_ascii=False, indent=2))
    except (ValueError, OSError, EngineUnavailable, TypeError, KeyError, OverflowError):
        cli.error('Review unavailable. Check the proposal, evidence, dates and Lean installation.')


if __name__ == '__main__':
    main()
