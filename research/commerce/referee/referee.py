"""Independent offline read of a fixed commit. Does not import the tested package."""
from collections import Counter,defaultdict
from datetime import date,datetime,timedelta,timezone
from fractions import Fraction as F
from pathlib import Path
from subprocess import check_output
import csv,gzip,io,json,lzma

ROOT=Path(__file__).resolve().parents[3]
REV='799d64994b53ebef20b19a8a875a3dc1a9650b92'
def raw(f):
    d=check_output(['git','-C',str(ROOT),'show',REV+':research/commerce/'+f])
    if f.endswith('.xz'):
        return lzma.decompress(d)
    if f.endswith('.gz'):
        return gzip.decompress(d)
    return d
def read(f):
    return json.loads(raw(f))
def idx(arr,id='id'):
    d={i[id]:i for i in arr}
    assert len(d)==len(arr)
    return d

def routes():
    """Filter on the explicit deadline field common to all four submitted forms."""
    key=idx(list(csv.DictReader(io.StringIO(raw('counterfactual-test/key.tsv').decode()),delimiter='\t')),'key')
    wse=idx(read('counterfactual-test/first.json.xz')['observations'])
    desk=idx(read('counterfactual-test/worksheet.json.xz'))
    assert len(key)==344 and key.keys()==wse.keys()==desk.keys()
    groups=defaultdict(dict)
    for name,case in key.items():
        for implementation in (wse,desk):
            assert implementation[name]['input']==case['inputSha256']
            recorded=implementation[name]['first']
            if case['handoff']=='reject':
                assert recorded.get('rejection') and 'answer' not in recorded
                continue
            answer=recorded['answer']
            for field in ('handoff','option'):
                assert answer[field]==case[field]
            for field in ('blocking','open'):
                assert sorted(answer[field])==sorted(case[field].split())
            assert answer['exposureMinor']==(None if case['riskCents']=='None' else int(case['riskCents']))
            assert len(answer['visible'])==int(case['visibleCount'])
            assert len(answer['permissions'])==4 and all(x is False for x in answer['permissions'].values())
        if case['handoff']!='reject':
            groups[name[:-1]][name[-1]]=case
    assert len(groups)==81
    for g in groups.values():
        assert set(g)==set('ABCD')
        assert len({(x['option'],x['actor'],x['date']) for x in g.values()})==1
    H,Q,R='hold-proposal','seek-evidence','human-review'
    changes=Counter()
    for status in ('available','elapsed','unknown'):
        filtered={i:g for i,g in groups.items() if g['A']['option']==status}
        bymode=[[sum(g[c]['handoff']==x for g in filtered.values()) for x in (H,Q,R)] for c in 'ABCD']
        switches={i:(g['A']['handoff'],g['D']['handoff']) for i,g in filtered.items() if g['A']['handoff']!=g['D']['handoff']}
        print('Submitted decisions',status,len(filtered),'A / B / C / D [hold, seek, refer]',bymode)
        print('A to D changed',Counter(switches.values()))
        changes.update(switches.values())
        if status=='available':
            assert len(filtered)==73 and [r[2] for r in bymode]==[24,0,25,24]
            assert Counter(switches.values())=={(Q,R):7,(R,H):7,(Q,H):4}
        elif status=='elapsed':
            assert len(filtered)==6 and switches=={'K055':(Q,R),'K081':(Q,R)}
        else:
            assert len(filtered)==2 and not switches
    assert changes=={(Q,R):9,(R,H):7,(Q,H):4}
    assert all(groups['K%03d'%i]['D']['handoff']==H and groups['K%03d'%i]['A']['handoff']==R for i in range(60,65))

def roles():
    old,new=[idx(read(f'role-join/{e}.json.gz')['observations'],'name') for e in ('first','revised')]
    assert old.keys()==new.keys() and len(old)==117
    for level in ('role','principal'):
        diffs=Counter()
        for k in old:
            a,b=(r[k][level] for r in (old,new))
            if 'error' in a:
                assert a['error']==b['error']=='ValueError'
                continue
            for r in [a,b]:
                assert all(v is False for v in r['permissions'].values())
            if a['handoff']!=b['handoff']:
                diffs[(a['handoff'],b['handoff'])]+=1
        counts=Counter(row[level].get('handoff','reject') for row in new.values())
        print('Independent build comparison',level,diffs,'after',counts)
        assert counts['reject']==9 and counts['hold-proposal']==(57 if level=='role' else 58)
        assert counts['human-review']==(24 if level=='role' else 22)
        assert sum(diffs.values())==(39 if level=='role' else 38)
        assert all(pair[1]=='hold-proposal' for pair in diffs)
        assert old['direct-F'][level]['handoff']=='human-review' and new['direct-F'][level]['handoff']=='hold-proposal'

def clocks():
    timeline=read('nvidia/timeline.json')
    rows=idx(timeline['events'])
    sources=idx(read('nvidia/sources.json')['sources'])
    assert len(rows)==78
    for r in rows.values():
        assert r['publicOn']==max(sources[e['source']]['publicOn'] for e in r['evidence'])
    direct={k:rows[k]['eventDate'] for k in ('aug22-notice','oct23-accelerated','h20-notice','h20-duration')}
    overrides=read('replay/annotations.json')
    claims=idx([x for topic in ('controls','critique','upstream','downstream','environment','finance','findings') for x in read('nv-'+topic+'/ecosystem.json')])
    assert len(claims)==382 and not (claims.keys()&rows.keys())
    for id,patch in overrides.items():
        assert patch.get('known',claims[id]['known'])>=claims[id]['known']
        claims[id].update(patch)
    public={k:x['publicOn'] for k,x in rows.items()}|{k:x['known'] for k,x in claims.items()}
    first,last=timeline['start'],timeline['cutoff']
    marks={first,last,*public.values(),*direct.values()}
    days=marks|{(date.fromisoformat(d)-timedelta(days=1)).isoformat() for d in marks}
    days=sorted(d for d in days if first<=d<=last)
    obs={day:frozenset(k for k,v in public.items() if v<=day) for day in days}
    inputs=[(obs[d],frozenset(k for k,s in direct.items() if s<=d)) for d in days]
    added=[(d,tuple(k for k,v in direct.items() if v<=d<public[k])) for d in days if any(v<=d<public[k] for k,v in direct.items())]
    assert (len(days),len(set(obs.values()))-1,len(days)*6*4)==(314,174,7536)
    print('Grid',len(days),'distinct public-only states',len(set(obs.values())),'direct+public states',len(set(inputs)))
    print('Sample with not-yet-public direct observations',added)
    assert all(v is False for v in (any(x['known']>last for x in claims.values()),))
    for l,r,gap in [('2024-12-12','2025-04-09',118),('2025-01-30','2025-04-09',69),('2025-01-30','2025-04-15',75),('2025-07-31','2026-01-13',166),('2025-08-27','2026-01-13',139)]:
        assert (date.fromisoformat(r)-date.fromisoformat(l)).days==gap
    assert datetime.fromisoformat('2025-04-15T21:22:59+00:00').astimezone(timezone(timedelta(hours=8))).isoformat()=='2025-04-16T05:22:59+08:00'

if __name__=='__main__':
    routes()
    roles()
    clocks()
