"""Private selected-scope challenge. Derive only fictional files, leave original scores unchanged."""
from copy import deepcopy
import json,sys,hashlib
from pathlib import Path
from review_paths import ROOT
sys.path.insert(0,str(ROOT))
from wse.commerce import parties, role_examples, examples, profile, engine, requirements
from wse.commerce.wire import sha
def file():
    packet=role_examples.fixture('order')
    m=packet['merchant']
    m['asOf']='2026-12-14'
    p=m['proposal']
    p['route']['destination']='JP'
    p['use']='data-center'
    m['entities'].append(dict(id='resource-client',kind='organization',label='Fictional compute client',country='CN',group='G-C'))
    orgs={r['id']:r for r in m['entities']}
    for e in m['entities']:
        if e['country']=='SG':e['country']='JP'
    m['regulatory'].update(destination='JP',userHQ='JP',parentHQ='JP',consigneeHQ='JP',consigneeParentHQ='JP',
        dataCenter=True,groupAccess=True,aggregateTPP=12_000_000,licenseMatches=False,licenseFrom=None,licenseThrough=None,licenseConditions=None)
    examples.document(m,issue='2026-12-02')
    for field in packet['fields']:
        if field['field']=='benefit.recipient':
            field.update(party='resource-client',site='CLIENT-A')
        field.update(identity=sha(orgs[field['party']]),scope=sha(p),site=field['site'].replace('-SG','-JP'))
        for opinion in packet['reviews']:
            if opinion['target']==field['id']:opinion['binding']=sha(field)
    return packet

def evaluate(f):
    r=parties.assess(f)
    assert not any(r['permissions'].values()) and not any(r['merchant']['permissions'].values())
    return dict(inputDigest=sha(f), merchant=r['merchantHandoff'], decision=r['handoff'],
        roleStates={k:v['state'] for k,v in r['slots'].items() if v['state']!='supported'},
        selected={x['id']:x['state'] for x in r['merchant']['checks'] if x['id'].startswith('ear.') or x['id']=='scope.parties'},
        unresolvedRoles=r['open'],holds=r['blocking'],outputDigest=r['digest'])

def run():
    f=file()
    target=next(row for row in f['fields'] if row['field']=='benefit.recipient')
    results={'tenCurrentReviews':evaluate(f)}
    for known,result,lbl in [('2026-12-14','question','questionToday'),('2026-12-14','stop','stopToday'),('2026-12-15','stop','stopKnownTomorrow')]:
        g=deepcopy(f)
        g['reviews'].append(dict(id='specialist-opinion',origin='independent-export-counsel',target=target['id'],
             binding=sha(target),known=known,reviewer='counsel',result=result,**{'from':'2026-12-01','through':'2026-12-31'}))
        results[lbl]=evaluate(g)
        if known=='2026-12-15':
            g['merchant']['asOf']='2026-12-15'
            results['stopAtReceipt']=evaluate(g)
    g=deepcopy(f)
    g['merchant']['regulatory']['endUserVerified']=None
    examples.document(g['merchant'],issue='2026-12-02')
    results['withheldEndUserSignOff']=evaluate(g)
    output={'version':'private-audit/1','trial':'Constructed after reading roletrial. No score change or blindness claim.',
        'modules':{x.__name__:hashlib.sha256(Path(x.__file__).read_bytes()).hexdigest() for x in [parties,role_examples,engine,profile,requirements]},
        'profile':'JP hardware end user and operator. Separate fictional remote beneficiary identified, no file field for indirect purchaser or independently assessed share of center compute. Country label alone establishes no HQ, parent, authority or violation.',
        'projections':'Same complete role-file/1 for worlds with independently asserted 40% and 60% of total compute. Identity opinions alone do not adjudicate 744.23. TPP held at 12000000. No divisions or safety claim.',
        'results':results}
    return output
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
