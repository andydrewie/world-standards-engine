"""No network. Three clocks: reported event, SEC receipt, and indexed dissemination."""
from __future__ import annotations
import argparse
import base64
from datetime import date,datetime
from email.utils import parsedate_to_datetime
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from zipfile import ZipFile
from zoneinfo import ZoneInfo

HERE=Path(__file__).resolve().parent
PINS={
    'controls.json':'ff0641a0f43b84a5c3b72a4651aabdaced6add1f0b3440c4e65aa38546f9a3c5',
    'passages.json':'0846f5ff402076be5defe249202fe876bedff87f2da021c692cf7d63cb479f98',
    'sources.json':'0df72860890961e70978225824834727c05543521bbf483c1505439244d19010',
    'clock.json':'7cd989a04d2f50d9299595e49308678d742b2f0b43110cc95a4cdf3f21cfec23'}
GROUPS=[
    ('fstaff','staff','istaff','idx22'),
    ('f192','c192','i192','idx31'),
    ('fclose','close','iclose','idx10')]
EXPECTED_INDEX_DATE={'idx22':'2025-07-22','idx31':'2025-07-31','idx10':'2025-09-10',
                     'idx13':'2026-01-13','sgml13':'2026-01-13'}
CORE={x[0] for x in GROUPS}|set(EXPECTED_INDEX_DATE)
NY=ZoneInfo('America/New_York')
DISSEMINATION='2026-01-13'
DOCS={x[0] for x in GROUPS}

def require(ok,label):
    if not ok:raise ValueError(label)

def load(name):
    data=(HERE/name).read_bytes()
    require(sha256(data).hexdigest()==PINS[name],name+' has changed')
    return json.loads(data)

def parse_day(day):
    d=date.fromisoformat(day)
    require(d.isoformat()==day,'date format')
    return d

def select(events,through):
    parse_day(through)
    require(through<='2026-12-17','beyond observation')
    return [e for e in events if e['publicBy']<=through]

def checks(sources,events):
    require(len(sources)==46 and len(events)==15,'dimensions')
    for k,r in sources.items():
        u=urlsplit(r['url'])
        require(u.scheme=='https' and u.hostname in ('www.sec.gov','www.ecfr.gov',
                'www.govinfo.gov','data.sec.gov'),'origin')
        require(r['bytes']>0 and re.fullmatch('[0-9a-f]{64}',r['sha256']),k)
        require(r['locator'] and r['observed'][:10]=='2026-12-17',k+' observed')
        if 'accession' in r:
            require('/'+r['accession'].replace('-','')+'/' in u.path,k+' identifier')
            if r['form'] in ('UPLOAD','CORRESP'):
                require(r['archivePublicDay']==DISSEMINATION and r['filingDate']<DISSEMINATION,k)
    for key,days in zip(['fstaff','f192','fclose'],[175,166,125],strict=True):
        require((parse_day(DISSEMINATION)-parse_day(sources[key]['filingDate'])).days==days,key)
    require((parse_day(sources['f192']['filingDate'])-parse_day(sources['q2']['reportDate'])).days==4,
            'quarter-end distance')
    require(len(set(e['id'] for e in events))==len(events),'duplicate event')
    for e in events:
        parse_day(e['publicBy'])
        for k in e['sources']:
            rec=sources[k]
            floor=rec.get('archivePublicDay',rec.get('filingDate',EXPECTED_INDEX_DATE.get(k)))
            floor='2023-10-25' if k=='oct23' else floor
            require(floor and floor<=e['publicBy'],e['id']+' unavailable '+k)
    ids=lambda t:{x['id'] for x in select(events,t)}
    require('h20USG' not in ids('2025-04-14') and 'h20USG' in ids('2025-04-15'),'April')
    require('h20Q2' not in ids('2025-07-31') and 'h20Q2' in ids('2025-08-27'),'sales')
    require(ids(DISSEMINATION)-ids('2026-01-12')==
            {'comment','plans','response','completion','comparison'},'early disclosure')
    require('annual' not in ids(DISSEMINATION) and 'annual' in ids('2026-02-25'),'annual')

def first_document(data):
    return b'<DOCUMENT>'+data.split(b'<DOCUMENT>',1)[1].split(b'</DOCUMENT>',1)[0]+b'</DOCUMENT>'

def pdf_from_sec(data):
    """Undo SEC uuencoding, including space-stripped lines, using the line count."""
    encoded=data.split(b'begin 644 filename1\n',1)[1].split(b'\nend\n',1)[0]
    out=bytearray()
    base=b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
    for line in encoded.splitlines():
        if not line:continue
        n=(line[0]-32)&63
        size=4*((n+2)//3)
        require(0<n<=45 and len(line)-1<=size,'bad encoded line count')
        codes=bytes(base[(c-32)&63] for c in line[1:].ljust(size,b' '))
        out.extend(base64.b64decode(codes,validate=True)[:n])
    return bytes(out)

def section_header(data,r):
    header=data.split(b'</SEC-HEADER>',1)[0].decode('ascii')
    text=header.splitlines()
    acc=r['accession']
    stamp=DISSEMINATION.replace('-','')
    require(text[0]=='<SEC-DOCUMENT>'+acc+'.txt : '+stamp,'disseminated submission')
    require(text[1]=='<SEC-HEADER>'+acc+'.hdr.sgml : '+stamp,'disseminated header')
    dt=datetime.fromisoformat(r['accepted']).astimezone(NY)
    require(text[2]=='<ACCEPTANCE-DATETIME>'+dt.strftime('%Y%m%d%H%M%S'),'ET acceptance')
    require(text[3]=='<PRIVATE-TO-PUBLIC>','release flag')
    for field,v in [('ACCESSION NUMBER',acc),('CONFORMED SUBMISSION TYPE',r['form']),
                    ('PUBLIC DOCUMENT COUNT','2'),('FILED AS OF DATE',r['filingDate'].replace('-','')),
                    ('CENTRAL INDEX KEY','0001045810')]:
        require(re.search(r'^\s*'+field+r':[ \t]+'+v+r'\s*$',header,re.M),field)
    if r['form']=='UPLOAD':require(re.search(r'SEC FILE NUMBER:\s*000-23985',header),'file')

def paths(sources):
    return {k:'edgar/data/1045810/'+sources[k]['accession']+'.txt' for k in DOCS}

def index(data,k,sources,control_day=None):
    t=data.decode('latin1')
    day=parse_day(control_day or EXPECTED_INDEX_DATE[k])
    require('Daily Index of EDGAR Dissemination Feed' in t[:300],'daily type')
    require(re.search(r'Last Data Received:\s+'+day.strftime('%b %d, %Y').replace(' 0',' '),t[:300]),'day')
    for doc,f in paths(sources).items():
        r=sources[doc]
        count=1 if day.isoformat()==DISSEMINATION else 0
        require(t.count(f)==count,k+' '+doc+' path count')
        if not count:continue
        line,=[x for x in t.splitlines() if f in x]
        fd=r['filingDate'].replace('-','')
        if k=='idx13':
            require(line.split('|')==['1045810','NVIDIA CORP',r['form'],fd,f],k+doc)
        else:
            require(line.split()==[r['form'],'NVIDIA','CORP','1045810',fd,f],k+doc)

def full_index(directory,sources):
    for k in ('q325','q425','q126'):
        seen=[]
        with ZipFile(directory/k) as z:
            for row in z.open('master.idx'):
                if row.startswith(b'1045810|') and (b'|UPLOAD|' in row or b'|CORRESP|' in row):
                    seen.append(row.decode('ascii').strip().split('|'))
        expected=[['1045810','NVIDIA CORP',sources[key]['form'],sources[key]['filingDate'],path]
                  for key,path in paths(sources).items()] if k=='q325' else []
        require(sorted(expected)==sorted(seen),k+' rebuilt rows')

def review_metadata(directory,sources):
    d=json.loads((directory/'sub').read_bytes())['filings']['recent']
    selected={d['accessionNumber'][i] for i,f in enumerate(d['form'])
              if f in ('UPLOAD','CORRESP') and '2025-01-01'<=d['filingDate'][i]<='2026-01-13'}
    require(selected=={sources[k]['accession'] for k in DOCS},'sequence')
    for k,r in sources.items():
        if 'accession' not in r:continue
        i=d['accessionNumber'].index(r['accession'])
        require(d['filingDate'][i]==r['filingDate'] and d['acceptanceDateTime'][i]==r['accepted']
                and d['form'][i]==r['form'] and d['reportDate'][i]==r.get('reportDate',''),k+' metadata')
        if k in DOCS:require(d['size'][i]==r['bytes'],k+' submission size')
    for k,doc,meta,_ in GROUPS:
        dt=datetime.fromisoformat(sources[k]['accepted']).astimezone(NY)
        for field in [k,doc]:
            last=parsedate_to_datetime(sources[field]['lastModified']).astimezone(NY)
            require(last.date().isoformat()==DISSEMINATION,'body Last-Modified')
        last=parsedate_to_datetime(sources[meta]['lastModified']).astimezone(NY)
        require(last==dt and dt.strftime('%Y-%m-%d %H:%M:%S').encode() in
                (directory/meta).read_bytes(),'filing index mismatch')
    d=json.loads((directory/'d192').read_bytes())['directory']['item']
    require({x['last-modified'] for x in d}=={'2025-07-31 12:09:30'},'directory dates')

def replay(directory,sources,all_files):
    raw={}
    for k in (sources if all_files else sorted(CORE)):
        data=(directory/k).read_bytes()
        require(len(data)==sources[k]['bytes'] and sha256(data).hexdigest()==sources[k]['sha256'],
                'source bytes changed '+k)
        if k in CORE or k in ('c192','staff','close'):raw[k]=data
    for k,doc,_,_ in GROUPS:
        section_header(raw[k],sources[k])
        obj=first_document(raw[k])
        if doc=='c192':
            require(b'000-23985' in obj and b'<TYPE>CORRESP\n' in obj,'issuer body')
            if all_files:
                served=first_document(raw[doc])
                without,n=re.subn(rb'<script\b[^>]*>.*?</script>',b'',served,flags=re.I|re.S)
                require(n==1 and obj==without,'web wrapper difference')
        else:
            pdf=pdf_from_sec(obj)
            require(sha256(pdf).hexdigest()==sources[doc]['sha256'],'PDF extraction')
            if all_files: require(pdf==raw[doc],'served PDF')
    for k in sorted(set(raw)&set(EXPECTED_INDEX_DATE)):index(raw[k],k,sources)
    print('OK complete SEC submissions, private-to-public flags, original PDFs, dates and five daily indexes')
    if all_files:
        full_index(directory,sources)
        review_metadata(directory,sources)
        print('OK all 46 pinned responses, served documents, acceptance metadata and three rebuilt quarterly indexes')

def supplemental(directory,sources):
    controls=load('controls.json')
    require(len(controls['source'])==7,'control dimensions')
    for k,r in controls['source'].items():
        if k in controls['sameEdition']:
            require(r['sha256']==sources[controls['sameEdition'][k]]['sha256'],
                    'regulation text drift '+k)
        else:
            expected=controls['negativeDays'][k]
            require(r['url'].endswith('master.'+expected.replace('-','')+'.idx'),'index URL')
        if not directory:continue
        data=(directory/k).read_bytes()
        require(len(data)==r['bytes'] and sha256(data).hexdigest()==r['sha256'],'control bytes '+k)
        if k in controls['negativeDays']:
            index(data,k,sources,controls['negativeDays'][k])
    if directory:print('OK three extra day controls and four extra Regulation G snapshots')
    require(sum(len(s) for s in load('passages.json')['passages'].values())==53,'passage pins')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--through')
    p.add_argument('--controls',type=Path,help='additional daily masters and Regulation G files')
    a=p.add_mutually_exclusive_group()
    a.add_argument('--core',type=Path,help='private cache containing the eight source IDs for core replay')
    a.add_argument('--all',type=Path,help='private cache containing all sources by ID')
    ns=p.parse_args()
    sources=load('sources.json')['source']
    events=load('clock.json')['records']
    checks(sources,events)
    require(not (ns.through and ns.controls),'separate views')
    supplemental(ns.controls,sources)
    if ns.through:
        require(not(ns.core or ns.all),'separate retrospective from early views')
        print(json.dumps(select(events,ns.through),indent=2))
        return
    print('OK local research pins, scoped public views, date ordering and interval checks')
    if ns.core or ns.all:replay(ns.core or ns.all,sources,bool(ns.all))
    elif not ns.controls:print('No originals supplied. No network use or raw-source verification.')
if __name__=='__main__':main()
