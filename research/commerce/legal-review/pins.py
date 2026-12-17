"""Re-read primary public text, no network or project writes. Requires pdftotext."""
from pathlib import Path
from xml.etree import ElementTree as ET
from hashlib import sha256
import json,sys,subprocess,unicodedata,re
BASE=Path(__file__).resolve().parent
from review_paths import ROOT
REGISTRY=ROOT/'research/commerce/regimes/sources.json'
def check(val,label):
    if not val: raise ValueError(label)
def normalize(s):
    return ' '.join(unicodedata.normalize('NFKC',s).split())
def digest(s):
    return sha256(s.encode()).hexdigest()
def p(el):
    return normalize(''.join(el.itertext()))
def section(path,r):
    k=r['source']
    d=r['key'][-10:]
    root=ET.parse(path)
    ps=list(map(p,root.iter('P')))
    out=[]
    def take(loc,i,needle):
        check(needle in ps[i],(k,d,i,needle))
        out.append(dict(locator=loc,PZeroBased=i,textSha256=digest(ps[i])))
    if k=='ear740s1':
        tables=list(root.iter('TABLE'))
        for name,letter,ident in [('Japan','A',5),('Singapore','A',6),('Taiwan','A',6),('China (PRC)','D',5)]:
            table=next(t for t in tables if p(t.find('CAPTION'))=='Country Group '+letter)
            arr=[[p(x) for x in tr.iter('TD')] for tr in table.iter('TR')]
            row=next(z for z in arr if z and z[0]==name)
            check(row[ident]=='X',(name,d))
            out.append(dict(locator='Part 740 Supplement 1, '+letter+':'+str(ident)+' '+name,
                 textSha256=digest('|'.join(row))))
    if k=='ear7402':
        take('§740.2(a)(9)(ii) head and item',29,'(a)(9)(ii)(A)')
        take('§740.2(a)(9)(ii)(A)',30,'3A090')
    if k=='ear74423':
        take('§744.23(a), knowledge chapeau',0,'knowledge')
        take('§744.23(a)(3)(i)(A)',9,'3A090.b' if d=='2026-11-18' else '3A090 (except for 3A090.c)')
        check('for an entity' in ps[9],k)
        if d!='2026-11-18':
            take('§744.23(a)(5)',24,'Back-end exclusion')
            take('§744.23(b)',25,'persons informed')
            take('§744.23(c)',26,'740.2(a)(9)')
            take('§744.23(d)',27,'License review standards')
    if k=='ear74424':
        take('§744.24(a)(1)',0,'more than 12,000,000')
        take('§744.24(a)(1) Note 3',3,'presumptively')
        take('§744.24(b)(1)',5,'No license exceptions')
        take('§744.24(b)(2)',6,'commercial recommender')
        take('§744.24(e)',14,'no other EAR license requirement applies')
    if k=='ear7426':
        take('§742.6(a)(6)(iii)(A)',18,'Worldwide' if d=='2026-11-18' else '3A090')
        if d!='2026-11-18':
            take('§742.6(a)(6)(iii)(A)(1)',19,'Singapore')
            take('§742.6(a)(6)(iii)(A)(1), Note 1',20,'reporting')
    if k=='ear7485':
        for i,n in enumerate(['Purchaser','Intermediate consignee','Ultimate consignee','End-user'],3):
            take('§748.5('+chr(i+96)+') '+n,i,n)
    if k=='ear772':
        for label in ['Aggregate TPP.','End-user.','Knowledge.']:
            take('§772.1 '+label,next(i for i,t in enumerate(ps) if t.startswith(label)),label)
    check(out,k)
    return out
def pdf(path,r):
    pages=subprocess.run(['pdftotext','-raw',str(path),'-'],capture_output=True,check=True).stdout.decode().split('\f')
    out=[]
    def take(loc,page,first,last,needles):
        lines=pages[page-1].splitlines()
        text=normalize(' '.join(lines[first-1:last]))
        for s in needles:check(s in text,(r['key'],page,s))
        out.append(dict(locator=loc,pdfPage=page,rawLineSpanInclusive=[first,last or len(lines)],textSha256=digest(text)))
    if r['source']=='frRemote':
        take('91 FR 74970 DATES',1,1,158,['November 19, 2026'])
        take('91 FR 74973 col. 1 to col. 2, preamble, meaning of for an entity',4,34,80,
          ['on behalf of these entities','purchaser in the transaction (directly or indirectly)','primary (greater than 50 percent of total compute)','examine both end-use controls'])
        take('91 FR 74977 §744.23(a)(3)(i)(A), amendment 15',8,161,187,['15. Revise § 744.23','3A090','for an entity','D:5'])
        take('91 FR 74978 §744.24(a)(1)',9,8,63,['more than 12,000,000','linked data centers'])
        take('91 FR 74979 §744.24(e)',10,16,55,['no other EAR','must inform the recipient'])
    elif r['source']=='bisRemoteFAQ':
        take('BIS Remote Access Rule FAQ Q1 A1, existing access and 744.23 examples',1,1,None,['December 1, 2026','purchaser','exclusive or primary','February 17, 2027'])
        take('BIS Remote Access Rule FAQ Q1 continuation and Q2',2,1,None,['There is no 90-day grace period','aggregate TPP'])
    elif r['source']=='bisMayFAQ':
        take('BIS Q1 A1, June 17 FAQ referring to May 31, 2026 guidance',1,1,None,['June 17, 2026','3A090.a'])
    check(out,r['key'])
    return out
def inspect(raw,supplied=None):
    rows=json.loads(REGISTRY.read_text())['sources']
    if supplied is None:supplied=[json.loads(j.read_text()) for j in sorted(raw.glob('*.receipt'))]
    out=[]
    for r in supplied:
        blob=raw/r['key']
        check(r['httpStatus']==200 and sha256(blob.read_bytes()).hexdigest()==r['sha256'],r['key'])
        registered=next(x for x in rows if x['id']==r['source'])
        m=next(x for x in registered['editions'] if x['url']==r['url'])
        check(r['sha256']==m['sha256'] and r['pinned'],r['key'])
        result=section(blob,r) if r['source'].startswith('ear') else pdf(blob,r)
        out.append(dict(r,locatorPins=result,edition=m['asOf'] or registered['publication'],publication=registered['publication'],
            force='agency guidance' if r['source'].startswith('bis') else 'interim final rule, preamble interpretive' if r['source']=='frRemote' else 'codified text via editorial point-in-time eCFR'))
    return out
if __name__=='__main__':
    d=Path(sys.argv[1])
    if len(sys.argv)>2 and sys.argv[2]=='--make':
        print(json.dumps(dict(normalization='Raw body SHA256, point-in-time P by ElementTree itertext or table TD joined with |. PDF page via pdftotext -raw, one-based line and page. NFKC and collapse whitespace for text SHA256. eCFR edition is snapshot date. For Federal Register and BIS see document date.',sources=inspect(d)),ensure_ascii=False))
    else:
        saved=json.loads((BASE/'pins.json').read_text())['sources']
        out=inspect(d,saved)
        check(saved==out,'changed receipt')
        print('Replayed',len(out),'government payloads and',sum(len(r['locatorPins']) for r in out),'anchors')
