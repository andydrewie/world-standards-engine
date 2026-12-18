"""An observational equivalence counterexample, not an operational transaction."""
import json,sys
from hashlib import sha256
from pathlib import Path
from review_paths import ROOT
sys.path.insert(0,str(ROOT))
from wse.commerce import regulation as reg
def run():
    d1='2026-11-19'
    d2='2026-12-01'
    d3='2026-12-15'
    f = reg.example() | dict(
        destination='JP', userHQ='JP', parentHQ='JP', consigneeHQ='JP', consigneeParentHQ='JP',
        groupAccess=True, dataCenter=True, aggregateTPP=12_000_000,
        licenseMatches=False, licenseFrom=None, licenseThrough=None, licenseConditions=None)
    def view(d,**patch):
        r=reg.screen(d,d,f|patch)
        assert r['authorized'] is r['executed'] is False
        out={'overall':r['status']}
        for q in r['findings']:
            if q['id'] in ('ear.hq','ear.rs','ear.notice','ear.cloud'):out[q['id']]=q['status']
        return out
    # Same district, item, TPP, one actual local operator and one remote client.
    # The client is known D:5 HQ in both worlds. Compute-share evidence
    # and purchaser identity are outside the projection. No conversion of
    # TPP to utilization is assumed. This does not show either trade is lawful.
    omitted=[
        dict(directOrIndirectD5Purchaser=False,primaryRemoteUserPct=40),
        dict(directOrIndirectD5Purchaser=False,primaryRemoteUserPct=60),
        dict(directOrIndirectD5Purchaser=True,primaryRemoteUserPct=40)]
    for x in omitted:assert not x.keys() & f.keys()
    obs = {d:view(d) for d in [d1,d2,d3]}
    assert all(t['overall']=='supported' and t['ear.cloud']==t['ear.hq']=='outside' for t in obs.values())
    higher=view(d3,aggregateTPP=12_000_001)
    local_change=view(d3,parentHQ='CN')
    unknown=view(d3,endUserVerified=None)
    assert higher['ear.cloud']=='block' and local_change['ear.hq']=='block'
    assert unknown['overall']=='open'
    return {'examinedModuleSHA256':sha256(Path(reg.__file__).read_bytes()).hexdigest(),
            'authority':['91 FR 74973, 74977–78','15 CFR 744.23(a)(3)(i)(A), 744.24(a)(1)',
                         'BIS Remote Access Rule FAQ 2026-12-01 p1 Q1 A1'],
            'omittedFactsForIndependentReview':omitted,
            'commonAC8ProfileInput':f,'unchangedOutputPerDay':obs,
            'controlsOnDecember15':{'moreTPP':higher,'changedUltimateParentHQ':local_change,'withheldEndUserSignoff':unknown},
            'interpretation':'The preamble covers acting for entities beyond named physical users. Require a separate purchaser and beneficiary check at any TPP. Withhold end-user signoff if unresolved. Neither 40% nor 50% confers permission.'}
if __name__=='__main__':print(json.dumps(run(),indent=2,ensure_ascii=False))
