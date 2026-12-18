#!/usr/bin/env python3
"""Verify the private exercise without network access. Optional --raw path for originals."""
import argparse
from datetime import date, datetime
import gzip
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlparse

HERE=Path(__file__).resolve().parent
PINS={
 'sources.json':'18ff1282c042aec705b7226f37c852146431b5e6fcbd351ccea4a8ab22b4d766',
 'compare.py':'00da85a6c62368cc8cebf8ab111103d2cf156f40ee633fdd91d0f42b5f70658a',
 'first.txt':'ceca0de8e059e017e25213e11d809a6b142d37a85ff1b58532f26d0d001de623'
}
HOSTS={'www.bis.gov','www.govinfo.gov','www.federalregister.gov',
       'public-inspection.federalregister.gov','docs.oracle.com','www.oracle.com'}

class Sections(HTMLParser):
    """Whole-page text and each historical Oracle heading identified by #F..."""
    def __init__(self):
        super().__init__()
        self.section='html'
        self.out={'html':[]}
        self.skip=False

    def handle_starttag(self, tag, attrs):
        key=dict(attrs).get('id','') or ''
        if re.fullmatch(r'F[0-9]+',key):
            self.section='#'+key
            self.out[self.section]=[]
        if tag in ('style','script'):
            self.skip=True

    def handle_endtag(self,tag):
        if tag in ('style','script'):
            self.skip=False

    def handle_data(self,s):
        if not self.skip:
            self.out['html'].append(s)
            if self.section!='html':
                self.out[self.section].append(s)

def norm(txt):
    return re.sub(r'\s+', '',txt).casefold()

def assets(folder,row):
    key=row['id']
    fn=folder/key
    data=fn.read_bytes() if fn.is_file() else gzip.decompress((folder/(key+'.gz')).read_bytes())
    if len(data)!=row['bytes'] or sha256(data).hexdigest()!=row['sha256']:
        raise ValueError(f'{key} body differs. Check edition, redirect, and mutable metadata.')
    if data.startswith(b'%PDF'):
        text=subprocess.run(['pdftotext','-layout','-','-'],input=data,check=True,
                            stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout.decode()
        return dict(enumerate(text.split('\f'),1))
    if data.lstrip().startswith(b'{'):
        obj=json.loads(data)
        return {'json':json.dumps({k:obj[k] for k in ['filed_at','publication_date']})}
    html=data.decode('utf-8',errors='replace')
    parser=Sections()
    parser.feed(html)
    parser.close()
    return {'source':html,**{k:' '.join(v) for k,v in parser.out.items()}}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--raw',type=Path,help='original files named by ID, uncompressed or ID.gz')
    ap.add_argument('--links',action='store_true',help='list official document URLs')
    args=ap.parse_args()
    if not __debug__:
        raise RuntimeError('Use Python without optimization')
    for file,h in PINS.items():
        assert sha256((HERE/file).read_bytes()).hexdigest()==h,file
    data=json.loads((HERE/'sources.json').read_text())
    rows=data['records']
    assert len({r['id'] for r in rows})==len(rows)==19
    assert len({r['sha256'] for r in rows})==len(rows)
    problems=[]
    n=0
    for row in rows:
        k=row['id']
        if args.links:print(k,row['url'])
        url=urlparse(row['url'])
        assert url.scheme=='https' and url.hostname in HOSTS
        assert re.fullmatch('[0-9a-f]{64}',row['sha256']) and row['bytes']>0
        label=row['dateLabel']
        d=date.fromisoformat(label+'-01' if len(label)==7 else label)
        observed=datetime.fromisoformat(row['retrievedUTC'].replace('Z','+00:00'))
        assert d<=observed.date()==date(2026,12,17)
        if args.raw:
            parts=assets(args.raw,row)
        for selector,*snips in row['passages']:
            assert snips and (isinstance(selector,int) and selector>0 or
                              isinstance(selector,str) and re.fullmatch(r'html|source|json|#F[0-9]+',selector))
            n+=len(snips)
            if args.raw:
                for s in snips:
                    if norm(s) not in norm(parts.get(selector,'')):
                        problems.append((k,selector,s))
    if problems:
        raise ValueError(problems)
    print(len(rows),'official references,',n,'fragments.',
          'Body hashes and fragments checked.' if args.raw else 'Catalog integrity only. Originals not read.')
    days=lambda a,b:(date.fromisoformat(b)-date.fromisoformat(a)).days
    assert [days(d,'2021-02-16') for d in ['2020-12-18','2020-12-22']]==[60,56]
    assert [days('2021-03-31',d) for d in ['2021-04-08','2021-04-09']]==[8,9]
    print('Calendar differences verified. No time-of-receipt inference.')
    rerun=subprocess.check_output([sys.executable,'-B',str(HERE/'compare.py'),'--table'])
    assert rerun==(HERE/'first.txt').read_bytes()
    print('Reproduced the first 32 x 4 exercise and sensitivities from the sealed worksheet.')

if __name__=='__main__':
    main()
