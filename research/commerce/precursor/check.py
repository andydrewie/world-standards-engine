"""Offline integrity checks. Optional read-only reconstruction with private public-source receipts."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from datetime import date, datetime
from email.utils import parsedate_to_datetime
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata
from urllib.parse import urljoin

HERE=Path(__file__).resolve().parent
REGISTRY=HERE/'sources.json'
SAMPLE=HERE/'sample.tsv'
SOURCES={s['id']:s for s in json.loads(REGISTRY.read_bytes())['sources']}
HEADER='scope key date_basis units hits bytes sha256 read_utc url'.split()
TERMS=r'semiconductor|advanced computing|chips?|export controls?|nvidia|advanced ai|AI (?:chip|model|firm)|raimondo|lutnick'
PATTERN=re.compile(r'(?<![A-Za-z0-9])H[ -]?20s?(?![A-Za-z0-9])',re.I)
FIRST='2023-10-17'
LAST='2025-01-29'
ASIA=[('20231109','20231117'),('20240718','20240723'),('20241202','20241212'),
      ('20250113','20250116'),('20250124','20250129')]


def need(test,key):
    if not test:
        raise ValueError(key)


def sha(data):
    return sha256(data).hexdigest()


def canon(text):
    return ' '.join(text.replace('\xad','').replace('‐','-').replace('−','-').replace('–','-').split())


def occurrences(text):
    return len(PATTERN.findall(canon(unicodedata.normalize('NFKC',text))))


def html(body):
    from lxml.html import fromstring
    return fromstring(body.decode('utf8',errors='ignore'))


def pdf(body):
    text=subprocess.check_output(['pdftotext','-layout','-','-'],input=body).decode()
    return text.strip().split('\f')


def segments(raw,mode):
 if mode=='PDF': return {i:canon(p) for i,p in enumerate(pdf(raw),1)}
 q=html(raw)
 if mode=='FR':
  bits=re.split(r'\[\[Page (\d+)\]\]',q.text_content())
  return {96790:canon(bits[0]),**{int(bits[i]):canon(bits[i+1]) for i in range(1,len(bits),2)}}
 if mode=='P': return {i:canon(' '.join(x.itertext())) for i,x in enumerate(q.xpath('//p'),1)}
 if mode=='META': return {}
 raise ValueError(mode)


def body(path,k):
    return gzip.decompress((path/(k+'.gz')).read_bytes())


def metadata(path,k):
    return json.loads((path/(k+'.json')).read_bytes())


def cards(path,n):
    key='house'+str(n)
    index=html(body(path,key))
    nodes=index.xpath('//a[contains(@href,"/media/letters/")]')
    need(len(nodes)==10,key)
    for i,a in enumerate(nodes,1):
        block=a.xpath("ancestor::div[contains(@class,'media-body')][1]")[0]
        text=canon(block.text_content())
        when=re.search(r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\w* \d+, 20\d\d',text)
        day=datetime.strptime(when[0],'%B %d, %Y').date().isoformat()
        yield day,text,f'hc{n}_{i}',urljoin(metadata(path,key)['url'],a.get('href'))


def identity(path,k):
    data=body(path,k)
    source=metadata(path,k)
    need(len(data)==source['bytes'] and sha(data)==source['sha256'],k)
    return [str(len(data)),sha(data),source['read'],source['url']]


def rows(path):
    def row(scope,k,day,parts):
        return [scope,k,day,str(len(parts)),str(sum(occurrences(t) for t in parts)),*identity(path,k)]

    def extract(scope,k,day,mode):
        return row(scope,k,day,list(segments(body(path,k),mode).values()))

    prior={}
    for n in range(8,18):
        chosen=[]
        for day,text,key,url in cards(path,n):
            if FIRST<=day<=LAST:
                need(url not in prior,url)
                prior[url]=day
                chosen.append(text)
                if re.search(TERMS,text,re.I):
                    need(metadata(path,key)['url']==url,key)
                    yield extract('House-page',key,day,'P')
                    links=html(body(path,key)).xpath('//a/@href')
                    pdfs=list(dict.fromkeys(urljoin(url,u) for u in links
                                            if '.pdf' in u and 'evo-media-document' in u))
                    for i,link in enumerate(pdfs):
                        attachment=key+'d'+str(i)
                        need(metadata(path,attachment)['url']==link,link)
                        yield extract('House-PDF',attachment,day,'PDF')
        yield row('House-index','house'+str(n),FIRST+'..'+LAST,chosen)
    need(len(prior)==83,'House coverage')
    yield extract('House-control','hc8_9d0','2025-01-30','PDF')
    for k in ['frdec','frdec2']:
        yield extract('Federal-Register',k,'2024-12-05','FR')
    for k,day in [('uscc24','2024'),('allenprior','2024-11'),('i90pdf','2024-05'),('allenpdf','2024-12-12')]:
        yield extract('Commission' if k=='uscc24' else 'Analysis-PDF',k,day,'PDF')
    for k in ('epoch','semi','qzcom','tom','csis22_133','csetretry','cnas_192','it2_718','it2_774'):
        yield extract('Opinion-or-news',k,'retrieved','P')
    cn_keys=sorted(p.stem[2:] for p in path.glob('cn20??????.gz'))
    for day in cn_keys:
        need(any(a<=day<=b for a,b in ASIA),day)
        for k in ('cn'+day,'zhCN'+day):
            yield extract('MFA-'+('en' if k.startswith('cn') else 'zh'),k,day,'P')
    for k in ('issueragain','issuerafter','es0','es1','eftretry','es3','es4','es5','federal','federal2'):
        payload=json.loads(body(path,k))
        if k.startswith('federal'):
            n=payload['count']
            day='through-'+LAST
        else:
            need(payload['hits']['total']['relation']=='eq' and not payload['timed_out'],k)
            n=payload['hits']['total']['value']
            if k=='issuerafter':
                need(payload['hits']['hits'][0]['_id']=='0001045810-25-000082:nvda-20250409.htm',k)
            if k=='es5':
                need(payload['hits']['hits'][0]['_source']['form']=='NPORT-P/A',k)
            day='2025-04-15' if k=='issuerafter' else FIRST+'..'+LAST
        yield ['Query',k,day,'1',str(n),*identity(path,k)]


def document(key,raw):
    source=SOURCES[key]
    texts=segments(raw,source['projection'])
    matches=sha(raw)==source['sha256'] and len(raw)==source['bytes']
    changed=[i for i,digest in source['anchors'].items()
             if sha(texts.get(int(i),'').encode())!=digest]
    need(matches and not changed, (key,'exact bytes matched',matches,'changed anchor numbers',changed))
    if key=='PR-ALLEN':
        m=subprocess.check_output(['pdfinfo','-isodates','-'],input=raw).decode()
        links=subprocess.check_output(['pdfinfo','-url','-'],input=raw).decode()
        for label,attr in [('CreationDate','pdfCreated'),('ModDate','pdfModified')]:
            raw_stamp=re.search(label+r':\s+(\S+)',m)[1]
            need(datetime.fromisoformat(raw_stamp)==datetime.fromisoformat(source['dates'][attr]),label)
        need(re.search(r'12\s+Annotation\s+'+re.escape(SOURCES['PR-EPOCH']['url']),links),'article link')
        need('H20' in texts[12] and 'prohibited in a future controls update' in texts[12],key)
    if key=='PR-EPOCH':
        need(b'"datePublished":"2024-12-06"' in raw,'newsletter date')
        need(b'dateModified' not in raw,'unreviewed newsletter revision')
        need('continue exporting' in texts[23] and 'confident prediction' in texts[28],key)
    if key=='PR-QZ':
        need(all(term in texts[5] for term in ('October','H20','Jefferies')),key)
    if key=='PR-BIS':
        need(all('permanently affixed' in texts[n] and 'dominant function' in texts[n]
                 for n in (96800,96820)),key)


def original(path):
    for key,source in SOURCES.items():
        document(key,body(path,source['cache']))
    need(SOURCES['PR-ALLEN']['url'] in html(body(path,'csis22_133')).xpath('//a/@href'),'version link')
    need(metadata(path,'allenpdf')['modified']==SOURCES['PR-ALLEN']['httpModified'],'PDF server date')
    for key in ('PR-QZ','PR-HOUSE'):
        s=SOURCES[key]
        q=html(body(path,s['cache']))
        for field in ('published','modified'):
            need(q.xpath(f'//meta[@property="article:{field}_time"]/@content')==[s['dates'][field]],key)
    house=SOURCES['PR-HOUSE']['url']
    need(SOURCES['PR-LETTER']['url'] in
         [urljoin(house,u) for u in html(body(path,'hc8_9')).xpath('//a/@href')],'House letter link')
    for key in ('epoch','hc8_9d0','allenpdf'):
        need(body(path,key)==body(path,'copy_'+key),'repeat '+key)
    repeat=body(path,'copy_qzcom')
    need(sha(repeat)=='2c72c7c8a32bc855de3a6dfd847321ac217f9106a6d8731a201b37c9bd547c7d','Quartz repeat')
    paragraphs=segments(repeat,'P')
    for n,digest in SOURCES['PR-QZ']['anchors'].items():
        need(sha(paragraphs[int(n)].encode())==digest,'Quartz paragraph '+n)
    for field in ('published','modified'):
        need(html(repeat).xpath(f'//meta[@property="article:{field}_time"]/@content')
             ==[SOURCES['PR-QZ']['dates'][field]],'Quartz '+field)
    expected=list(csv.reader(SAMPLE.read_text().splitlines(),delimiter='\t'))[1:]
    need(list(rows(path))==expected,'Sample changed')


def offline():
    need(sha(REGISTRY.read_bytes())=='bd50f4b89c283bbf70cf07e40a2d43a8890c893e88ca86f3da7046fe107d6ed6','register')
    need(sha(SAMPLE.read_bytes())=='9fadac063ea0e1b59f9139da5a9074b66eff3850c9d2ab7181652ea5be2039ed','sample')
    need(len(SOURCES)==12,'sources')
    for k,r in SOURCES.items():
        need(r['url'].startswith('https://') and re.fullmatch('[0-9a-f]{64}',r['sha256']),k)
        need(date.fromisoformat(r['known'])<=date.fromisoformat(r['retrieved'][:10]),k)
    a=SOURCES['PR-ALLEN']
    creation,change=[datetime.fromisoformat(a['dates'][f]) for f in ('pdfCreated','pdfModified')]
    server=parsedate_to_datetime(a['httpModified'])
    need(creation<=change<=server and server.date().isoformat()==a['known'],'December edition')
    need('VersionId=' in a['url'],'Source pin')
    need(SOURCES['PR-EPOCH']['known']=='2026-12-17' and
         SOURCES['PR-EPOCH']['dates']['modified'] is None,'No backfill')
    need(occurrences('H20 H20s H-20 H 20 英伟达Ｈ２０ HGX-H20')==6,'model variants')
    need(occurrences('H200 GH200 H2O A800 H800 XH20 H2024')==0,'model confusion')
    for trigger,expected in [('2023-11-09',517),('2024-07-18',265),('2024-08-28',224),
                             ('2024-12-06',124),('2024-12-12',118),('2025-01-30',69)]:
        need((date(2025,4,9)-date.fromisoformat(trigger)).days==expected,trigger)
    parsed=list(csv.DictReader(SAMPLE.read_text().splitlines(),delimiter='\t'))
    seen=Counter(r['scope'] for r in parsed)
    need(seen['House-page']==12 and seen['House-PDF']==10 and seen['House-index']==10,'House sample')
    need(sum(int(r['units']) for r in parsed if r['scope']=='House-index')==83,'House cards')
    languages=[{r['date_basis'] for r in parsed if r['scope']=='MFA-'+lang} for lang in ('en','zh')]
    need(len(languages[0])==25 and languages[0]==languages[1],'Paired dates')
    for row in parsed:
        if row['scope'] in ('Analysis-PDF','Opinion-or-news'):
            continue
        k=row['key']
        expected={'issuerafter':'1','es5':'1','hc8_9d0':'2'}.get(k,'0')
        need(row['hits']==expected,(k,row['hits']))
    print('Checked source register, scenarios and',len(parsed),'sample receipts.')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--archive',type=Path)
    parser.add_argument('--file',nargs=2,metavar=('ID','FILE'))
    parser.add_argument('--table',action='store_true')
    opt=parser.parse_args()
    if opt.table:
        need(opt.archive,'Pass the original public-source directory')
        w=csv.writer(sys.stdout,delimiter='\t',lineterminator='\n')
        w.writerow(HEADER)
        w.writerows(rows(opt.archive))
    else:
        offline()
        if opt.file:
            key,name=opt.file
            need(key in SOURCES,key)
            document(key,Path(name).read_bytes())
            print('Source file checked:',key)
        if opt.archive:
            original(opt.archive)
            print('Also checked original bodies, projections, linkage and clocks.')
