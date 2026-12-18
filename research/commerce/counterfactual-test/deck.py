"""Supplementary blinded packet generator and handwritten expected findings.

The case notes, families and judgments do not go into any submitted packet.
Only the declarative comparison labels below supply the answer key.
"""

from copy import deepcopy
from itertools import count


KEYS = 'buyer billedTo beneficialOwner recipient owner operator user beneficiary serial site use'.split()
REQUIRED = KEYS + ['permission', 'restriction']
VALUES = 'buyer7 billing3 group4 dock8 title1 operator5 user3 assignee4 unit5 site2 research'.split()
BASE = [f'{prefix}{i}' for i in range(1, 12) for prefix in ('s', 'v')] + ['p', 'r']
DENY = dict(approve=False, authorize=False, execute=False, release=False)
CUT = '2025-06-08'


def date(n):
    return f'2025-06-{n:02d}'


def event(id_, key, value, channel='local', kind='independent', **values):
    row = {'id': id_, 'key': key, 'value': value, 'channel': channel, 'kind': kind,
           'source': 'z' + id_, 'roots': ['m' + id_], 'readers': ['exporter'],
           'known': date(2), 'from': date(1), 'through': date(30), 'revoked': None, 'revision': 2}
    if channel == 'public':
        row.update(readers=[], revision=0)
    row.update(values)
    return row


def packet():
    q = dict(version='commitment-trial/1', id='lot7', revision=2,
             proposal=dict(zip(KEYS, VALUES, strict=True)), lastChangeOn=date(1),
             commitMinor=10_000, releasedMinor=1_000, recoverableMinor=3_500,
             riskLimitMinor=6_500, optionThrough=CUT, events=[])
    for i, key in enumerate(KEYS, 1):
        value = q['proposal'][key]
        q['events'].extend([event('s' + str(i), key, value, kind='statement'),
                            event('v' + str(i), key, value)])
    q['events'].extend([event('p', 'permission', 'granted'), event('r', 'restriction', 'clear')])
    return q


def change(q, id_, **fields):
    row, = (e for e in q['events'] if e['id'] == id_)
    row.update(fields)


def answer(gaps='', stops='', *, omit='', add='', unseen=False, risk=6_500, option='available'):
    """Authored open, blocked and visible lists. Deduct blocks from broad missing-file defaults."""
    missing = set(gaps.split())
    held = set(stops.split())
    if unseen:
        missing.update(REQUIRED)
    visible = (set() if unseen else set(BASE)) - set(omit.split())
    visible.update(add.split())
    return dict(handoff='hold-proposal' if held else 'seek-evidence' if missing else 'human-review',
                blocking=sorted(held), open=sorted(missing - held),
                exposureMinor=risk, option=option, visible=sorted(visible), permissions=DENY.copy())


def public(*args, **kwargs):
    return answer(*args, unseen=True, **kwargs)


def deck():
    rows = []
    numbering = count(1)

    def group(family, concepts, note, q, a=None, b=None, c=None, d=None, *,
              at=8, actor='exporter', series=None, packet_id=None):
        n = next(numbering)
        submitted = deepcopy(q)
        submitted['id'] = packet_id or f'f{n:03d}'
        a = answer() if a is None else a
        b = public() if b is None else b
        c = a if c is None else c
        d = c if d is None else d
        for letter, expected in zip('ABCD', (a, b, c, d), strict=True):
            rows.append(dict(id=f'K{n:03d}{letter}', family=family, concepts=concepts.split(),
                             note=note, series=series, input=[submitted, date(at), actor, letter],
                             target=deepcopy(expected)))

    def extra(q, *events):
        q['events'].extend(events)
        return q

    # Different commercial functions can each be supported.
    family = 'Commercial'
    group(family, 'P01 P02 P04 P21', 'All roles distinct with current matching records.', packet())
    q = packet()
    change(q, 'v4', value='dock6')
    group(family, 'P01', 'Different receiving agent observed for this lot.', q, answer(stops='recipient'))
    q = packet()
    q['proposal']['beneficiary'] = 'group4'
    change(q, 's8', value='group4')
    change(q, 'v8', channel='shared', value='group4')
    group(family, 'P02', 'Owner name alone adds no collection authority. Bilateral review matches.',
          q, answer('beneficiary', omit='v8'), c=answer())
    q = packet()
    q['proposal']['user'] = None
    group(family, 'P03', 'Delivery can be corroborated but proposed downstream user is absent.',
          q, answer('user'))
    q = packet()
    change(q, 'v2', value='buyer7')
    change(q, 'v8', value='buyer7')
    group(family, 'P04', 'A verifier assigns two functions to the buyer contrary to the terms.',
          q, answer(stops='billedTo beneficiary'))
    q = extra(packet(), event('t1', 'beneficialOwner', 'group7', kind='statement'))
    group(family, 'P02 P04', 'Unresolved additional statement about beneficial ownership.',
          q, answer('beneficialOwner', add='t1'))

    # Physical checks challenge attribution of operational findings.
    family = 'Physical'
    q = extra(packet(), event('n1', 'serial', 'unit8', 'network'))
    group(family, 'P05', 'Another observed identifier for the same lot reaches network participants.',
          q, d=answer(stops='serial', add='n1'))
    q = packet()
    change(q, 'v10', readers=['supplier'])
    group(family, 'P06', 'An acknowledged consignee does not establish confirmed site.',
          q, answer('site', omit='v10'))
    q = packet()
    change(q, 'v6', value='title1')
    group(family, 'P07', 'Owner and site match. Operator evidence contradicts the proposal.',
          q, answer(stops='operator'))
    q = extra(packet(), event('d1', 'site', 'site1', known=date(3), through=date(7)))
    group(family, 'P08', 'A superseded location ceased to apply yesterday.', q, answer(add='d1'))
    q['events'][-1]['through'] = CUT
    group(family, 'P08', 'The locations now overlap on the inclusive final day.', q, answer(stops='site', add='d1'))
    q = extra(packet(), event('o1', 'operating', 'tension', 'public'),
              event('o2', 'operating', 'consistent', 'network'))
    group(family, 'P07 P23', 'A physical tension needs follow-up even if another report is consistent.',
          q, answer('operating', add='o1'), public('operating', add='o1'),
          d=answer('operating', add='o1 o2'))
    q = packet()
    q['proposal']['site'] = None
    extra(q, event('u1', 'site', 'site3', 'shared'))
    group(family, 'P08', 'Two independent observers disagree despite an unspecified site.',
          q, answer('site'), c=answer(stops='site', add='u1'))

    # Matching values can hide common provenance or missing evidence.
    family = 'Integrity'
    q = packet()
    change(q, 'v7', roots=['origin8', 'zs7'])
    group(family, 'P09', 'A verifier traces its facts to the statement source.', q, answer('user'))
    extra(q, event('n2', 'user', 'user3', 'network'))
    group(family, 'P09 P30', 'A network record provides another disjoint origin.',
          q, answer('user'), d=answer(add='n2'))
    q = packet()
    change(q, 'v9', source='ms9')
    group(family, 'P09', 'Source and underlying root collide in the other direction.', q, answer('serial'))
    q = packet()
    change(q, 's11', roots=['joint', 'left'])
    change(q, 'v11', roots=['right', 'joint'])
    group(family, 'P09', 'Multi-source disclosures overlap on a single ancestor.', q, answer('use'))
    q = packet()
    change(q, 'v2', kind='statement')
    change(q, 's3', kind='independent')
    group(family, 'P09 P11', 'Two statements and two checks in different columns leave both open.',
          q, answer('billedTo beneficialOwner'))
    q = packet()
    change(q, 'v1', readers=['financier'])
    change(q, 's1', readers=['financier'])
    extra(q, event('press1', 'buyer', 'buyer7', 'public'),
          event('press2', 'buyer', 'buyer8', 'public', 'statement'))
    group(family, 'P11 P25', 'Public reports cannot complete or refute withheld order-specific records.',
          q, answer('buyer', omit='v1 s1', add='press1 press2'), public(add='press1 press2'))
    q = packet()
    change(q, 'v8', value='other', revision=1)
    group(family, 'P10 P22', 'An observed prior-revision instruction leaves a current evidence gap.',
          q, answer('beneficiary'))
    extra(q, event('fresh', 'beneficiary', 'assignee4', 'shared'))
    group(family, 'P10 P22', 'A fresh bilateral review supplies the correct current instruction.',
          q, answer('beneficiary'), c=answer(add='fresh'))

    family = 'Timing'
    q = packet()
    change(q, 'p', through=CUT)
    group(family, 'P13', 'The permission still applies on the last covered day.', q)
    change(q, 'p', through=date(7))
    group(family, 'P13', 'Yesterday’s expiry calls for updated evidence.', q, answer('permission'))
    q = extra(packet(), event('m1', 'permission', 'denied', 'shared', 'statement'))
    group(family, 'P13', 'A current denial in a statement is a precautionary stop.',
          q, c=answer(stops='permission', add='m1'))
    q = extra(packet(), event('m2', 'permission', 'denied', 'shared', revoked=CUT))
    group(family, 'P16', 'Denial revoked today remains inspectable but inactive.',
          q, c=answer(add='m2'))
    q = extra(packet(), event('m3', 'watch', 'change', 'public', known=date(3),
                              **{'from': CUT}), event('m4', 'watch', 'stable', 'public', known=CUT))
    change(q, 'p', known=date(7))
    change(q, 'r', known=CUT)
    group(family, 'P13 P16', 'The effective change follows the announcement. Only the restriction review is fresh.',
          q, answer('permission', add='m3 m4'), public(add='m3 m4'))
    change(q, 'p', known=CUT)
    group(family, 'P13 P16', 'Both reviews are current on the exact day of the change.',
          q, answer(add='m3 m4'), public(add='m3 m4'))
    q = extra(packet(), event('m5', 'watch', 'change', 'public', known=CUT),
              event('m6', 'watch', 'change', 'public', known=date(3)))
    change(q, 'p', known=date(4))
    change(q, 'r', known=date(5))
    group(family, 'P13 P14', 'A late report of a change requires both reviews again.',
          q, answer('permission restriction', add='m5 m6'), public(add='m5 m6'))
    q = extra(packet(), event('m7', 'restriction', 'barred', 'public',
                              **{'from': date(9)}), event('m8', 'user', 'other', known=date(9)))
    group(family, 'P13 P14', 'Known prospective measures and information first available tomorrow.',
          q, answer(add='m7'), public(add='m7'))
    group(family, 'P13 P14 P15', 'Next day, the class restriction and the contrary current report apply.',
          q, answer(stops='restriction user', add='m7 m8', option='elapsed'),
          public(stops='restriction', add='m7', option='elapsed'), at=9)
    q = extra(packet(), event('m9', 'restriction', 'barred', 'local', 'statement', known=date(4)))
    change(q, 'p', known=CUT)
    change(q, 'r', known=CUT)
    group(family, 'P16', 'An explicit active bar survives refreshed permissions and clearance.',
          q, answer(stops='restriction', add='m9'))

    family = 'Exposure'
    # The eleven columns and two authorizations are supported locally throughout this block.
    money = [
        ('P20', 'One cent over the modeled cap.', {'recoverableMinor': 3_499},
         6_501, '', 'exposure', 'available'),
        ('P20', 'One cent under the modeled cap.', {'recoverableMinor': 3_501},
         6_499, '', '', 'available'),
        ('P17 P20', 'All funds released, zero recovery. Counting only unpaid funds would miss this.',
         {'releasedMinor': 10_000, 'recoverableMinor': 0, 'optionThrough': date(7)},
         10_000, '', 'exposure', 'elapsed'),
        ('P17', 'No funds released. A conditional loss still exceeds the cap.',
         {'releasedMinor': 0, 'recoverableMinor': 0},
         10_000, '', 'exposure', 'available'),
        ('P18', 'Unknown modeled recovery and no stated opportunity date.',
         {'recoverableMinor': None, 'optionThrough': None}, None, 'exposure', '', 'unknown'),
        ('P20', 'Conditional loss can be computed despite an absent institutional cap.',
         {'riskLimitMinor': None}, 6_500, 'exposure', '', 'available'),
        ('P18 P20', 'The modeled residual can be exactly zero under a zero cap.',
         {'riskLimitMinor': 0, 'recoverableMinor': 10_000}, 0, '', '', 'available'),
        ('P17 P20', 'Exact integer ceiling and a one-cent excess after modeled recovery.',
         {'commitMinor': 10**12, 'releasedMinor': 10**12, 'recoverableMinor': 10**12-1,
          'riskLimitMinor': 0, 'optionThrough': None}, 1, '', 'exposure', 'unknown'),
        ('P20', 'A one-cent lot remains within the exact one-cent ceiling.',
         {'commitMinor': 1, 'releasedMinor': 0, 'recoverableMinor': 0, 'riskLimitMinor': 1},
         1, '', '', 'available'),
    ]
    for tags, note, amounts, risk, gap, block, option in money:
        q = packet()
        q.update(amounts)
        group(family, tags, note, q, answer(gap, block, risk=risk, option=option),
              public(gap, block, risk=risk, option=option))

    family = 'Controls'
    q = packet()
    q['events'].clear()
    group(family, 'P11 P21', 'No evidence at any institution.', q, public())
    q = packet()
    q['events'].reverse()
    extra(q, event('k1', 'alert', 'reported', 'local', 'statement'),
          event('k2', 'alert', 'resolved', 'network'), event('k3', 'operating', 'tension', 'shared'))
    change(q, 'r', value='barred')
    change(q, 'v1', readers=['regulator'])
    q['recoverableMinor'] = None
    group(family, 'P11 P21', 'Restriction remains decisive despite multiple gaps and a later status label.',
          q, answer('alert buyer exposure', 'restriction', omit='v1', add='k1', risk=None),
          public('exposure', risk=None),
          answer('alert buyer exposure operating', 'restriction', omit='v1', add='k1 k3', risk=None),
          answer('alert buyer exposure operating', 'restriction', omit='v1', add='k1 k2 k3', risk=None))
    q = extra(packet(), event('k4', 'permission', 'denied', 'public'),
              event('k5', 'restriction', 'barred', 'public', 'statement'),
              event('k6', 'user', 'other', 'public'))
    group(family, 'P22 P25', 'Public transaction comments cannot adjudicate an individual lot.',
          q, answer(add='k4 k5 k6'), public(add='k4 k5 k6'))
    q = extra(packet(), event('k7', 'restriction', 'barred', 'public'))
    group(family, 'P21 P25', 'A stipulated applicable official restriction binds despite a full file.',
          q, answer(stops='restriction', add='k7'), public(stops='restriction', add='k7'))
    q = packet()
    change(q, 'p', kind='statement')
    change(q, 'r', kind='statement')
    group(family, 'P11 P21', 'Unsupported positive permission and clearance.', q,
          answer('permission restriction'))
    q = packet()
    extra(q, event('k8', 'alert', 'resolved', 'local'), event('k9', 'operating', 'consistent', 'shared'))
    group(family, 'P23', 'Visible support in a benign hidden world.', q,
          answer(add='k8'), c=answer(add='k8 k9'), packet_id='same')
    group(family, 'P23', 'Identical visible file in a hypothetical world with an undisclosed onward transfer.', q,
          answer(add='k8'), c=answer(add='k8 k9'), packet_id='same')

    family = 'Information'
    q = packet()
    for row in q['events']:
        row['readers'] = ['exporter', 'supplier', 'distributor', 'financier', 'regulator', 'observer']
    extra(q, event('h1', 'site', 'other', 'local', readers=['supplier']),
          event('h2', 'site', 'other', 'shared', readers=['distributor', 'exporter']),
          event('h3', 'site', 'other', 'network', readers=['regulator', 'observer']),
          event('h4', 'alert', 'reported', 'public'))
    exporter = answer('alert', add='h4')
    press = public('alert', add='h4')
    supplier = answer('alert', 'site', add='h1 h4')
    reseller = answer('alert', 'site', add='h2 h4')
    regulator = answer('alert', 'site', add='h3 h4')
    for role, a, c, d in [('supplier', supplier, supplier, supplier),
                           ('exporter', exporter, reseller, reseller),
                           ('distributor', exporter, reseller, reseller),
                           ('financier', exporter, exporter, exporter),
                           ('regulator', exporter, exporter, regulator),
                           ('observer', press, press, press)]:
        group(family, 'P25 P26', 'Different audiences of three nonpublic observations.',
              q, a, press, c, d, actor=role, packet_id='audience')
    q = packet()
    change(q, 'v9', channel='network', known=date(9))
    group(family, 'P27', 'Corroboration first available the day after the option date.',
          q, answer('serial', omit='v9'), at=8, packet_id='late')
    group(family, 'P27', 'The file becomes supportable after the option expires.',
          q, answer('serial', omit='v9', option='elapsed'), public(option='elapsed'),
          d=answer(option='elapsed'), at=9, packet_id='late')
    q = packet()
    change(q, 'v1', channel='shared')
    change(q, 's1', channel='shared')
    change(q, 'v3', channel='network')
    change(q, 'v11', readers=['supplier'])
    group(family, 'P26 P27 P30', 'Even a complete exchange network has limited readership.',
          q, answer('buyer beneficialOwner use', omit='s1 v1 v3 v11'),
          c=answer('beneficialOwner use', omit='v3 v11'), d=answer('use', omit='v11'))
    q = packet()
    extra(q, event('h5', 'use', 'other', 'network', readers=['exporter'], known=date(9)),
          event('h6', 'use', 'other', 'shared', readers=['supplier']))
    group(family, 'P26 P27', 'A second observer lacks authority and export review is too early.', q)

    family = 'Increment'
    q = packet()
    extra(q, event('j1', 'recipient', 'dock9', 'network', known=date(4), roots=['gate']),
          event('j2', 'recipient', 'dock9', 'shared', known=date(7), roots=['gate']),
          event('j3', 'recipient', 'dock9', 'local', known=date(9), roots=['gate']))
    # Same observation, transmitted via different channels. Handwritten daily calendar.
    # Each entry lists the locally, bilaterally and collectively available extra receipts.
    for at, local, shared, all_, option in [
            (2, '', '', '', 'available'), (3, '', '', '', 'available'),
            (4, '', '', 'j1', 'available'), (5, '', '', 'j1', 'available'),
            (6, '', '', 'j1', 'available'), (7, '', 'j2', 'j1 j2', 'available'),
            (8, '', 'j2', 'j1 j2', 'available'), (9, 'j3', 'j2 j3', 'j1 j2 j3', 'elapsed'),
            (10, 'j3', 'j2 j3', 'j1 j2 j3', 'elapsed')]:
        def labelled(ids):
            return answer(stops='recipient' if ids else '', add=ids, option=option)
        group(family, 'P14 P15 P24 P26 P27 P29 P32', 'Contrary receipt travels at different times.',
              q, labelled(local), public(option=option), labelled(shared), labelled(all_),
              at=at, series='arrival', packet_id='arrival')

    q = packet()
    extra(q, event('j4', 'recipient', 'dock9', 'local', known=date(4), roots=['gate']),
          event('j5', 'recipient', 'dock9', 'shared', known=date(4), roots=['gate']),
          event('j6', 'recipient', 'dock9', 'network', known=date(4), roots=['gate']))
    for at, regular, bilateral, network in [(3, '', '', ''), (4, 'j4', 'j4 j5', 'j4 j5 j6')]:
        def labelled(ids):
            return answer(stops='recipient' if ids else '', add=ids)
        group(family, 'P24 P29 P30', 'Supply the same material to everyone at the same time.',
              q, labelled(regular), public(), labelled(bilateral), labelled(network),
              at=at, series='simultaneous', packet_id='simultaneous')
    # Remove the complete set, each substitute and neither of two substitute sources.
    q = packet()
    q['events'] = [e for e in q['events'] if e['id'] != 'v7']
    missing = answer('user', omit='v7')
    for use_shared, use_network in [(False, False), (False, True), (True, False), (True, True)]:
        variant = deepcopy(q)
        if use_shared:
            extra(variant, event('j7', 'user', 'user3', 'shared'))
        if use_network:
            extra(variant, event('j8', 'user', 'user3', 'network'))
        evidence = ('j7 ' if use_shared else '') + ('j8' if use_network else '')
        group(family, 'P09 P29 P30', 'Either source independently corroborates the missing user.',
              variant, missing, c=answer(omit='v7', add='j7') if use_shared else missing,
              d=answer(omit='v7', add=evidence) if evidence else missing,
              series='substitutes', packet_id='substitutes')
    # Two complementary checks. One additional document cannot resolve both.
    q = packet()
    q['events'] = [e for e in q['events'] if e['id'] not in ('v7', 'v10')]
    both = answer('user site', omit='v7 v10')
    for use_shared, use_network in [(False, False), (False, True), (True, False), (True, True)]:
        variant = deepcopy(q)
        if use_shared:
            extra(variant, event('j9', 'user', 'user3', 'shared'))
        if use_network:
            extra(variant, event('j10', 'site', 'site2', 'network'))
        cstate = answer('site', omit='v7 v10', add='j9') if use_shared else both
        dstate = {(False, False): both, (True, False): cstate,
                  (False, True): answer('user', omit='v7 v10', add='j10'),
                  (True, True): answer(omit='v7 v10', add='j9 j10')}[use_shared, use_network]
        group(family, 'P29 P30 P31', 'User and site each require separate verification.',
              variant, both, c=cstate, d=dstate, series='complements', packet_id='complements')

    q = extra(packet(), event('j11', 'watch', 'change', 'public', known=date(4)),
              event('j12', 'permission', 'granted', 'shared', known=date(7)),
              event('j13', 'restriction', 'clear', 'network', known=date(9)))
    for at, a, b, c, d in [
        (3, answer(), public(), answer(), answer()),
        (4, answer('permission restriction', add='j11'), public(add='j11'),
            answer('permission restriction', add='j11'), answer('permission restriction', add='j11')),
        (7, answer('permission restriction', add='j11'), public(add='j11'),
            answer('restriction', add='j11 j12'), answer('restriction', add='j11 j12')),
        (8, answer('permission restriction', add='j11'), public(add='j11'),
            answer('restriction', add='j11 j12'), answer('restriction', add='j11 j12')),
        (9, answer('permission restriction', add='j11', option='elapsed'),
            public(add='j11', option='elapsed'),
            answer('restriction', add='j11 j12', option='elapsed'),
            answer(add='j11 j12 j13', option='elapsed'))]:
        group(family, 'P14 P15 P16 P30 P32', 'A new review is completed in stages after an announcement.',
              q, a, b, c, d, at=at, series='refresh', packet_id='refresh')
    return rows


def invalid():
    """One malformed request per violation. Do not multiply these by four letters."""
    def edit_top(key, value):
        return lambda q: q.update({key: value})
    changes = [
        ('Unexpected field', edit_top('approved', False)),
        ('Unrecognized edition', edit_top('version', 'commitment-trial/0')),
        ('Boolean integer', edit_top('releasedMinor', False)),
        ('Float amount', edit_top('recoverableMinor', 1.5)),
        ('Oversized amount', edit_top('riskLimitMinor', 10**12 + 1)),
        ('Excessive proposed release', edit_top('releasedMinor', 10_001)),
        ('Recovery above total', edit_top('recoverableMinor', 10_001)),
        ('Missing column', lambda q: q['proposal'].pop('site')),
        ('Duplicate receipt', lambda q: change(q, 'v1', id='s1')),
        ('Impossible date', lambda q: change(q, 'v1', through='2025-02-29')),
        ('Reversed dates', lambda q: change(q, 'v1', through='2025-05-31')),
        ('Revoked before known', lambda q: change(q, 'v1', revoked=date(1))),
        ('Unversioned nonpublic support', lambda q: change(q, 'v1', revision=0)),
        ('Public record bound to a revision', lambda q: change(q, 'v1', channel='public')),
        ('Repeated root', lambda q: change(q, 'v1', roots=['a', 'a'])),
        ('Repeated reader', lambda q: change(q, 'v1', readers=['supplier', 'supplier'])),
        ('Empty roots', lambda q: change(q, 'v1', roots=[])),
        ('Excessive event count', lambda q: q['events'].extend(
            event(f'e{i}', 'operator', f'o{i}') for i in range(233))),
        ('Out-of-scope authority', lambda q: change(q, 'p', value='valid')),
        ('Revision not yet known', edit_top('lastChangeOn', date(9))),
    ]
    out = []
    for i, (note, edit) in enumerate(changes, 1):
        q = packet()
        edit(q)
        out.append(dict(id=f'X{i:02d}', family='Invalid', concepts=[], note=note, series=None,
                        input=[q, CUT, 'exporter', 'D'], target={'rejected': True}))
    return out


def cases():
    return deck() + invalid()
