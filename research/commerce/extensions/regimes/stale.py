"""Independent negative/control comparison. Run after any desk scope repair."""
from probe import deepcopy,profile,engine,e,DAY,build,product,use,cloud,origin,shipment

def experiment(key,source,old,mutation):
    candidate=deepcopy(old)
    candidate['proposal']['revision']+=1
    mutation(candidate)
    specs=profile.required(candidate['action'])
    # All other links can be freshly reviewed. Nothing re-authorizes the challenged record.
    e.document(candidate,keys=set(specs)-{source},issue=DAY)
    assert [i for i in old['evidence'] if i['link']==source]==[i for i in candidate['evidence'] if i['link']==source]
    result=engine.evaluate(candidate)
    good=engine.evaluate(e.document(deepcopy(candidate),keys=[source],issue=DAY))
    assert good['handoff']=='human-review'
    assert not any(good['permissions'].values()) and not any(result['permissions'].values())
    print(key,source,'prior',result['handoff'],result['open'],result['blocking'],'renewed',good['handoff'])
if __name__=='__main__':
    for mutate in (product,use):
        experiment('OFAC-'+mutate.__name__,'screening',build(ofacDirect=True,ofacAuthorization=True),mutate)
    experiment('center-KYC','screening',build(),cloud)
    for mutate in (origin,shipment):
        x=build(destination='JP',licenseMatches=False,licenseFrom=None,licenseThrough=None,licenseConditions=None)
        experiment('unlicensed-notice-'+mutate.__name__,'end-use',x,mutate)
