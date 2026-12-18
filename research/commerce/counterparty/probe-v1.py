from wse.commerce.examples import example, document, observation
from wse.commerce.engine import evaluate, compare
from copy import deepcopy
for field, value in [('account','A2'),('amountMinor', 3400000),('invoice','I2'),('contract','K2'),('roles.beneficiary','affiliate'),('roles.seller','affiliate'),('roles.buyer','other-bank')]:
    x=example("advance")
    y=deepcopy(x)
    y['proposal']['revision']=2
    if field.startswith('roles.'):
        y['proposal']['roles'][field.split('.')[1]]=value
    else:
        y['proposal'][field]=value
    d=compare(x,y)
    print(field,d['current']['handoff'],d['current']['open'], 'retained',sorted(set(d['retainedSupport']) & {'identity','ownership','collection','account','authority','beneficiary-right','mandate','contract'}))
    if field == 'roles.beneficiary':
        y["terms"]["collectionBasis"]="mandate"
        document(y,keys=['screening','identity','account','collection','exposure'])
        e=evaluate(y)
        print(field,'relinked',e['handoff'],e['open'])
x=example('export')
x['proposal']['roles']['controller']='other-bank'
document(x)
e=evaluate(x)
print('controller mismatch',e['handoff'],e['open'])
x=example('advance')
v=observation(x,'account')
v['value']=False
a=dict(v,id='v2',source='r2',access='private',value=None,recordedOn='2026-12-10',supersedes=[v['id']])
b=dict(v,id='v3',source='r3',value=True,issuer='other',origin='other-root',recordedOn='2026-12-05')
x['evidence']+=[b]
print('before private correction',evaluate(x)['handoff'])
x['evidence']+=[a]
print('with private correction',evaluate(x)['handoff'])
