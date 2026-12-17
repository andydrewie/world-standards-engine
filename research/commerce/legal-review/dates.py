"""Independent boundary challenges against the actual historical research desk. No operational checks."""
import json,sys,hashlib
from datetime import date, timedelta
from pathlib import Path
from review_paths import ROOT
sys.path.insert(0,str(ROOT))
from wse.commerce import history as h, desk, ecosystem, retrospect
NOTICE={
    'aug22-notice':('2022-08-26','2022-08-31'),
    'oct23-accelerated':('2023-10-23','2023-10-24'),
    'h20-notice':('2025-04-09','2025-04-15'),
    'h20-duration':('2025-04-14','2025-04-15')}
EVENTS={
    **{k:v[1] for k,v in NOTICE.items()},
    'h20-estimate':'2025-04-15','fy26-q1-charge':'2025-05-28',
    'h20-application':'2025-07-14','h20-license':'2025-08-27','fy26-h1-net':'2025-08-27',
    'h20-license-q3':'2025-11-19','h200-policy':'2026-01-15',
    'h200-license':'2026-02-25','h200-zero':'2026-05-20','h200-partial':'2026-08-26',
    'remote-notice':'2026-11-16','fy27-q3-hopper':'2026-11-17','remote-rule':'2026-11-19',
    'taiwan-warning':'2026-12-04','hearing-planned':'2026-12-04','counsel-testimony':'2026-12-07',
    'indictment-report':'2026-12-08','h200-close':'2026-12-09','taiwan-review':'2026-12-09',
    'hearing-held':'2026-12-10','dec26-technology':'2026-12-15'}
GRAPH={
    'FD-011':'2024-12-12','CT-037':'2025-01-30','CT-009':'2025-04-15',
    **{'FD-0'+str(i):'2026-01-13' for i in range(14,19)},
    'CT-039':'2026-03-12','FD-019':'2026-05-12','FD-020':'2026-05-12',
    'FD-007':'2026-05-22','FD-008':'2026-06-04','CT-015':'2026-08-14',
    'CT-019':'2026-11-19','CT-021':'2026-11-30','CT-023':'2026-12-01',
    'CT-026':'2026-12-04','CT-029':'2026-12-07','CT-030':'2026-12-08',
    'CT-031':'2026-12-08','CT-032':'2026-12-08','CT-034':'2026-12-09'}
TESTIMONY={'hearing-question':('2026-12-04','question-premise'),
        'shipment-testimony':('2026-12-07','witness-recollection'),
        'partner-notification':('2026-12-07','witness-recollection')}
SUPPLEMENT={'market':'2026-01-13','incentives':'2026-05-12'}
def prev(d):return (date.fromisoformat(d)-timedelta(days=1)).isoformat()
def check(condition,label):
    if not condition:raise ValueError(label)
def run():
    mat=h._data()
    cut=set([*EVENTS.values(),*GRAPH.values(),*SUPPLEMENT.values(),*[a for a,b in TESTIMONY.values()],*[a for a,b in NOTICE.values()]])
    cut.update([prev(d) for d in cut])
    cut.update(['2025-07-31','2026-12-17'])
    notice_checks=0
    def compare(d,expected,visible):
        for k,t in expected.items():
            check(visible.get(k)==(t if t<=d else None),(d,k,t,visible.get(k)))
    for d in sorted(cut):
        v=h.view(d,'observer','B',_material=mat)
        g=ecosystem.index(d,rows=mat[2])
        ev={r['id']:r['known'] for r in v['public']}
        graph={r['id']:r['known'] for r in g['links']}
        compare(d,EVENTS,ev)
        compare(d,GRAPH,graph)
        compare(d,SUPPLEMENT,{r['id']:r['publicBy'] for r in v['counterevidence']})
        compare(d,{k:a for k,(a,b) in TESTIMONY.items()},{r['id']:r['available'] for r in v['transcripts']})
        check(all(r['kind']==TESTIMONY[r['id']][1] for r in v['transcripts']),(d,'testimonial status'))
        check(set(v['ecosystem']['ids'])==set(graph),(d,'desk and graph'))
        check(all(row['known']<=d for row in v['context']+g['links']+v['public']),(d,'future row'))
        check(all(x['known']<=d for r in v['public'] for x in r['references']),(d,'future pointer'))
        # January 14 proclamation already specified the next day's covered-entry time.
        permitted=[('CR-021','JAN26','covered-entry','2026-01-15','2026-01-15T00:01:00-05:00')] if d=='2026-01-14' else []
        prospective=[tuple(r[k] for k in ['record','key','clock','referenceDay','stamp']) for r in v['sourceClocks'] if r['referenceDay']>d]
        check(prospective==permitted,(d,'prospective clock',prospective))
        check(set(v['fleetRecords'])==set(h.FLEET)&set(graph),(d,'fleet drift'))
        check(not v['evaluation']['noticeView'] and not any(v['permissions'].values()) and
              not any(g['permissions'].values()) and all(not r['maySatisfyTransaction'] for r in g['links']),(d,'permission'))
        if d not in {d1 for a,b in NOTICE.values() for d1 in (prev(a),a,prev(b),b)}:continue
        for who in desk.ROLE:
            for mode in h.MODES:
                w=h.view(d,who,mode,_material=mat)
                notice_checks+=1
                info=w['evaluation']
                actual={r['id']:(r['known'],r['publicRecord']) for r in info['noticeView']}
                expected={k:(a,k if b<=d else None) for k,(a,b) in NOTICE.items() if a<=d and mode!='B' and who in ['exporter','regulator']}
                check(actual==expected,(d,who,mode,actual,expected))
                check(w['public']==v['public'] and w['ecosystem']==v['ecosystem'],(d,who,mode,'public view drift'))
                check(info['shipmentDecision'] is info['estimatedSavings'] is info['actualIntervention'] is None,(d,'decision'))
    return dict(versions={m.__name__:hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest() for m in [h,desk,ecosystem,retrospect]},
        independentExpectations=dict(noticeVsPublic=NOTICE,filings=EVENTS,ecosystem=GRAPH,transcripts=TESTIMONY,retrospective=SUPPLEMENT),
        testedDays=sorted(cut),actorConditionSnapshots=notice_checks,result='consistent for these boundaries only',
        limit='Checks record exposure at source-day granularity. It cannot establish actual receipt, time-zone eligibility, institutional access, completeness or legal consequences.')
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
