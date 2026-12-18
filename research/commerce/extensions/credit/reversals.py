from wse.commerce import library,engine,examples
from copy import deepcopy

def report(title,a,b):
    b["proposal"]["revision"]=a["proposal"]["revision"]+1
    examples.document(a,issue=a["asOf"])
    r=engine.compare(a,b)
    print(title,'prior',r["previous"]["handoff"],r["previous"]["blocking"], 'new',r["current"]["handoff"],r["current"]["blocking"],'join',r["handoff"],r["unresolvedHistory"])
    return r
if __name__=='__main__':
 for kind in ('advance','factor','inventory','reserve','po','credit','guarantee'):
    a=library.case(kind)
    b=library.case(kind)
    a["terms"]["paidMinor"]=1_500_001
    a["proposal"]["amountMinor"]=2_500_000
    report(kind+'-paid',a,b)
    c=deepcopy(b)
    c["terms"]["paidMinor"]=1_500_001
    examples.document(c,issue=c['asOf'])
    print('control',engine.evaluate(c)['blocking'])
 for kind,attributes in [('reserve',{'security':'none'}),('inventory',{'security':'none'}),('po',{'security':'none'}),('factor',{'security':'none'}),('advance',{'collectionBasis':'denied'}),('factor',{'collectionBasis':'denied'}),('factor',{'security':'disputed'}),('factor',{'security':'first','seniorMinor':1}),('reserve',{'dispute':True}),('advance',{'restriction':'barred'}),('credit',{'fraudConcern':True})]:
    a=library.case(kind);b=library.case(kind)
    a['terms'].update(attributes)
    report(kind+str(attributes),a,b)
