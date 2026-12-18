from read import *
from datetime import date,timedelta
from wse.commerce.ecosystem import LANES, DENIED
from wse.commerce.wire import sha

corpus=records()
def verify(on):
 x=index(on,rows=corpus)
 expected={z['id']:z for z in corpus if z['known']<=on}
 assert {x1['id'] for x1 in x['links']}==expected.keys()
 assert x['permissions']==DENIED and not any(x['permissions'].values())
 assert all(z['maySatisfyTransaction'] is False and z['scope']=='public-context' and z['access']=='public-reference-only' for z in x['links'])
 assert all(v in expected for g in x['overlapGroups'].values() for v in g)
 assert all(g[0]==k for k,g in x['overlapGroups'].items())
 assert x.pop('digest')==sha(x)
 return x['counts']
days=sorted({z['known'] for z in corpus})
checkdays=sorted({day for d in days for day in [d,str(date.fromisoformat(d)-timedelta(days=1))]})
for d in checkdays:verify(d)
print('all reports',len(days),'distinct change days',len(checkdays),'on or one day before checks',verify(days[-1]))
print('all graph status',Counter(z['status'] for z in allrows))

for group in ('UP','DN','EN','FN','All four'):
 selected=rows if group=='All four' else [z for z in rows if z['id'][:2]==group]
 stats=dict(observations=len(selected))
 for key in ['url','sha256','root','overlap','known','issuer']:stats[key]=len({z[key] for z in selected})
 pairs={(z['id'][:2],z['sha256']) for z in selected}
 for p,h in pairs:
  file=matched()[p,h]
  if len(sys.argv)>1:assert digest(loadraw(file))==h
 print(group,stats,'local receipt matches' if len(sys.argv)>1 else 'raw not checked',len(pairs))
 for z in selected:
  s=source(z)
  assert z['known']>=s.get('known',s.get('publicBy'))
  assert z['sha256']==s['sha256'] and z['url']==s['url']
print('catalog projection okay')
groups=defaultdict(list)
for z in rows:groups[z['overlap']].append(z)
print('cross-lane overlap groups',sum(len({z['lane'] for z in g})>1 for g in groups.values()))
for ips in [('UP-067','DN-030'), ('UP-076','UP-077'),('UP-092','UP-093'),('FN-033','DN-103'),('UP-088','EN-007'),('DN-059','DN-107'),('DN-064','DN-065'),('DN-040','DN-041')]:
 a,b=map(byid.get,ips)
 print(*ips,'same overlap',a['overlap']==b['overlap'],'same hash',a['sha256']==b['sha256'],'dates',a['known'],b['known'])
for p in ['ASUS','Hon Hai','Wistron','Quanta Cloud Technology','Samsung Electronics','CoreWeave']:
 links=index('2026-12-17',party=p,rows=corpus)['links']
 print('endpoint only',p, len(links),links[-1]['id'],links[-1]['known'])
