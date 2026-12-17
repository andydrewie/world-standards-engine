"""Ex ante selected authorization conjunctions. Independent generated desk checks, no population claim."""
import itertools
from collections import Counter
from wse.commerce import regulation as r
DAY='2026-12-15'
def states(f,action=DAY,known=DAY):
 q=r.screen(action,known,f)
 assert not q['authorized'] and not q['executed']
 return q['status'],{item['id']:item['status'] for item in q['findings']}
def licensed():
    c=Counter()
    windows=[('2026-11-14','2026-12-31',True),(DAY,DAY,True),('2026-11-14','2026-12-14',False),('2026-12-16','2026-12-31',False),(DAY,None,False),(None,DAY,False)]
    flags=[None,False,True]
    for dest,leg,report,hq,listed,cloud,window,allows,denied in itertools.product(
        ('JP','TW','SG'),('export','reexport','in-country'),(False,True),(False,True),(False,True),(False,True),windows,flags,flags):
        lo,hi,current=window
        origin='US' if leg=='export' else dest if leg=='in-country' else 'JP' if dest!='JP' else 'TW'
        f=r.example() | dict(origin=origin,destination=dest,leg=leg,licenseMatches=True,licenseFrom=lo,licenseThrough=hi,licenseConditions=allows,licenseDenied=denied,noticeGiven=False)
        if report:f.update(userHQ='US',consigneeHQ='US',reportPlan=True)
        if hq:f.update(parentHQ='CN')
        if listed:f.update(listedRestriction=True)
        if cloud:f.update(dataCenter=True,groupAccess=True,aggregateTPP=12000001)
        summary,rows=states(f)
        expected='block' if denied is True or allows is False else 'supported' if current and allows is True and denied is False else 'open'
        assert summary==expected,(f,summary,expected)
        for k,t in [('rs',dest=='SG' and not report),('hq',hq),('list',listed),('cloud',cloud)]:assert rows['ear.'+k]==(expected if t else 'outside')
        c[expected]+=1
    print('affirmative license claim',sum(c.values()),c)
def unlicensed():
    c=Counter()
    for dest,report,hq1,hq2,hq3,hq4,notice in itertools.product(
        ('JP','TW','SG'),(False,True),('US','SG','CN','MO'),('US','SG','CN','MO'),('US','SG','CN','MO'),('US','SG','CN','MO'),(False,True,None)):
        f=r.example()|dict(destination=dest,reportPlan=report,userHQ=hq1,parentHQ=hq2,consigneeHQ=hq3,consigneeParentHQ=hq4,noticeGiven=notice,
                           licenseMatches=False,licenseConditions=None,licenseFrom=None,licenseThrough=None)
        a='US' in (hq1,hq2)
        b='US' in (hq3,hq4)
        rs='outside' if (dest!='SG' or report and a and b) else 'block' if not report or not(a or b) else 'open'
        hq='block' if {hq1,hq2}&{'CN','MO'} else 'outside'
        expected='block' if 'block' in (hq,rs) else 'open' if 'open' in (hq,rs) else {True:'supported',False:'block',None:'open'}[notice]
        summary,rows=states(f)
        assert summary==expected and rows['ear.rs']==rs and rows['ear.hq']==hq
        c[expected]+=1
    print('confirmed absence and selected HQ, notice',sum(c.values()),c)
def edge():
    f=r.example()|dict(destination='JP',licenseMatches=False,licenseConditions=None,licenseFrom=None,licenseThrough=None,noticeGiven=True)
    for patch in ({'licenseDenied':None},{'licenseConditions':False},{'userHQ':'RU'},{'userHQ':'CN'}, {'userHQ':'MO'},{'consigneeHQ':'CN'},{'kycVerified':None}):
        state,rows=states(f|patch)
        print('JP leg',patch,state,'permission',rows['ear.permission'],'headquarters',rows['ear.hq'])
    for a,k in [('2026-11-17',DAY),('2026-11-18',DAY),('2026-11-19','2026-11-18'),('2026-11-19','2026-11-19'),(DAY,'2026-11-19'),('2026-12-16',DAY)]:
        state,rows=states(f|dict(destination='SG'),a,k)
        print('SG date',a,k,state,'rs',rows['ear.rs'])
if __name__=="__main__":
 licensed()
 unlicensed()
 edge()
