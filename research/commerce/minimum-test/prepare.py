"""Manually labelled synthetic files. No evaluated code and no call to the worksheet."""
import csv
import hashlib
import io
import json
from copy import deepcopy

FLOOR = 100_000_000
DATE = '2026-06-04'
ASOF = '2026-07-09'
LATER = '2026-06-05'
ON = '2026-05-27T12:00'
LATE = '2026-05-27T12:01'
N = 'no'
Y = 'yes'
KEYS = 'minimumMinor supportedUpperMinor possibleUpperMinor ordinaryPossible floorGapMinor addedBaseMinor'.split()
# Explicitly keyed financial answers. No loan formula is used here.
BANDS = {
    'eq': (100000000,100000000,100000000,True,0,0),
    'plus': (100000000,100000001,100000001,True,0,0),
    'below': (100000000,99999999,99999999,False,1,1),
    'old': (100000000,90000000,90000000,False,10000000,11111112),
    'partial': (100000000,90000000,108000000,True,10000000,11111112),
    'all': (100000000,108000000,108000000,True,0,0),
    'rest': (90000000,90000000,90000000,True,0,0),
    'restless': (89999999,89999999,89999999,True,0,0),
    'zeroR': (0,0,0,False,0,None),
    'zeroH': (100000000,0,0,False,100000000,None),
    'smallH': (100000000,99999999,99999999,False,1,None),
    'limited': (100000000,90000000,90000000,False,10000000,None),
    'nofloor': (None,None,None,None,None,None),
    'nocap': (100000000,None,None,None,None,None),
    'disputed': (100000000,0,90000000,False,100000000,111111112),
    'unit': (1,1,1,True,0,0),
    'large': (100000000,900000000000,900000000000,True,0,0),
    'smaller': (90000001,90000000,90000000,False,1,2),
}
ROUTE = {'H':'hold-proposal','Q':'seek-evidence','R':'human-review'}
KINDS = 'remaining headroom received lesser'.split()


def enc(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def signature(d):
    terms = dict(version='borrowing-file/1', event=DATE, amountMinor=d['amountMinor'], route=d['route'],
                 title=d['title'], clusters=sorted(d['clusters'], key=lambda c:c['id']))
    return hashlib.sha256(enc(terms).encode()).hexdigest()


def add(p, k, v, day=DATE, private=False, wrong=False):
    items = p['statements']
    binding = 'd'*64 if wrong else signature(p['draw'])
    items.append(dict(id='S'+str(len(items)+1), kind=k, value=v, known=day, binding=binding,
                      access='private' if private else 'review'))
    return items[-1]


def fact(p, field, state=Y, known=DATE, happened=DATE, private=False):
    rows = p['draw']['evidence']
    rows.append(dict(id='E'+str(len(rows)+1), field=field, state=state, known=known, happened=happened,
                     access='private' if private else 'review'))
    return rows[-1]


def file(n=FLOOR, p=111111112, rem=130000000, head=110000000, less=None, receipt=ON,
         ordinary=False, pair='', tax=False, omit=(), drawn=False):
    d = dict(version='cluster-draw/1', asOf=ASOF, route='ordinary' if ordinary else 'accepted',
             title='tax-holder' if tax else 'credit-party', drawn=drawn, amountMinor=n,
             clusters=[dict(id='L', priceMinor=p)], evidence=[])
    if pair:
        d['clusters'] = [dict(id='Z',priceMinor=20000000),dict(id='L',priceMinor=100000000)]
    packet = dict(version='borrowing-file/1', draw=d, statements=[])
    common = ['title','insurance-file','installation-certificate'] + (['lien'] if tax else [])
    direct = ['delivery','power','power-contract','coverage','independent-d']
    for f in common + (direct if ordinary else ['testing-certificate','acceptance.L']):
        if f not in omit:
            fact(packet, f)
    if pair in (Y,N):
        fact(packet,'acceptance.Z',pair)
    for k,v in zip(KINDS, (rem,head,receipt,less)):
        if v is not None:
            add(packet,k,v)
    return packet


def make():
    files, answers = [], []
    def record(reason, label='', band='eq', prior='R', packet=None, same='', **kwargs):
        ident = f'M{len(files)+1:02}'
        p = file(**kwargs) if packet is None else packet
        raw = p if isinstance(p,str) else enc(p)
        files.append(dict(id=ident, why=reason, request=raw))
        key = dict(id=ident, valid=bool(label), same=same)
        if label:
            pair = band.split('/')
            for idx, view in enumerate(('original','reconstructed')):
                numbers = BANDS[pair[0 if idx==0 else -1]]
                key[view] = dict(handoff=ROUTE[label[0 if idx==0 else -1]],
                                 prior=ROUTE[prior[0 if idx==0 else -1]], **dict(zip(KEYS,numbers)))
        answers.append(key)
        return ident

    base = record('Inclusive clock and exact supported floor', 'R')
    record('One cent more requested than exact price cap', 'H', prior='H', n=100000001)
    record('One more cent with adequate price', 'R', 'plus', n=100000001, p=111111113)
    record('One cent below floor without specific authority', 'Q', n=99999999)
    record('Below floor, specific negative finding', 'H', n=99999999, less=False)
    record('Below floor, specific agreement', 'R', n=99999999, less=True)
    record('One purchase cent below first sufficient basis, permitted lesser', 'R','below',
           n=99999999,p=111111111,less=True)
    record('Agreement cannot overcome price', 'H','below','H',p=111111111,less=True)
    record('One-million purchase only, agent finding missing', 'Q','old',pair=N,n=90000000)
    record('Accepted subset, smaller amount specifically refused', 'H','old',pair=N,n=90000000,less=False)
    record('Accepted subset, agreement settles amount only', 'R','old',pair=N,n=90000000,less=True)
    record('Remaining balance exactly requested, refusal irrelevant', 'R','rest',
           pair=N,n=90000000,rem=90000000,less=False)
    record('Remainder exceeds request by one cent', 'H','smaller', pair=N,n=90000000,rem=90000001,less=False)
    record('Remainder below request by one cent', 'H','restless',pair=N,n=90000000,rem=89999999,less=True)
    record('One-cent remainder exhausted', 'R','unit',n=1,p=2,rem=1,head=1)
    record('Zero balance excludes all positive cents', 'H','zeroR',rem=0,less=True)
    record('Zero headroom despite room on line', 'H','zeroH',head=0,less=True)
    record('Personal ceiling one cent below amount', 'H','smallH',head=99999999)
    record('Headroom alone is not entire remainder', 'H','limited',n=90000000,head=90000000,less=False)
    record('Specific agreement within low headroom', 'R','limited',n=90000000,head=90000000,less=True)
    record('Absent remaining balance may equal amount', 'Q','nofloor',n=90000000,rem=None,less=False)
    record('Missing headroom leaves exact floor open', 'Q','nocap',head=None)
    record('Insufficient headroom even if remainder unknown', 'H','nofloor',head=99999999,rem=None)
    record('Unknown balance cannot erase prior price stop', 'H','nofloor','H',n=100000001,rem=None)
    record('Largest accepted price and exact cap', 'R','large',n=900000000000,p=10**12,rem=10**12,head=10**12)
    record('Receipt minute just after cutoff', 'H',receipt=LATE)
    record('One minute early', 'R',receipt='2026-05-27T11:59')
    record('No receipt minute supplied', 'Q',receipt=None)
    record('Receipt at event cannot repair late notice', 'H',receipt='2026-06-04T23:59',less=True)
    packet = file(receipt=None)
    add(packet,'received',ON,LATER)
    record('Timely notice found after event', 'QR', packet=packet)
    packet = file(receipt=None)
    add(packet,'received',LATE,LATER)
    record('Late minute first known later', 'QH', packet=packet)
    packet = file()
    add(packet,'received','2026-05-26T12:00',LATER)
    record('Conflicting timely receipt minutes', 'RH', packet=packet)
    packet = file(n=90000000,pair=N,less=True)
    add(packet,'lesser',False,LATER)
    record('Conflicting lesser record after initial support', 'RH','old',packet=packet)
    packet = file(n=100000001,p=111111113,less=True)
    add(packet,'lesser',False)
    record('Conflicting lesser records above floor', 'H','plus',packet=packet)
    packet = file()
    add(packet,'remaining',120000000,LATER)
    record('Contradictory line amounts both individually sufficient', 'RH','eq/nofloor',packet=packet)
    packet = file()
    add(packet,'headroom',99000000)
    record('Contradictory headroom', 'H','nocap',packet=packet)
    packet = file()
    add(packet,'remaining',130000000)
    add(packet,'received',ON)
    record('Identical distinct attestations', 'R', packet=packet)
    packet = file(head=None)
    add(packet,'headroom',20000000,wrong=True)
    record('Misdirected amount cannot establish shortfall', 'Q','nocap',packet=packet)
    packet = file()
    add(packet,'headroom',0,wrong=True)
    record('Good cap plus unrelated bound adverse amount', 'Q',packet=packet)
    packet = file(n=99999999)
    add(packet,'lesser',True,wrong=True)
    record('Lesser agreement for another proposal', 'Q',packet=packet)
    packet = file()
    add(packet,'lesser',False,wrong=True)
    record('Irrelevant mismatched lesser statement', 'R',packet=packet)
    packet = file()
    packet['draw']['title']='tax-holder'
    fact(packet,'lien')
    record('Title changed, old signatures no longer bind', 'Q','nofloor',packet=packet)
    packet = file()
    packet['draw']['clusters'][0]['priceMinor']+=1
    record('Price revision invalidates signed line review', 'Q','nofloor',packet=packet)
    record('Missing title-holder priority', 'Q',prior='Q',tax=True,omit=('lien',))
    packet = file(tax=True)
    fact(packet,'lien',N,LATER)
    record('Priority disputed after complete first reading', 'RH', prior='RH',packet=packet)
    packet = file()
    fact(packet,'coverage',N)
    record('Independent contrary insurance record on accepted path', 'H', packet=packet)
    packet = file()
    fact(packet,'coverage')
    fact(packet,'coverage',N,LATER)
    record('Late information about contradictory event insurance', 'RH', packet=packet)
    packet = file()
    fact(packet,'coverage',N,LATER,LATER)
    record('Coverage changes after exposure date', 'R',packet=packet)
    record('Insurance certificate independently absent', 'Q',prior='Q',omit=('insurance-file',))
    record('Ordinary route still needs coverage', 'Q','all','Q',ordinary=True,pair='?',omit=('coverage',))
    packet = file(pair='?',ordinary=True)
    fact(packet,'acceptance.Z',Y)
    fact(packet,'acceptance.Z',N)
    record('Ordinary route unaffected by acceptance', 'R','all',packet=packet)
    record('Unknown second cluster can support ceiling only', 'Q','partial','Q',pair='?')
    packet = file(pair='?')
    fact(packet,'acceptance.Z',Y,LATER)
    record('Later-known eligibility alters price alone', 'QR','partial/all','QR',packet=packet)
    packet = file(pair=N,n=90000000,less=True)
    fact(packet,'acceptance.L',N,LATER)
    record('Withdrawn reliance on only accepted cluster', 'RH','old/disputed','RH',packet=packet)
    packet = file(pair=Y)
    packet['draw']['clusters'].reverse()
    packet['statements'].reverse()
    record('Cluster order differs from submission order', 'R','all',packet=packet)
    packet = file()
    fact(packet,'delivery',N)
    record('Unrelated ordinary-only field', 'R',packet=packet)
    packet = file()
    add(packet,'remaining',43424242422,private=True)['id']='SHADOWCAP'
    add(packet,'received',LATE,private=True)['id']='SHADOWTIME'
    fact(packet,'coverage',N,private=True)['id']='SHADOWPROOF'
    record('Private adverse rows hidden throughout', 'R',packet=packet,same=base)
    packet = file()
    add(packet,'headroom',43424242422,'2026-07-10')['id']='SHADOWLATER'
    fact(packet,'coverage',N,'2026-07-10')['id']='SHADOWFUTURE'
    record('Known after selected cutoff', 'R',packet=packet,same=base)
    packet = file(drawn=True)
    fact(packet,'completion',Y,'2026-07-06','2026-07-06')
    fact(packet,'report',Y,'2026-07-09','2026-07-06')
    record('Post-event proof separate from request', 'R',packet=packet)
    packet = file(drawn=True,less=False,n=99999999)
    fact(packet,'completion',N,'2026-07-08','2026-07-07')
    record('Stipulated occurrence is not clearance', 'H',packet=packet)
    packet = file()
    for i in range(37):
        add(packet,'headroom',110000000)
    packet['statements'][-1]['id'] = '9.' + 'a'*94
    record('Forty statements and longest wire token', 'R',packet=packet)
    add(packet,'remaining',130000000)
    record('Too many attestations',packet=packet)
    packet=file()
    packet['billing']='staff-note'
    record('No billing field exists in the exact grammar',packet=packet)
    for key,value,reason in [
        ('value',True,'Boolean balance'), ('value',-1,'Negative balance'), ('value',10**12+1,'Excessive balance'),
        ('value',1.0,'Floating cents'), ('binding','A'*64,'Uppercase digest'), ('binding','a'*63,'Short digest'),
        ('id','bad token','Non-wire identity'), ('known','2026-06-31','Impossible date'),
        ('known','2026-03-30','Before permitted period'), ('kind','limit','Unexpected statement kind')]:
        packet=file()
        packet['statements'][0][key]=value
        record(reason,packet=packet)
    record('Integer consent',packet=file(less=1))
    for value,reason in [('2026-05-27T12:00Z','Timezone suffix'), ('2026-05-27T24:00','Invalid hour'),
                         ('2026-05-27T12:00:00','Seconds'), ('2026-06-05T00:00','Post-event receipt')]:
        record(reason,packet=file(receipt=value))
    packet=file()
    packet['statements'][-1]['known']='2026-05-26'
    record('Known before receipt',packet=packet)
    packet=file()
    packet['statements'].append(deepcopy(packet['statements'][0]))
    record('Duplicate statement identity',packet=packet)
    packet=file()
    add(packet,'remaining',43424242422,private=True)['id']='SHADOW PRIVATE'
    record('Private invalid field must be rejected silently',packet=packet)
    packet=file()
    fact(packet,'acceptance.MISSING')
    record('Bad evidence reference in original draw',packet=packet)
    record('Duplicate nested member in raw JSON',packet=enc(file()).replace('"kind":"received"', '"kind":"received","kind":"received"'))
    return {'cases.jsonl':''.join(enc(x)+'\n' for x in files), 'key.jsonl':''.join(enc(x)+'\n' for x in answers)}


if __name__ == '__main__':
    print('This script defines the frozen generator. Grading checks its products in memory.')
