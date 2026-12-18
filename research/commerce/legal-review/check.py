"""Offline inspection audit. Default uses only this folder and Python's standard library."""
import argparse,hashlib,sys,json,re,subprocess,unicodedata
from pathlib import Path
from datetime import datetime,date
from zoneinfo import ZoneInfo
sys.dont_write_bytecode=True
BASE=Path(__file__).resolve().parent
EXPECT=[
 ('FR22','2022-21658','2022-10-07T11:15:00-04:00','2022-10-13',['2022-10-07','2022-10-12','2022-10-21']),
 ('FR23','2023-23055','2023-10-18T08:45:00-04:00','2023-10-25',['2023-11-17']),
 ('FR24','2024-07004','2024-03-29T16:15:00-04:00','2024-04-04',['2024-04-04']),
 ('HBM','2024-28270','2024-12-02T08:45:00-05:00','2024-12-05',['2024-12-02']),
 ('DIFF','2025-00636','2025-01-13T08:45:00-05:00','2025-01-15',['2025-01-13']),
 ('FABS','2025-00711','2025-01-15T08:45:00-05:00','2025-01-16',['2025-01-16']),
 ('POLICY','2026-00789','2026-01-13T16:15:00-05:00','2026-01-15',['2026-01-15']),
 ('DUTY','2026-01052','2026-01-16T11:15:00-05:00','2026-01-20',['2026-01-15']),
 ('REMOTE','2026-23529','2026-11-16T16:15:00-05:00','2026-11-19',['2026-11-19']),
 ('TECH','2026-25447','2026-12-11T14:00:00-05:00','2026-12-15',['2026-12-15'])]
def need(ok,why):
    if not ok:raise ValueError(why)
def h(b):return hashlib.sha256(b).hexdigest()
def read(k):return json.loads((BASE/k).read_bytes())
def norm(s):return ' '.join(unicodedata.normalize('NFKC',s).split())
def clock(x):
    d=datetime.fromisoformat(x['utc'].replace('Z','+00:00'))
    for k,tz in [('eastern','America/New_York'),('taipei','Asia/Taipei')]:
        need(d.astimezone(ZoneInfo(tz)).isoformat()==x[k],'clock conversion '+k)
    return d
def inspect(r):
    k=r['source']
    d=r['documentNumber']
    a,b=clock(r['filedAt']),clock(r['pdfUpdatedAt'])
    day=r['initialReviewDay']
    need(day==r['filedAt']['eastern'][:10] and a<=b and b.date()<=date.fromisoformat(r['publicationDate']),k+' PI sequence')
    need(r['filingType']=='special' and r['calendarDaysToPrint']==(date.fromisoformat(r['publicationDate'])-date.fromisoformat(day)).days>0,k+' date distance')
    need(r['metadata']['url']=='https://www.federalregister.gov/api/v1/public-inspection-documents/'+d+'.json',k+' metadata URL')
    need(r['inspection']['url']=='https://public-inspection.federalregister.gov/'+d+'.pdf',k+' PDF URL')
    n=d.replace('-','')
    need(r['rawText']['url']=='https://www.federalregister.gov/public-inspection/raw_text/'+'/'.join([n[:3],n[3:6],n[6:]])+'.txt',k+' text URL')
    need(r['published']['url']=='https://www.govinfo.gov/content/pkg/FR-'+r['publicationDate']+'/pdf/'+d+'.pdf',k+' published URL')
    need(r['inspection']['sameAdvertisedLength']==(r['inspection']['bytes']==r['inspection']['advertisedBytes']),k+' size discrepancy')
    for section in ('metadata','inspection','rawText','published'):
        p=r[section]
        need(p['bytes']>0 and re.fullmatch('[0-9a-f]{64}',p['sha256']),k+' hash')
    c=r['comparison']
    need(c['stampMatches'] and c['commonFragments'] and not c['publishedDates']['datePlaceholder'],k+' passages')
    for s in c['commonFragments']:
        for key in ('inspection','published'):
            need(1<=s[key+'Page']<=r[key]['pages'] and s[key+'Start']>=0,k+' page')
        need(s['chars']>0 and s['rawTextStart']>=0,k+' text anchor')
    if k=='DUTY':
        need(clock(r['effectiveDates'][0]['at']).isoformat()=='2026-01-15T05:01:00+00:00','duty')
def check():
    manifest=read('files.json')
    for f,d in manifest.items():
        need(re.fullmatch('[a-z_]+\\.(json|py)',f) and h((BASE/f).read_bytes())==d,'changed '+f)
    data=read('inspection.json')
    rows=data['records']
    need(data['version']=='public-inspection/1' and len(rows)==len(EXPECT)==10,'edition')
    got=[(r['source'],r['documentNumber'],r['filedAt']['eastern'],r['publicationDate'],[x['date'] for x in r['effectiveDates']]) for r in rows]
    need(got==EXPECT,'filing, publication or effectiveness')
    for r in rows:inspect(r)
    need(sum(len(r['comparison']['commonFragments']) for r in rows)==24,'matched spans')
    need(sum(r['comparison']['inspectionDates']['datePlaceholder'] for r in rows)==5,'placeholders')
    need(len({r['id'] for r in rows})==10,'unambiguous events')
    authority=read('notice.json')['sources']
    need(len(authority)==15 and all(r['retrievedUtc'] and r['pins'] for r in authority),'notice authority')
    pins=read('pins.json')['sources']
    need(len(pins)==21 and sum(len(r['locatorPins']) for r in pins)==73,'EAR receipts')
    need(next(x['sha256'] for x in pins if x['source']=='frRemote')==rows[-2]['published']['sha256'],'source disagreement')
    role=read('role_scope.json')['results']
    need([role[k]['decision'] for k in ('tenCurrentReviews','questionToday','stopToday','stopKnownTomorrow','stopAtReceipt','withheldEndUserSignOff')]==['human-review','seek-evidence','hold-proposal','human-review','hold-proposal','seek-evidence'],'role decision')
    need(all(q['ear.hq']==q['ear.cloud']=='outside' for q in read('scope.json')['unchangedOutputPerDay'].values()),'projection')
    need(all(len(r['passages']) and all(v['original'] in v['alsoFoundAt'] for v in r['passages']) for r in read('pages.json')),'committee anchors')
    need(read('dates.json')['actorConditionSnapshots']==288,'temporal audit')
    print('Offline integrity and date checks passed for 10 instruments, 24 shared passages and the selected review controls.')
    return rows
def raw_pdf(blob):
    t=subprocess.run(['pdftotext','-raw','-','-'],check=True,input=blob,capture_output=True).stdout.decode('utf-8').split('\f')
    if not t[-1].strip():t.pop()
    return [norm(x) for x in t]
def original(rows,d,archive=False):
    count=0
    for r in rows:
        n,k=r['documentNumber'],r['source']
        names={'metadata':n+'.json','inspection':n+'.pdf','rawText':n+'.txt','published':n+'.published.pdf'}
        names={key:d/val for key,val in names.items()}
        if archive:
            names={key:d/val for key,val in [('metadata','meta-'+n),('inspection','pi-'+n),('rawText','txt-'+n)]}
            if k=='REMOTE':names={key:d/val for key,val in [('metadata','meta'),('inspection','inspection'),('rawText','rawpi')]}
            names['published']=d.parent/'nv-court'/(k+'.raw')
        blocks={key:path.read_bytes() for key,path in names.items()}
        for key,blob in blocks.items():
            need(h(blob)==r[key]['sha256'] and len(blob)==r[key]['bytes'],k+' changed '+key+' receipt')
        meta=json.loads(blocks['metadata'])
        for field,key in [('filed_at','filedAt'),('pdf_updated_at','pdfUpdatedAt')]:
            need(datetime.fromisoformat(meta[field])==clock(r[key]),k+' metadata clock')
        need(meta['publication_date']==r['publicationDate'] and meta['document_number']==n,k+' metadata')
        del meta['page_views']
        need(h(json.dumps(meta,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())==r['metadata']['stableSha256'],k+' stable metadata')
        pp={key:raw_pdf(blocks[key]) for key in ['inspection','published']}
        raw=norm(blocks['rawText'].decode())
        for z in r['comparison']['commonFragments']:
            seen=[raw[z['rawTextStart']:z['rawTextStart']+z['chars']]]
            for key,p in pp.items():
                i=z[key+'Start']
                seen.append(p[z[key+'Page']-1][i:i+z['chars']])
            need(len(set(seen))==1 and h(seen[0].encode())==z['sha256'],k+' shared text')
            count+=1
        for key,p in pp.items():
            z=r['comparison'][key+'Dates']
            i=z['page']-1
            t=' '.join(p[i:i+2])[z['start']:z['start']+z['chars']]
            need(h(t.encode())==z['sha256'],k+' date text')
    print('Verified 40 original bodies, 20 date anchors and',count,'shared passages.')
def rerun(script,args,fixture=None):
    p=subprocess.run([sys.executable,'-B',str(BASE/(script+'.py')),*args],capture_output=True)
    if p.returncode:raise ValueError(script+' execution failed. Check the reviewed version, dependencies and available source captures.')
    if fixture:need(p.stdout==(BASE/(fixture+'.json')).read_bytes(),script+' changed output')
    print(script,'matched')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--live',action='store_true',help='Replay the reviewed project outputs exactly')
    p.add_argument('--pi-dir',type=Path,help='Directory of the 40 original Federal Register bodies')
    p.add_argument('--archive',type=Path,help='Original temporary audit receipt directory')
    a=p.parse_args()
    rr=check()
    if a.live:
        for s,out in [('scope','scope'),('role_scope','role_scope'),('dates','dates'),('draft','proposed')]:rerun(s,[],out)
    if a.pi_dir:original(rr,a.pi_dir)
    if a.archive:
        original(rr,a.archive,True)
        for s in ['inspection','notice','pins']:rerun(s,[str(a.archive)])
        rerun('pages',[str(a.archive.parent/'nv-court')],'pages')
