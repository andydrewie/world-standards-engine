"""Private conventional review of selected fictional rows. No link to product modules or key."""
from datetime import date, datetime
from hashlib import sha256
import json
import re


EVENT = '2026-06-04'
LIMIT = 100_000_000
LATEST = '2026-05-27T12:00'
BOTH = ('title', 'insurance-file', 'installation-certificate')
STANDARD = ('coverage', 'delivery', 'power', 'power-contract', 'independent-d')
TEST = ('testing-certificate',)
DUE = dict(completion='2026-07-06', report='2026-07-06', rack='2026-08-03')
DENIED = dict(approve=False, authorize=False, execute=False, publish=False)


def require(test):
    if not test:
        raise ValueError('malformed synthetic record')


def exact(row, names):
    require(type(row) is dict and set(row) == set(names.split()))


def unique(pairs):
    require(len(dict(pairs)) == len(pairs))
    return dict(pairs)


def rows(items, cap, fields, token=r'[A-Z][A-Z0-9]{0,19}'):
    require(type(items) is list and len(items) <= cap)
    identifiers = set()
    for item in items:
        exact(item, fields)
        key = item['id']
        require(type(key) is str and re.fullmatch(token, key) and key not in identifiers)
        identifiers.add(key)
    return identifiers


def calendar_day(v, lo='2026-03-31', hi='2026-12-31'):
    require(type(v) is str and lo <= v <= hi and date.fromisoformat(v).isoformat() == v)


def usd(x, minimum=1):
    require(type(x) is int and minimum <= x <= 10**12)


def read(raw):
    require(len(raw.encode()) <= 2_000_000)
    packet = json.loads(raw, object_pairs_hook=unique)
    exact(packet, 'version statements draw')
    require(packet['version'] == 'borrowing-file/1')
    d = packet['draw']
    exact(d, 'version asOf drawn title route amountMinor clusters evidence')
    require(d['version'] == 'cluster-draw/1' and type(d['drawn']) is bool)
    calendar_day(d['asOf'], EVENT, '2026-08-31')
    require(d['route'] in ('ordinary','accepted') and d['title'] in ('credit-party','tax-holder'))
    usd(d['amountMinor'])
    clusters = rows(d['clusters'], 12, 'id priceMinor')
    require(clusters)
    for c in d['clusters']:
        usd(c['priceMinor'])
    rows(d['evidence'], 160, 'id field state happened known access')
    fields = BOTH + STANDARD + TEST + ('lien',) + tuple(DUE) + tuple('acceptance.'+i for i in clusters)
    for v in d['evidence']:
        require(v['access'] in ('review','private') and v['field'] in fields and v['state'] in ('yes','no'))
        calendar_day(v['happened'], EVENT if v['field'] in DUE else '2026-03-31')
        calendar_day(v['known'], v['happened'])
    rows(packet['statements'], 40, 'id kind value known access binding', r'[0-9A-Za-z][A-Za-z0-9_.-]{0,95}')
    for a in packet['statements']:
        require(a['access'] in ('review','private'))
        require(type(a['binding']) is str and re.fullmatch('[0-9a-f]{64}',a['binding']))
        calendar_day(a['known'])
        value = a['value']
        if a['kind'] in ('remaining','headroom'):
            usd(value,0)
        elif a['kind']=='lesser':
            require(type(value) is bool)
        else:
            require(a['kind']=='received' and type(value) is str and
                    re.fullmatch('[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}', value))
            calendar_day(value[:10], hi=min(EVENT,a['known']))
            require(datetime.fromisoformat(value).isoformat(timespec='minutes') == value)
    return packet


def fingerprint(draw):
    # Explicit alphabetical columns independent from JSON construction in the challenge.
    pairs = ['{"id":"%s","priceMinor":%d}' % (c['id'],c['priceMinor'])
             for c in sorted(draw['clusters'], key=lambda r:r['id'])]
    raw = ('{"amountMinor":%d,"clusters":[%s],"event":"2026-06-04","route":"%s",'
           '"title":"%s","version":"borrowing-file/1"}') % (
        draw['amountMinor'], ','.join(pairs), draw['route'], draw['title'])
    return sha256(raw.encode('ascii')).hexdigest()


def desk(stops, pending):
    return 'hold-proposal' if stops else 'seek-evidence' if pending else 'human-review'


def price(draw, cutoff):
    # First tab. The exercise assumes eligible purchases already on the books at the event.
    book = [f for f in draw['evidence'] if f['access']=='review' and
            f['happened'] <= EVENT and f['known'] <= cutoff]
    def entries(field):
        return {f['state'] for f in book if f['field']==field}
    normal = draw['route']=='ordinary'
    required = BOTH + (STANDARD if normal else TEST) + (('lien',) if draw['title']=='tax-holder' else ())
    stops = [f for f in required if 'no' in entries(f)]
    pending = [f for f in required if not entries(f)]
    accepted, unresolved = 0, 0
    for c in draw['clusters']:
        key = 'acceptance.'+c['id']
        checks = entries(key)
        if normal or checks=={'yes'}:
            accepted += c['priceMinor']
        elif checks!={'no'}:
            unresolved += c['priceMinor']
            if len(checks)==2:
                stops.append(key)
    total = accepted + unresolved
    if 10 * draw['amountMinor'] > 9 * total:
        stops.append('amount')
    elif 10 * draw['amountMinor'] > 9 * accepted:
        pending.append('amount')
    def cap(cents):
        return cents - (cents + 9)//10
    return dict(handoff=desk(stops,pending), blocking=stops, open=pending,
                confirmedPurchasesMinor=accepted, possiblePurchasesMinor=total,
                supportedMinor=cap(accepted), possibleMinor=cap(total)), 'no' in entries('coverage')


def terms(packet, cutoff):
    # Second tab. Keep independently verified stop columns even when another column is blank.
    d = packet['draw']
    prior, coverage_problem = price(d, cutoff)
    stops, pending = prior['blocking'][:], prior['open'][:]
    if coverage_problem and d['route']=='accepted':
        stops.append('actual-coverage')
    key = fingerprint(d)
    book = [a for a in packet['statements'] if a['access']=='review' and a['known']<=cutoff]
    def cell(field, required=True):
        source = [a for a in book if a['kind']==field]
        values = {a['value'] for a in source if a['binding']==key}
        if len(values)>1:
            stops.append(field+'-conflict')
        if required and (not values or any(a['binding']!=key for a in source)):
            pending.append(field)
        if len(values)==1:
            return next(iter(values))
        return None
    r, h, t = cell('remaining'), cell('headroom'), cell('received')
    n = d['amountMinor']
    if r is not None and n > r:
        stops.append('remaining')
    if h is not None and n > h:
        stops.append('headroom')
    if t is not None and t > LATEST:
        stops.append('late')
    minimum = min(LIMIT,r) if r is not None else None
    need_agreement = minimum is not None and n < minimum
    lesser = cell('lesser',need_agreement)
    if need_agreement and lesser is False:
        stops.append('minimum')
    supported = possible = ordinary = gap = basis = None
    if h is not None and r is not None:
        supported = min(r,h,prior['supportedMinor'])
        possible = min(r,h,prior['possibleMinor'])
        ordinary = (possible >= max(1,minimum))
        gap = max(0,minimum-supported)
        if 0 < minimum <= h:
            target = minimum + (minimum+8)//9
            basis = max(0,target-prior['confirmedPurchasesMinor'])
    return dict(handoff=desk(stops,pending), blocking=stops, open=pending, minimumMinor=minimum,
                supportedUpperMinor=supported, possibleUpperMinor=possible, ordinaryPossible=ordinary,
                floorGapMinor=gap, addedBaseMinor=basis, remaining=r, headroom=h, received=t,
                lesser=lesser, needsLesser=need_agreement, price=prior)


def filings(draw):
    # Third tab. Due dates fixed by the two stipulated bank-day rolls for this one example.
    result = {}
    for kind,due in DUE.items():
        if not draw['drawn'] or (draw['route']=='ordinary' and kind!='rack'):
            continue
        cutoff = draw['asOf']
        rows = [v for v in draw['evidence'] if v['access']=='review' and v['known']<=cutoff and v['field']==kind]
        yes = {(v['happened'],v['known']) for v in rows if v['state']=='yes'}
        dates = {p[0] for p in yes}
        neg = {v['happened'] for v in rows if v['state']=='no'}
        event,known = None,None
        if dates & neg:
            status = 'conflict'
        elif yes:
            event,known = min(yes)
            status = 'timely' if event<=due else 'late'
        else:
            status = 'pending' if cutoff<due else 'overdue' if cutoff>due else 'due'
        result[kind] = dict(dueOn=due,state=status,deliveredOn=event,knownOn=known,
                            knownAfterDue=(known>due if known else None))
    return result


def review(raw):
    packet = read(raw)
    return dict(original=terms(packet,EVENT),reconstructed=terms(packet,packet['draw']['asOf']),
                filings=filings(packet['draw']),permissions=DENIED.copy())
