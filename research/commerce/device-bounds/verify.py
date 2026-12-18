#!/usr/bin/env python3
"""Recheck public-source references, anonymized table projection and synthetic results."""
import argparse
import collections
import csv
from datetime import datetime
import gzip
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit

HERE=Path(__file__).resolve().parent
LOCK={
    'design.md':'1d3ae8f91637ce5aa8f43d0f7f2c55a342659e7fb9875f8bde157be5077d6b68',
    'histories.py':'a9b52c989ac383511f5d6629afbfead65986b01c64d084027b96bf49347a4c9a',
    'hopper.tsv':'7b13640ea3e765e4a2fcfb2bf7f26cb203038eab4391c17d475f62f395e2d98c',
    'releases.json':'295b72d7f4e7c70520cd1d38c665d97f7e3bacacbbf7b429d361e5119ab2a74e',
    'results.txt':'7de0f2aafeb61c93972da691521b0a1e543a6c8533e53d8a142ecbb601c75893',
    'sources.json':'09644ac11f007f6290780f9c565ce855522dbc99e0e5d0cfd4d970b7a65d646e',
}

def digest(b):
    return hashlib.sha256(b).hexdigest()

def read(folder,key,n,h):
    path=folder/key
    b=path.read_bytes() if path.is_file() else gzip.decompress((folder/(key+'.gz')).read_bytes())
    assert len(b)==n and digest(b)==h,(key,'edition mismatch')
    return b

class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.data=[]
        self.rows=[]
        self.skip=False
        self.cell=None
        self.row=None

    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'):
            self.skip=True
        if tag=='tr':self.row=[]
        if tag in ('th','td'):self.cell=[]

    def handle_endtag(self,tag):
        if tag in ('script','style'):self.skip=False
        if tag in ('td','th') and self.cell is not None and self.row is not None:
            self.row.append(' '.join(''.join(self.cell).split()))
            self.cell=None
        if tag=='tr' and self.row is not None:
            self.rows.append(self.row)
            self.row=None

    def handle_data(self,s):
        if not self.skip:
            self.data.append(s)
            if self.cell is not None:self.cell.append(s)

def flat(s):
    return ''.join(s.casefold().split())

def check_raw(root,x,hopper):
    key=x['id']
    payload=read(root,key,x['bytes'],x['sha256'])
    if payload.startswith(b'%PDF'):
        output=subprocess.run(['pdftotext','-layout','-','-'],input=payload,
                              stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
        units=dict(enumerate(output.stdout.decode().split('\f'),1))
    else:
        html=payload.decode('utf-8',errors='replace')
        parser=Text()
        parser.feed(html)
        parser.close()
        units={'html':' '.join(parser.data)}
        if key=='migTables':
            assert [r for r in parser.rows if len(r)==6 and r[1]=='Hopper']==hopper
        if 'metadata' in x:
            assert x['date']==x['metadata']['modified']
            for k,v in x['metadata'].items():
                assert 'article:'+k+'_time" content="'+v+'"' in html
    for sel,*anchors in x['passages']:
        prepared=flat(units[sel])
        assert all(flat(a) in prepared for a in anchors),(key,sel,[a for a in anchors if flat(a) not in prepared])
    if key=='migPDF':
        assert all(flat(' '.join(r)) in flat(units[10]) for r in hopper)
    if key=='REL':
        sections={}
        titles=list(re.finditer(r'Version (1\.\d+)(?:\b)',units['html']))
        for j,m in enumerate(titles):
            val=units['html'][m.start():(titles[j+1].start() if j+1<len(titles) else None)]
            if len(val)>len(sections.get(m[1],'')):sections[m[1]]=val
        for section,nums in {'1.4':['2098'],'1.7':['2099'],'1.10':['3157','3031','3167','2920'],'1.11':['3272','3521','3372']}.items():
            assert all(z in sections[section] for z in nums),(section,nums)

def check_releases(root,links):
    releases=json.loads((HERE/'releases.json').read_text())['records']
    assert len(releases)==9
    docs={}
    for row in releases:
        k=row['key']
        assert row['draft'] is False and row['prerelease']==(k in ('DR','D3rc3','D3rc4'))
        assert row['updated_at']>=row['published_at']
        if k=='D3':assert row['updated_at']=='2026-06-04T22:57:41Z'
        assert row['html_url']=='https://github.com/'+row['repo']+'/releases/tag/'+row['tag_name']
        if links:print(k,row['published_at'],row['html_url'])
        if root:
            r=read(root,k+'-body',row['release_text_bytes'],row['release_text_sha256'])
            hits=[j for j,t in enumerate(r.decode().splitlines(),1)
                  if re.search('add opt-in GPU workload attribution|enable HPC job ID',t,re.I)]
            assert hits==row['explicit_hpc_or_attribution']
        for doc in row['documents']:
            d=doc['id']
            assert '/blob/'+row['commit']+'/' in doc['url']
            docs[d]=doc['sha256']
            if links:print(d,doc['url'])
            if not root:continue
            b=read(root,d,doc['bytes'],doc['sha256'])
            assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==doc['gitBlob']
            lines=b.decode().splitlines()
            if d=='C0R':assert not any('include HPC jobs' in s for s in lines)
            if d=='C1R':
                assert 'include HPC jobs' in lines[94] and 'HPC environment administrators' in lines[96]
            if d=='D3rc3R':assert 'Hopper, Blackwell, Rubin' in lines[30] and 'Ampere' not in lines[30]
            if d in ('D3R','D3rc4R'):assert 'Ampere, Ada Lovelace, Hopper' in lines[27]
            if d in ('DRR','D6R','D61R'):
                assert 'scheduler-maintained mapping files' in lines[63] and 'MIG-instance/job' in lines[65]
                assert 'Workload attribution is opt-in' in lines[75] and 'Ampere, Ada Lovelace, Hopper' in lines[87]
            if d=='D5R':assert not any('GPU-to-job' in s for s in lines)
            if d.endswith('I'):
                j=14 if d=='D5I' or d.startswith('D3') else 15
                assert 'non-CC mode' in lines[j] and 'without attestation for Hopper' in lines[j+1]
    assert len(docs)==16
    assert docs['D3rc3R']!=docs['D3rc4R']==docs['D3R']
    assert docs['D3rc3I']==docs['D3rc4I']==docs['D3I']
    for end in ['R','I']:
        assert docs['DR'+end]==docs['D6'+end]==docs['D61'+end]!=docs['D5'+end]
    # Chronology of exactly these sampled records. It says nothing about activation.
    by_time=sorted(releases,key=lambda row:row['published_at'])
    assert [x['key'] for x in by_time]==['C0','C1','D3rc3','D3rc4','D3','DR','D5','D6','D61']
    def at(stamp):
        return [r['key'] for r in by_time if r['published_at']<=stamp and not r['prerelease']
                and r['explicit_hpc_or_attribution']]
    assert at('2025-04-08T23:59:59Z')==['C1']
    assert at('2026-11-10T21:11:26Z')==['C1']
    assert at('2026-11-10T21:11:27Z')==['C1','D6']

def main():
    assert __debug__, 'Use Python without -O.'
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw',type=Path,help='retained sources by ID, plain or .gz')
    ap.add_argument('--links',action='store_true',help='show the public locators')
    args=ap.parse_args()
    for file,h in LOCK.items():
        assert digest((HERE/file).read_bytes())==h,file
    rows=list(csv.reader((HERE/'hopper.tsv').read_text().splitlines(),delimiter='\t'))
    hopper=rows[1:]
    classes=collections.defaultdict(list)
    for name,*cols in hopper:
        classes[tuple(cols)].append(name)
    assert len(hopper)==8 and len(classes)==4
    assert all(len(set(g))==2 for g in classes.values())
    for k,models in classes.items():
        print(k[-2],'/'.join(models))
    records=json.loads((HERE/'sources.json').read_text())['records']
    assert len(records)==16 and len({x['id'] for x in records})==16
    for x in records:
        assert urlsplit(x['url']).hostname in {'docs.nvidia.com','www.nvidia.com','developer.nvidia.com'}
        assert datetime.fromisoformat(x['readAt'].replace('Z','+00:00')).date().isoformat()=='2026-12-17'
        if args.links:print(x['id'],x['url'])
        if args.raw:check_raw(args.raw,x,hopper)
    check_releases(args.raw,args.links)
    print('16 documents, 16 Git files, 9 release records.',
          'Original documents, release body text and anchors checked.' if args.raw else 'Pins only, no raw bodies read.')
    b=subprocess.check_output([sys.executable,'-B',str(HERE/'histories.py')])
    assert b==(HERE/'results.txt').read_bytes()
    print('Reproduced the 625-history partition, worksheet and sensitivity checks.')

if __name__=='__main__':
    main()
