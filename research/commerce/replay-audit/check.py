"""Independent clocks and role probes. No network. See README for scope and optional original checks."""
from __future__ import annotations

from collections import Counter
from datetime import date, datetime, timedelta
from hashlib import sha256
from pathlib import Path
from urllib.parse import urljoin
from zoneinfo import ZoneInfo
import argparse
import gzip
import json
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import render

ET = ZoneInfo('America/New_York')
TW = ZoneInfo('Asia/Taipei')
SG = ZoneInfo('Asia/Singapore')


def need(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads((HERE / path).read_text())


def by_id(records):
    result = {x['id']: x for x in records}
    need(len(records) == len(result), 'Duplicate source')
    return result


NV = by_id(read('../nvidia/sources.json')['sources'])
SEC = {k:v for k,v in NV.items() if v.get('accession','').startswith('0001045810-')}
CR = by_id(read('../nv-critique/sources.json')['records'])
CT = by_id(read('../nv-controls/sources.json'))
RA = by_id(read('fleet.json')['sources'] + read('senate.json')['sources'])
AGENT = next(x for x in read('../nv-controls/releases.json')['records'] if x['id']==296401579)
POSTED = {
    'CT-HUANG': '2026-12-04T18:43:12-05:00', 'CT-TETER': '2026-12-07T15:03:15-05:00',
    'CT-NPROD': '2026-05-11T19:44:27+00:00', 'JULY': '2025-07-15T01:15:06+00:00'
}
MODIFIED = {
    'CT-HUANG': '2026-12-10T14:36:39-05:00', 'CT-TETER': '2026-12-07T16:10:56-05:00',
    'CT-NPROD': '2026-08-14T20:10:35+00:00', 'JULY': '2025-07-15T01:29:25+00:00'
}
DOCUMENT = {'CT-HUANGT':'2026-12-05T00:54:10Z','CT-TETERT':'2026-12-07T20:00:59Z'}
HEARINGS = (
    ('oversight-of-u-s-export-controls',125453,
     '2820d64d5d95b5ed608fb43b36fc5a1227e6f9a6a593a1ca8eda119e64eee660',
     '13:52:51.473554','2026-12-17T09:00:00+00:00','Howard Lutnick'),
    ('protecting-americas-ai-advantage-oversight-of-us-export-controls',125286,
     '46e51defb770173d38ea5cbe93ddbe3e04264561ca47c6ccb79c632ab104afaf',
     '13:52:51.477003','2026-12-03T10:00:00+00:00','Jensen Huang'),
)


def intraday():
    """Clock comparisons only. A stamp cannot prove availability to a person."""
    instant = datetime.fromisoformat
    stamp = lambda k: instant(SEC[k]['acceptedUtc'])
    jan = instant(CR['J30']['publisherMetadata']['article:published_time'])
    need(jan > instant('2025-01-30T23:59:59+08:00'), 'Jan 30 Asian close')
    need(stamp('B25') > instant('2025-04-15T23:59:59+08:00'), 'Apr 15 Asian close')
    lo = instant('2025-04-09T00:00:00-04:00')-jan
    hi = instant('2025-04-10T00:00:00-04:00')-jan
    need(lo==timedelta(days=68, hours=9, minutes=8, seconds=36) and hi-lo==timedelta(days=1),
         'Illustrative ET bounds')
    need(stamp('B25')-jan==timedelta(days=75,hours=2,minutes=31,seconds=35), 'Public pair')
    need(stamp('C126')<instant('2025-05-28T16:25:00-04:00')<stamp('Q126'), 'May split')
    need(stamp('Q126')-stamp('C126')==timedelta(minutes=11,seconds=27), 'May interval')
    need(stamp('DELAY')<instant('2026-12-04T17:00:00-05:00')<
         instant(POSTED['CT-HUANG'])<instant(DOCUMENT['CT-HUANGT']), 'December sources')
    need(RA['RA-B14']['pdf']['dated']=='2026-12-10' and
         RA['RA-B14']['published'].startswith('2026-12-14'), 'Request dates')


def clocks():
    rows = []

    def add(key, kind, stamp, day):
        value = datetime.fromisoformat(stamp)
        need(value.tzinfo is not None, key)
        tw = value.astimezone(TW)
        need(tw.isoformat() == value.astimezone(SG).isoformat(), key)
        gap = (tw.date()-date.fromisoformat(day)).days
        rows.append((key, kind, day, stamp, value.astimezone(ET).isoformat(), tw.isoformat(), str(gap)))

    need(len({x['accession'] for x in SEC.values()})==len(SEC)==26, 'Issuer accession set')
    for key,v in SEC.items():
        need(v['accession'].replace('-','') in v['url'],key)
        add(key,'acceptance',v['acceptedUtc'],v['publicOn'])
    deltas = {k:int(d) for k,_,_,_,_,_,d in rows}
    need(Counter(deltas.values()) == {1:23,0:2,-2:1}, 'Issuer clock shifts')
    need({k:d for k,d in deltas.items() if d!=1}=={'B22':0,'B23':0,'Q223':-2}, 'Outliers')
    for k in ('J30','J30PAGE','JAN26'):
        times = CR[k]['publisherMetadata']
        stamp = times['article:published_time']
        add(k,'publication',stamp,stamp[:10])
        add(k,'revision',times['article:modified_time'],CR[k]['bodyKnown'])
    for k,t in POSTED.items():
        # US source date if an article was posted in the US evening.
        day = datetime.fromisoformat(t).astimezone(ET).date().isoformat()
        add(k,'publication',t,day)
        add(k,'revision',MODIFIED[k],MODIFIED[k][:10] if k!='JULY' else day)
    for k,t in DOCUMENT.items():
        add(k,'PDF-last-modified',t,CT[k]['known'])
    for k,v in RA.items():
        need(max(v['published'][:10], (v['modified'] or '')[:10],
                 v.get('pdf',{}).get('dated','')) == v['known'], k)
        if 'T' in v['published']:
            add(k,'publication',v['published'],v['published'][:10])
        if v['modified']:
            add(k,'revision',v['modified'],v['modified'][:10])
        if v.get('pdf'):
            add(k,'PDF-modified',v['pdf']['modified'],v['pdf']['dated'])
    add('CT-039','agent-release',AGENT['published_at'],'2026-03-12')
    start = CR['JAN26']['publisherMetadata']['article:published_time']
    deadline = '2026-01-15T00:01:00-05:00'
    add('JAN26','covered-entry',deadline,deadline[:10])
    need((datetime.fromisoformat(deadline)-datetime.fromisoformat(start)).total_seconds()==26565,'Duty gap')
    for first,second,days in [('RA-KR','2026-08-14',84), ('RA-B3','2026-01-13',41),
                              ('RA-SF','2026-01-13',36), ('RA-B14','2026-12-14',0)]:
        need((date.fromisoformat(second)-date.fromisoformat(RA[first]['known'])).days==days,first)
    heading='key\tclock\tcomparison_day\tsource_stamp\tNew_York\tTaipei_and_Singapore\tdate_shift_days\n'
    return heading+''.join('\t'.join(row)+'\n' for row in sorted(rows,key=lambda r:r[4]))


def roles():
    """Reconstruct what changes across real-time audiences when the economic question stays fixed."""
    with tempfile.TemporaryDirectory() as path:
        render.tree(render.PINS['first'],path)
        from wse.commerce import history as h
        material = h._data()
        scenarios = {}
        for when in ('2025-01-30','2025-04-09','2025-04-14','2025-04-15','2025-05-28',
                     '2026-05-22','2026-08-14','2026-12-04','2026-12-07'):
            count = Counter()
            for actor in ('exporter','regulator','observer','supplier','distributor','financier'):
                for mode in 'ABCD':
                    view = h.view(when,actor,mode,_material=material)
                    info = view['evaluation']
                    topics = tuple(tuple(r['record'] for r in info['priorities'][k]['sameDay'])
                                   for k in ('exposure','chain','options'))
                    count[topics] += 1
                    need(not info['specificOrderVerified'] and all(info[key] is None for key in
                         ('actualIntervention','estimatedSavings','shipmentDecision')), (when,actor,mode))
                    if when=='2025-04-15':
                        interval = {(v['start'],v['end']):v['calendarDays'] for v in info['windows']}
                        direct = actor in ('exporter','regulator') and mode in 'ACD'
                        expected = (69,5,6) if direct else (75,0,0)
                        actual = (interval['CT-037','h20-notice'],interval['h20-notice','h20-duration'],
                                  interval['h20-notice','h20-estimate'])
                        need(actual==expected,(actor,mode,actual))
                        expected_rows = ('h20-estimate',) if direct else (
                            'h20-notice','h20-duration','h20-estimate')
                        need(topics[0]==expected_rows,topics)
                    if when=='2026-05-22':
                        need(view['fleetRecords']==['CT-039'] and 'CT-015' not in topics[1],actor)
                    if when=='2026-08-14':
                        need('CT-015' in topics[1],actor)
            scenarios[when] = sorted(count.values())
            need(scenarios[when] == ([6,18] if when.startswith('2025-04') else [24]),(when,count))
    return scenarios


def verify(body, record):
    need(len(body)==record['bytes'] and sha256(body).hexdigest()==record['sha256'],record['url'])


def integrated():
    """Separate process and revision. Derive the boundary dates from seven primary records."""
    evidence={}
    for i,k in enumerate(('RA-A15','RA-A15','RA-B3','RA-B3','RA-SF','RA-B8','RA-KR','RA-CN',
                          'RA-B14','RA-B14'),1):
        v=RA[k]
        item=v['pdf'] if i in (2,4,10) else v
        # The original markup uses two root-relative PDF links.
        evidence[f'FD-{i:03}']=(v['known'],urljoin(v['url'],item['url']),item['sha256'])
    boundaries={date.fromisoformat(v['known']) for v in RA.values()}
    days={d.isoformat() for t in boundaries for d in [t-timedelta(days=1),t]}
    days.update({'2025-04-09','2026-01-14','2026-01-15','2026-08-14','2026-12-04','2026-12-17'})
    with tempfile.TemporaryDirectory() as tree:
        render.tree(render.PINS['integrated'],tree)
        from wse.commerce import history as h
        material=h._data()
        for day in sorted(days):
            expected={k:v for k,v in evidence.items() if v[0]<=day}
            filings={k for k,v in SEC.items() if v['publicOn']<=day}
            for actor in ('exporter','regulator','observer','supplier','distributor','financier'):
                for mode in 'ABCD':
                    view=h.view(day,actor,mode,_material=material)
                    available={v['id']:(v['known'],v['url'],v['sha256']) for v in view['context']
                               if v['id'].startswith('FD-')}
                    need(available==expected,(day,actor,mode,'source identity'))
                    need(set(view['fleetRecords']) & {'FD-007','FD-008'}==
                         set(expected) & {'FD-007','FD-008'},(day,actor,mode,'fleet'))
                    rows=view['sourceClocks']
                    need({x['key'] for x in rows if x['clock']=='acceptance'}==filings,
                         (day,actor,mode,'SEC'))
                    for x in rows:
                        if x['referenceDay']>day:
                            need((x['clock'],x['key'],day)==('covered-entry','JAN26','2026-01-14'),
                                 (day,actor,mode,x))
                    ids={v['record'] for t in view['evaluation']['priorities'].values()
                         for v in t['sameDay']}
                    required={'2025-04-15':'FD-002','2025-12-03':'FD-004','2025-12-08':'FD-005',
                              '2026-05-22':'FD-007','2026-06-04':'FD-007','2026-12-14':'FD-010'}
                    if day in required:
                        need(required[day] in ids,(day,actor,mode,ids))
                    if day=='2026-12-14':
                        need('DN-105' in ids,(day,'same-day item displaced'))
    print('Integrated dates, sources, priorities and acceptance clocks:',len(days)*24,'views.')


def originals(directory):
    """Optional private raw-byte audit. No acquisition, no copying into the tree."""
    from email.utils import parsedate_to_datetime
    from lxml.html import fromstring
    net,court = directory/'nv-net',directory/'nv-court'
    for k,v in RA.items():
        label = {'RA-SF':'foreign','RA-KR':'fleet-kr','RA-CN':'fleet-cn','RA-A15':'sb-65',
                 'RA-B3':'sb-313','RA-B8':'sb-323','RA-B14':'sb-776'}[k]
        path = net/f'replay-{label}.html'
        body = path.read_bytes()
        verify(body,v)
        html = fromstring(body.decode())
        def digest(element):
            return sha256(' '.join(' '.join(element.itertext()).split()).encode()).hexdigest()
        for n,expected in v['p'].items():
            need(digest(html.xpath('//p')[int(n)-1])==expected,(k,n))
        if 'h1' in v:
            need(digest(html.xpath('//h1')[0])==v['h1'],k)
        if k in ('RA-KR','RA-CN'):
            for field in ('published','modified'):
                actual=html.xpath(f'//meta[@property="article:{field}_time"]/@content')
                need(actual==[v[field]],(k,field))
        elif k=='RA-SF':
            need(html.xpath('//meta[@name="date"]/@content')==[v['published']],k)
        else:
            for label,field in (('datePublished','published'),('dateModified','modified')):
                stamp = re.findall('"'+label+'":"([^"]+)"',body.decode())
                need(stamp==([v[field]] if v[field] else []),(k,label))
        if 'pdf' in v:
            pdf=v['pdf']
            need(pdf['url'] in html.xpath('//p//a/@href'),k)
            raw=path.with_suffix('.pdf').read_bytes()
            verify(raw,pdf)
            meta=subprocess.check_output(['pdfinfo','-isodates','-'],input=raw).decode()
            need(datetime.fromisoformat(re.search(r'ModDate:\s+(\S+)',meta).group(1))
                 ==datetime.fromisoformat(pdf['modified']),k)
            text=subprocess.check_output(['pdftotext','-layout','-','-'],input=raw).decode()
            need(text.strip().startswith(date.fromisoformat(pdf['dated']).strftime('%B %-d, %Y')),k)
    def blob(k):
        raw=gzip.decompress((net/f'rep_{k}.gz').read_bytes())
        verify(raw,CR[k])
        return raw
    index=json.loads(blob('INDEX'))['filings']['recent']
    for k,v in SEC.items():
        i=index['accessionNumber'].index(v['accession'])
        need(index['filingDate'][i]==v['publicOn'] and
             index['acceptanceDateTime'][i]==v['acceptedUtc'] and index['form'][i]==v['form'],k)
    blob('J29PDF')
    for k in ('J30','J30PAGE','JAN26'):
        body=blob(k)
        for field,stamp in CR[k]['publisherMetadata'].items():
            need(field.encode() in body and stamp.encode() in body,(k,field))
    text=' '.join(fromstring(body).text_content().lower().split()).replace('o n january','on january')
    need('12:01 a.m. eastern standard time on january 15, 2026' in text, 'JAN26 entry clock')
    for key,expected in [('C126',[True,False,False,False]), ('Q126',[False,True,True,True])]:
        text=' '.join(fromstring(blob(key)).text_content().split())
        need([term in text for term in ('4,538','5,522','9,017','4,310')]==expected,key)
    for i,(slug,n,digest,read_time,stamp,name) in enumerate(HEARINGS):
        body=(net/f'replay-hearing-{i}.html').read_bytes()
        url='https://www.banking.senate.gov/hearings/'+slug+'/'
        verify(body,dict(bytes=n,sha256=digest,url=url))
        doc=fromstring(body.decode())
        need(stamp in doc.xpath('//time/@datetime') and name in doc.text_content(),url)
        need(not any('.pdf' in href.lower() for href in doc.xpath('//a/@href')),url)
        if i==0:
            need('Live video starts' in doc.text_content(),url)
            get=datetime.fromisoformat('2026-12-17T'+read_time+'Z')
            naive=datetime.fromisoformat(stamp)
            recheck=datetime.fromisoformat('2026-12-17T14:00:03.969565Z')
            need(naive<get<naive.replace(tzinfo=ET)<recheck,'Hearing clock ambiguity')
            need((net/'replay-hearing-recheck.html').read_bytes()==body, 'Hearing page changed')
            need(b'America\\/New_York' in body and not doc.xpath('//iframe'), 'Hearing schedule')
    for k in POSTED:
        name=k.removeprefix('CT-')
        body=(court/f'{name}.raw').read_bytes()
        verify(body,CT[k] if k.startswith('CT-') else NV[k])
        need(POSTED[k].encode() in body and MODIFIED[k].encode() in body, k)
    for k,t in DOCUMENT.items():
        name=k.removeprefix('CT-')
        body=(court/f'{name}.raw').read_bytes()
        verify(body,CT[k])
        head=json.loads((court/f'{name}.head.json').read_text())['head']
        stamp=next(s.split(': ',1)[1] for s in head if s.lower().startswith('last-modified:'))
        need(parsedate_to_datetime(stamp)==datetime.fromisoformat(t),k)
        need('content-length: '+str(len(body)) in head,k)
    print('Original clocks, SEC index, selected sources and supplemental paragraph hashes checked.')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--archive',type=Path)
    cli.add_argument('--table',action='store_true')
    cli.add_argument('--integrated',action='store_true')
    options=cli.parse_args()
    if options.table:
        print(clocks(),end='')
    else:
        need(clocks()==(HERE/'clocks.tsv').read_text(),'Clock table changed')
        for name,expected in [('fleet','0361c2bace2acd7580d6d334cc6fe8070cc9cb5c7987071487c514ba55c5c58b'),
                              ('senate','343583273f3d536a38403b879dc1eaa947a2e3dd3defe2eab2bef653eca55f7d')]:
            need(sha256((HERE/(name+'.json')).read_bytes()).hexdigest()==expected,name)
        print('NVIDIA SEC acceptance relative to filing day in Taipei and Singapore: +1 23, 0 2, -2 1.')
        intraday()
        if options.integrated:
            integrated()
        else:
            print('Counts per distinct set of priority record IDs:', roles())
        if options.archive:
            originals(options.archive)
