"""Verify selected contrast evidence from the sealed inputs and the first run only."""
import json
from adjudicate import check_files
from grade import load,canon,digest,VIEWS
from collections import Counter

def evidence():
    first,journal=check_files()
    raw=load('cases.json')
    sample={}
    def expect(ok,name):
        if not ok:
            raise ValueError('Broken contrast '+name)
    for a,b,mode in load('pairs.json'):
        name=a+'-'+b
        left,right=json.loads(raw[a]),json.loads(raw[b])
        A,B=journal[a],journal[b]
        if mode=='ordering':
            for key in ['evidence','clusters']:
                expect(left[key]!=right[key] and left[key]==list(reversed(right[key])),name)
                right[key].reverse()
        elif mode=='cutoff':
            expect(left['asOf']=='2026-06-05' and right['asOf']=='2026-06-04',name)
            right['asOf']=left['asOf']
            expect(A['originalHash']==B['originalHash'] and A['read']['original']==B['read']['original'],name)
            expect(A['read']['reconstructed']['handoff']=='human-review' and
                   B['read']['reconstructed']['handoff']=='seek-evidence',name)
        else:
            changed=[(x,y) for x,y in zip(left['evidence'],right['evidence']) if x!=y]
            expect(len(changed)==1,name)
            earlier,later=changed[0]
            expect((earlier['state'],later['state'])==('yes','no'),name)
            if mode=='future':
                expect(earlier['known']>left['asOf'] and earlier['access']=='review',name)
            else:
                expect(earlier['access']=='private',name)
            later['state']='yes'
        expect(left==right,name)
        same=all(A[k]==B[k] for k in ['outHash','errHash','rc'])
        expect(same==(mode!='cutoff'),name)
        sample[name]=dict(type=mode,sameStreamsAndStatus=same,equalOriginal=A['originalHash']==B['originalHash'])
    check={n:json.loads(raw[n]) for n in ['A01','A02','A05','A06','A09']}
    for u,v in [('A01','A02'),('A05','A06')]:
        expect(dict(check[u],amountMinor=91)==check[v] and check[u]['amountMinor']==90,u)
    for u,v in [('A01','A05'),('A02','A06'),('A01','A09')]:
        rows=check[v]['evidence']
        expect(dict(check[v],evidence=rows[:-2])==check[u],v)
        added=[(r['field'],r['state']) for r in rows[-2:]]
        want=[('acceptance.B','yes'),('acceptance.B','no')] if v=='A09' else [
            ('acceptance.B','no'),('acceptance.C','no')]
        expect(added==want and all(r['access']=='review' and
               r['known']==r['happened']=='2026-06-04' for r in rows[-2:]),v)
    table={}
    for n,(tag,cap) in dict(A01=('human-review',180),A02=('seek-evidence',180),
                            A05=('human-review',90),A06=('hold-proposal',90),
                            A09=('hold-proposal',180)).items():
        res=journal[n]['read']
        expect(all(res[frame]==dict(handoff=tag,supportedMinor=90,possibleMinor=cap)
                   for frame in VIEWS),n)
        table[n]=dict(request=check[n]['amountMinor'],**res['original'])
    malformed=[journal[k] for k,item in load('answers.json').items() if item.get('malformed')]
    expect(len(malformed)==97 and all(r['rc']==2 and r['outHash']==digest(b'') for r in malformed),'malformed')
    return dict(revision=first['revision'],pairs=sample,refusalContrasts=table,allMalformedExit2EmptyStdout=True)

if __name__=='__main__':
    print(json.dumps(evidence(),indent=2))
