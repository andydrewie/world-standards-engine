from wse.commerce.ecosystem import ROOT,records,index
from pathlib import Path
import sys,gzip,os,json,re,unicodedata,subprocess,hashlib
from lxml import html,etree
from functools import lru_cache
from collections import Counter,defaultdict
D=Path(os.environ['D']);R=Path(os.environ['R'])
paths={'UP':'nv-chain','DN':'nv-down/receipts-v2','EN':'nv-env','FN':'nv-fin'}
allrows=index('2026-12-17')['links']
rows=sorted([z for z in allrows if z['id'][:2] in paths],key=lambda z:z['id'])
byid={z['id']:z for z in rows}
def digest(b):return hashlib.sha256(b).hexdigest()
def files():
 result={}
 for p in paths:
  for f in (R/paths[p]).iterdir():
   if not f.is_file(): continue
   if p=='UP' and f.suffix!='.gz' or p=='FN' and f.suffix!='.body' or p=='EN' and f.suffix not in ['.pdf','.html','.xlsx','.csv','.docx','.json','.htm']:continue
   b=loadraw(f)
   result[p,digest(b)]=f
 return result
def loadraw(f):return gzip.decompress(f.read_bytes()) if f.suffix=='.gz' else f.read_bytes()
def get_file(r):
 return matched()[r['id'][:2],r['sha256']]
@lru_cache
def matched():
 return {(p,h):R/paths[p]/f for p,h,f in json.loads((D/'receiptmap.json').read_text())}
def raw(i):
 r=byid[i]
 b=loadraw(get_file(r))
 assert digest(b)==r['sha256']
 return b
def norm(s): return ' '.join(unicodedata.normalize('NFKC',s).split())
@lru_cache(maxsize=28)
def extract(i):
 b=raw(i)
 if b[:4]==b'%PDF':
  return '\f'.join(norm(x) for x in subprocess.check_output(['pdftotext','-layout','-','-'],input=b).decode().split('\f'))
 try:t=html.fromstring(b.decode('utf-8-sig'))
 except (ValueError,UnicodeDecodeError):t=html.fromstring(b)
 for item in t.xpath('//script|//style|//noscript|//template|//*[name()="ix:header"]|//*[name()="ix:hidden"]'):
  if item.getparent() is not None:item.drop_tree()
 return norm(' '.join(t.itertext()))
def show(ks,pat,side=78,limit=4):
 for i in ks.split():
  if i not in byid:print('missing',i);continue
  z=byid[i]
  print(i,z['source'],z['known'],z['overlap'])
  x=extract(i);n=0;stop=0
  for m in re.finditer(pat,x,re.I):
   if m.start()<stop:continue
   start=max(stop,m.start()-side)
   stop=min(len(x),m.end()+side)
   s=x[start:stop]
   print(str(x[:m.start()].count('\f')+1)+'@'+str(m.start()),s[:345])
   n+=1
   if n>=limit:break
def source(u):
 x=json.load(open(ROOT/('nv-'+u['lane'])/'sources.json'))
 if u['lane']=='upstream':return x['sources'][u['source']]
 if u['lane']=='downstream':x=x['sourceRecords']
 if u['lane']=='finance':x=x['sources']
 return next((m for m in x if m['id']==u['source'] or m['id']=='FN-'+u['source']),None)
if __name__=='__main__':
 if sys.argv[1]=='files':
  fs=files();keys=sorted(set((z['id'][:2],z['sha256']) for z in rows))
  print('key pairs',len(keys),'found',sum(k in fs for k in keys))
  print('not matched',[(z['id'],z['source']) for z in rows if (z['id'][:2],z['sha256']) not in fs][:30])
  (D/'receiptmap.json').write_text(json.dumps([[p,h,fs[p,h].name] for p,h in keys if (p,h) in fs],indent=1))
 else:show(*sys.argv[1:3],*map(int,sys.argv[3:]))
