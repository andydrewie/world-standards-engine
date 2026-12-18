"""Second calculation. Recover the cited columns by their page coordinates.
Pass the offline directory containing official PDFs. No network. Uses PyMuPDF.
"""
from pathlib import Path
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import re, json, sys, fitz
ROOT = Path(sys.argv[1])
DIR = Path('research/commerce/adjudication')
data = json.loads((DIR/'controls.json').read_text())
sources = (DIR/'sources.json').read_text()

def column(words, low, high, pat):
    return [t for y,x,t in words if low <= x < high and re.fullmatch(pat,t)]

for item, n, low, high in (('gfs',74,19,20),('sgt',429,42,72),('cdn',56,55,59)):
    key = 'order-'+item
    pdf=(ROOT / key).read_bytes()
    assert sha256(pdf).hexdigest() in sources
    doc=fitz.open(stream=pdf,filetype='pdf')
    result=[]
    for page in range(low,high+1):
        words=sorted((round(y),round(x),t) for x,y,_,_,t,*_ in doc[page-1].get_text('words') if y<730)
        if item=='gfs':
            dates=[]
            dateset = {}
            for y,x,t in words:
                if 142<=x<258 and y>=97:
                    dateset.setdefault(y,[]).append(t)
            dates=[' '.join(v) for v in dateset.values() if re.match(r'\w+ \d+, \d{4}$',' '.join(v))]
            rnums=column(words,116,135,r'\d+')
            amounts=column(words,258,335,r'\$[\d,.]+')
            units=['0']*len(dates)
            fmt='%B %d, %Y'
        elif item=='sgt':
            dates=column(words,84,125,r'\d+/\d+/\d{4}')
            rnums=column(words,54,81,r'\d+')
            amounts=column(words,470,550,r'[\d,]+\.\d\d')
            units=column(words,401,454,r'[\d,]+')
            if page==72:
                assert amounts.pop()=='1,104,732,205.35'
                assert units.pop()=='7,420,496'
            fmt='%m/%d/%Y'
        else:
            fmt='%m/%d/%Y'
            dates=column(words,81,132,r'\d+/\d+/\d{4}')
            rnums=column(words,39,73,r'\d+')
            amounts=column(words,639,748,r'\$[\d,.]+')
            units=['0']*len(dates)
        if item=="cdn" and page==59:
            assert rnums == ["56","57","58","59","60","61"] and len(amounts)==1
            dates,rnums,units=dates[:1],rnums[:1],units[:1]
        lens = [len(k) for k in (dates,rnums,amounts,units)]
        assert len(set(lens))==1,(item, page, lens)
        for d,no,a,q in zip(dates,rnums,amounts,units):
            d=datetime.strptime(d,fmt).date().isoformat()
            result.append((int(no),d,int(Decimal(a.replace(',','').strip('$'))*100),int(q.replace(',',''))))
    assert len(result)==n
    assert [r[0] for r in result]==list(range(1,n+1))
    print(key,'total USD',sum(r[2] for r in result)/100)
    for g in data['tables'][key]['bands']:
        filtered=[z for z in result if g['start']<=z[1]<g['stop']]
        print(g['key'],len(filtered),sum(t[2] for t in filtered),sum(t[3] for t in filtered))
        assert len(filtered)==g['rows'] and sum(t[2] for t in filtered)==g['cents']
        if item=='sgt':assert sum(t[3] for t in filtered)==g['units']
    if item=="cdn":
        # Entry 33 is described as an attempt. The reported schedule values
        # for 57–61 do not lie in the same set of charges as entries 1–56.
        assert result[32][2]==30000000 and result[32][1]>="2020-05-01"
        assert sum(c for i,day,c,q in filtered if i!=33)==1563144214
