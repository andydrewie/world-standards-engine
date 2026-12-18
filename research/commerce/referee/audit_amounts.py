"""Independent arithmetic on the same posted numerical inputs. No additional source joins."""
from referee import read, F, Counter
from datetime import date

def geographic():
    t=read('nv-downstream/tables.json')
    def column(k,c):
        r=t[k]
        vals={i:v[r['columns'].index(c)] for i,v in r['USDm'].items()}
        assert sum(x for i,x in vals.items() if i!='World')==vals['World']
        return vals
    def diff(v,w):
        assert v.keys()==w.keys()
        return {k:v[k]-w[k] for k in v}
    def change(b,h):
        assert b['World']==h['World'] and 'SG' not in h
        # Under common nonnegative weights, diagonal matches minimize switching.
        return b['World']-sum(min(v,b[k]+(b.get('SG',0) if k=='Other' else 0)) for k,v in h.items() if k!='World')
    billed=column('Q262','26H1')
    hq=diff(column('Q263','26M9'),column('Q263','26Q3'))
    assert hq==column('Q272','26H1')
    hq2=diff(hq,column('Q271','26Q1'))
    assert hq2==column('Q272','26Q2')
    assert (hq['CNHK']-billed['CNHK'],hq2['CNHK'],change(billed,hq))==(5353,3985,20589)
    print('FY26 H1 CNHK attribution difference',hq['CNHK']-billed['CNHK'],'Q2 headquarters',hq2['CNHK'])
    year=(column('K25','FY25'),column('K26','FY25'))
    q3=(column('Q253','25Q3'),column('Q263','25Q3'))
    m9=(column('Q253','25M9'),column('Q263','25M9'))
    q4=tuple(diff(y,m) for y,m in zip(year,m9))
    h1=tuple(diff(m,q) for m,q in zip(m9,q3))
    assert h1[0]==column('Q252','25H1')
    def figures(b,h):
        # Frechet cell bounds. Restricting to diagonal maximum forces any excess
        # over the non-Singapore residual into the Singapore row, in these tables.
        assert all(b[k]<=h[k] for k in ('US','TW','CNHK'))
        low=max(0,b['SG']+h['CNHK']-b['World'])
        high=min(b['SG'],h['CNHK'])
        forced=max(0,h['CNHK']-b['CNHK']-b['Other'])
        return change(b,h),low,high,forced
    rows=[figures(*p) for p in (h1,q3,q4)]
    print('FY25 rows [change, overlap min/max, forced floor at minimal change]',rows)
    assert figures(*year)==(27192,0,23684,65)
    assert tuple(map(sum,zip(*rows)))==(27192,0,23113,771)
    # Side check that rounded YTD and quarterly presentations can differ elsewhere.
    q1,q2,both=[column(e,c) for e,c in [('Q271','27Q1'),('Q272','27Q2'),('Q272','27H1')]]
    residual={k:v for k,v in diff(diff(both,q2),q1).items() if v}
    assert residual=={'Other':1,'World':1}
    print('FY27 H1 less Q1 less Q2 printed residuals',residual)

def economics():
    observed=read('experiments/observations.json')
    s=observed['daily']['scenes']
    adverse=['equal','receipt','tenant','unreported','withdrawal']
    sound=['circular','clean','clerical','missing']
    H,Q,R='hold-proposal','seek-evidence','human-review'
    for i,c in enumerate('ABCD'):
        x=[s[n]['exporter'][c] for n in adverse]
        y=[s[n]['exporter'][c] for n in sound]
        assert sum(r['decision']==H for r in x)==(1,0,3,4)[i]
        assert [sum(r['decision']==k for r in y) for k in (H,Q,R)]==[[0,2,2],[0,4,0],[1,0,3],[1,0,3]][i]
        if c in 'CD':
            assert all(r['movements'][0]['handoff']==R for r in x)
    assert [n for n in adverse if s[n]['exporter']['C']['decision']!=s[n]['exporter']['D']['decision']]==['withdrawal']
    assert s['withdrawal']['exporter']['D']['movements'][-1]['stops']==['restriction']
    assert s['withdrawal']['exporter']['D']['movements'][-1]['on']=='2025-06-06'
    v=read('value-audit/result.json')
    a,b=v['tenant']['intact'],v['earlyBilateral']
    assert (date.fromisoformat(a['C']['firstHold'])-date.fromisoformat(a['D']['firstHold'])).days==4
    assert b['C']==b['D'] and b['C']['sequence']==a['D']['sequence']=='RRRRHHHHH'
    assert a['D']['feeMinor']-b['C']['feeMinor']==8000
    print('Extra D hold at cutoff',s['withdrawal']['exporter']['D']['movements'][-1]['stops'],'expedited C prior to pricing extra speed',b['C'])
    args=observed['thresholds']['reference']['assumed']
    N,A,D,C,cap=100000,1000,800,250,500
    timely=F(N*args['access_bps'],10000)
    def cost(d):
        return F(args['fee'],100)+(timely-d)*F(args['false_bps'],10000)*args['days']*F(args['per_day'],100*N)
    def gross(d):
        return F(args['downside']*d*args['effectiveness_bps'],100*N*10000)
    def net(d):
        return gross(d)-cost(d)
    assert net(0)==-262 and net(500)==F('-11.80') and net(800)==F('138.32') and net(A)==F('238.40')
    assert -net(0)/(net(A)-net(0))==F(655,1251)
    assert net(D)/gross(D)==F('0.3458')
    # r is retained prior successes outside the 400 D successes. k is an actual
    # fee credit, never a second recovery and never a fee already sunk.
    def partial(r,k):
        return gross(D)+r-C-cost(D)+k
    assert partial(0,150)==F('38.32') and partial(100,150)==F('138.32')
    assert partial(31,80)<0<partial(32,80)
    for m in (A,cap):
        # Construct a witness for every possible r while preserving the entire incumbent.
        a=set(range(C))
        values=set()
        for r in range(min(C,m-int(gross(D)))+1):
            d=set(range(r,r+int(gross(D))))
            assert len(d|a)<=m and len(a-d)==r
            values.add(F(len(d-a))-cost(D))
            assert F(len(d-a))-cost(D)==partial(r,0)
        assert min(values)==F('-111.68') and max(values)==F('138.32' if m==A else '-11.68')
        print('Pool',m,'min/max USD per request retained at zero credit',float(min(values)),float(max(values)))
    assert max(min(gross(i),cap-C)-cost(i) for i in range(0,A+1,2))==F('-11.60')
    print('If only 500 addressable and 250 successes survive, best over all even d is -11.60.')
    print('If 80 dollars can be saved, retaining 32 successes outside D gives',float(partial(32,80)),'USD per request.')
if __name__=='__main__':
    geographic()
    economics()
