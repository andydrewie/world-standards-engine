from wse.commerce import facility_examples,facility,examples
from copy import deepcopy

def renew(q):
 q["review"]["subject"]=facility.common_basis(q["packets"],q["pool"],q["review"])
 return q

def show(label,b):
 z=facility.review(b)
 print(label,z["proposedFundingHandoff"],z["reviewState"],z["tests"]["shared-claims"], z['allocation']['maximum'], z['independentInstrument']['handoff'], z['jointReview']['commonEvidence']['funding'])

def conflict(root,visibility):
 b=facility_examples.fixture("separate")
 p=b['packets']['export']
 r=deepcopy(examples.observation(p,'contract'))
 r.update(id="search-registration",source=b["review"]["front"],issuer=b['review']['verifier'],origin="register",roots=[root],access=visibility)
 p['evidence'].append(r)
 return renew(b)

def nonjoined(vis):
 b=facility_examples.fixture('balanced')
 c=facility_examples.fixture('other-claim')['packets']['inventory']['terms']['claims'][0]
 c["asset"]=b['pool']['origin']
 b["packets"]["credit"]["terms"]["claims"]=[c]
 if vis=='none':
  b["review"]=None
 else:
  b['review']['access']=vis; renew(b)
 return b
if __name__=='__main__':
 for visibility,root in [('review','credit-file'),('review','other'),('private','credit-file')]:
  show((visibility,root),conflict(root,visibility))
 for vis in ('review','private','none'):
  show(('poolClaim',vis),nonjoined(vis))
