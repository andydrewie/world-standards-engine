"""Separate local text corroboration. No originals bundled, uploads, or network use."""
from pathlib import Path
from hashlib import sha256
import argparse,json,re,subprocess
from lxml import html
from xml.etree import ElementTree
from verify import HERE,load,require,first_document

# Ranges are one-indexed and inclusive. HTML uses this projection, not browser line numbers.
RANGES={
    'c192':[(6,6),(12,16),(19,19),(20,20),(21,21),(22,22),(23,23),(24,27),(29,30),(32,33),(34,35)],
    'f192':[(19,27),(29,35)], 'staff':[(1,1),(2,2)], 'close':[(1,1)],
    'process':[(153,156)], 'guide':[(139,141)],'non':[(154,165)],'data':[(156,160)],
    'pds':[(6,6),(38,38)],'oct23':[(1,1),(34,34)],'g100':[(1,1)],'g101':[(1,1)],
    'A17':[(33,37)],'A24':[(33,33)],'a24':[(494,494)],'b24':[(1007,1007)],
    'c24':[(1063,1063)],'d24':[(1052,1052)],'a25':[(521,521),(1817,1817)],
    'k0':[(33,34)],'k1':[(33,40)],'k2':[(33,40)],
    'pr1':[(10,12)],'pr2':[(10,13)],'cfo1':[(43,44),(150,150)],
    'cfo2':[(46,47),(107,113),(133,137)],
    'q1':[(621,621),(719,721)],'q2':[(656,656),(687,689),(768,770),(790,790),(1010,1010)],
    'q3':[(1054,1054)],'ann':[(240,240)],
}
LOOK=['A17','A24','a23','a24','b24','c24','d24','a25']

def plain(s):return ' '.join(s.split())

def visible(body):
    h=html.fromstring(body,parser=html.HTMLParser(encoding='utf8'))
    for tag in h.xpath('//script|//style|//noscript'):tag.drop_tree()
    for tag in h.xpath('//div|//p|//li|//br|//tr'):tag.tail='\n'+(tag.tail or '')
    return [plain(x) for x in h.text_content().splitlines() if x.strip()]

def projection(k,path):
    b=path.read_bytes()
    if b.startswith(b'%PDF'):
        t=subprocess.run(['pdftotext','-layout','-','-'],input=b,stdout=subprocess.PIPE,check=True).stdout
        return [plain(x) for x in t.decode('utf-8').rstrip('\f').split('\f')]
    if k in ('g100','g101'):
        return [plain(''.join(ElementTree.fromstring(b).itertext()))]
    if k=='f192':b=first_document(b)
    return visible(b)

def measure(directory):
    src=load('sources.json')['source']
    data={}
    for k in sorted(set(LOOK)|set(RANGES)):
        path=directory/k
        require(sha256(path.read_bytes()).hexdigest()==src[k]['sha256'],'unmatched bytes '+k)
        data[k]=projection(k,path)
    out={'selection':'SHA256 of UTF-8, LF-joined projected HTML lines, normalized PDF pages or visible XML body. Inclusive one-indexed ranges defined by passages.py. Scope and caveats in README.',
         'passages':{},'letters':{},'literalH20':{}}
    for k,bounds in RANGES.items():
        rows=[]
        for start,stop in bounds:
            seq=data[k][start-1:stop]
            require(len(seq)==1+stop-start,'missing span '+k)
            b='\n'.join(seq).encode('utf8')
            rows.append(dict(first=start,last=stop,bytes=len(b),sha256=sha256(b).hexdigest()))
        out['passages'][k]=rows
    require(data['c192'][18:35]==data['f192'][18:35],'issuer representations')
    def clean(s):return re.sub(r'[^a-z0-9]+','',s.casefold())
    staff=clean(' '.join(data['staff']).replace('July 22, 2025 Page 2',''))
    for number,n in enumerate([19,29,32,34],1):
        query=clean(data['c192'][n-1])
        require(query[0]==str(number) and query[1:] in staff,'corresponding comment')
        out['letters'][str(number)]={'comparedAlphanumericLength':len(query)-1,
          'alphanumericSHA256':sha256(query[1:].encode()).hexdigest()}
    for k in LOOK:
        t=' '.join(data[k])
        m=re.findall(r'(?i)(?<![a-z0-9])H20(?![a-z0-9])',t)
        require(not m,'literal H20 found in '+k)
        out['literalH20'][k]=len(m)
    for k in ['a24','b24','c24','d24','a25']:
        require('NAC,” process has not resulted in approvals for exports of products to customers in China'
                in ' '.join(data[k]),'NAC characterization '+k)
    require('4,538' in data['cfo1'][149] and '(180)4,538 4,358' in data['cfo2'][107],'charge')
    require(4538-180==4358,'arithmetic')
    require(all('All Other' in data[k][n] for k,n in [('a25',1816),('q1',620)]),'old table')
    require(data['q2'][655]=='Compute & NetworkingGraphicsTotal' and
            data['q2'][687]=='Consolidated income before income tax','new table')
    require('In the second quarter, we recognized approximately $650 million' in data['q2'][769]
            and 'unrestricted customer outside of China' in data['q2'][769],'Q2 timing')
    require('minimal alternative use' in data['f192'][22] and
            'not a market outside of China for H20' in data['f192'][22],'scope of statement')
    require('we had notified the USG at that time' in data['f192'][20],'plans')
    require('20 business days' in data['process'][154],'minimum public delay')
    require('private-to-public' in data['pds'][37],'technical documentation')
    require('Effective November 17, 2023' in data['oct23'][33] and '740.8' in data['oct23'][33],
            'NAC edition')
    require('May 28, 2025' in data['staff'][0] and 'May 28, 2025' not in data['close'][0]
            and 'completed our review of your filings' in data['close'][0],'letter headings')
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path)
    got=measure(p.parse_args().cache)
    expected=json.loads((HERE/'passages.json').read_text())
    require(expected==got,'text mismatch')
    print('OK',sum(len(r) for r in got['passages'].values()),'passage pins, four matched questions,',
          'eight bounded prior-form checks, Q1/Q2/issuer chronology controls')
