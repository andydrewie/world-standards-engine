"""Falsify filing-date availability and force chronology errors on copies only."""
from copy import deepcopy
from datetime import date,timedelta
from email.utils import parsedate_to_datetime
from verify import checks,select,load,DOCS,NY,DISSEMINATION,require

def invalidate(sources,events,change):
    s,e=deepcopy(sources),deepcopy(events)
    change(s,e)
    try:checks(s,e)
    except ValueError:return
    raise RuntimeError('impossible chronology was accepted')

s=load('sources.json')['source']
events=load('clock.json')['records']
publish=date.fromisoformat(DISSEMINATION)
print('Source   False early calendar days from naïve Filed date')
for k in sorted(DOCS):
    filed=date.fromisoformat(s[k]['filingDate'])
    day=filed
    n=0
    while day<publish:
        eligible=select(events,day.isoformat())
        require(not any(k in e['sources'] for e in eligible),'premature document')
        n+=1
        day+=timedelta(days=1)
    print(k,n)
    require(any(k in e['sources'] for e in select(events,DISSEMINATION)),'release missing')
    invalidate(s,events,lambda a,e:a[k].update(archivePublicDay=a[k]['filingDate']))
for name,wrong_day in [('comment','2025-07-22'),('plans','2023-10-31'),('response','2025-07-31'),
                       ('completion','2025-09-10'),('comparison','2025-08-27'),('h20Q2','2025-07-27')]:
    invalidate(s,events,lambda a,e:next(x for x in e if x['id']==name).update(publicBy=wrong_day))
early=select(events,'2025-09-10')
require(any(e['id']=='h20Q2' for e in early) and not any(DOCS & set(e['sources']) for e in early),'early set')
hdr=parsedate_to_datetime(s['idx13']['lastModified'])
require(hdr.date().isoformat()=='2026-01-14' and hdr.astimezone(NY).date()==publish,'day mismatch')
print('OK 9 deliberately early variants rejected. Same master timestamp is Jan 13 ET and Jan 14 UTC.')
