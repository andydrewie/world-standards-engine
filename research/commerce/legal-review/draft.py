"""Proposed future registry records only. This does not change the application."""
import json,sys,hashlib
from pathlib import Path
BASE=Path(__file__).resolve().parent
from review_paths import ROOT
sys.path.insert(0,str(ROOT))
from wse.commerce import requirements, regulation, parties, schema, profile
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def union(a,b):
    return sorted(set(a)|set(b))
def generate():
    reg=ROOT/'research/commerce/regimes'
    req=reg/'interpretations.json'
    src=reg/'sources.json'
    current=json.loads(req.read_text())
    sources={s['id']:s for s in json.loads(src.read_text())['sources']}
    old={k['id']:k for k in current['requirements']}
    registry=requirements.registry()
    live={x['id']:x for x in registry['requirements']}
    assert old['ear.hq']['inputs']==live['ear.hq']['inputs']
    assert all(k in parties.FIELDS for k in ['sale.buyer','site.operator','account.user','benefit.recipient','move.consignee'])
    assert 'end-user' in profile.required('export')
    checks={
        'purchaserForEntity':'A qualified review found a covered on-behalf nexus via a direct or indirect purchaser.',
        'remoteForEntity':'A qualified review found a covered on-behalf nexus via the actual or planned remote user. Review exclusivity or primacy and total-compute scope separately from aggregate TPP.',
        'otherForEntity':'A qualified review found a covered principal or other on-behalf nexus beyond these examples, including any relevant ultimate parent.'}
    opaque='forEntityReviewId'
    added=[*checks,opaque]
    assert not set(added)&set(schema.REGULATORY['properties'])
    cited=['ear74423','ear74424','ear7485','ear772','ear740s1','ear7426','frRemote','bisRemoteFAQ']
    scope=dict(id='scope.forEntity',sourceIds=sorted(cited),authority='law-informed-policy',
        applies='Selected 3A090.a movements from 2026-11-19 within the model, independent of TPP or cloud-access threshold. Check earlier law separately.',
        owner='Export counsel',review='pending-independent-specialist',
        interpretation='Require a current specialist finding on whose behalf this movement is made, including purchasers, intended remote users and other beneficiaries. Fail incomplete, conflicting, stale, wrong-purpose or unbound scope to open. Keep independent adverse triggers and objections.',
        exceptionsAndLimits='This documentation gate is internal. The examples are nonexclusive. Its finding alone never establishes applicability, licensing, authorization or control over another party. It cannot replace related user, end-use, screening, reporting, cloud or license checks.',
        evidence='Permitted dated buyer, agency and service records, role and facility identities, allocation period, linked changes, headquarters and ultimate-parent evidence, independently reviewed knowledge basis and exact legal edition. Opaque ID to private review record only.',
        inputs=['action','knowledge','origin','destination','leg','subjectEAR','eccn','consigneeVerified','endUserVerified','endUseVerified','partiesScreened','userHQ','parentHQ','consigneeHQ','consigneeParentHQ','dataCenter','groupAccess',*added])
    hq=old['ear.hq'] | dict(
        applies='Single-leg selected goods. Evaluate both the named entity and acting on behalf of another covered entity, subject to all scope, knowledge, date, item, use and place conditions.',
        sourceIds=union(old['ear.hq']['sourceIds'],cited),
        inputs=union(old['ear.hq']['inputs'],scope['inputs']),
        interpretation='Keep the pre-19 November review distinct. For the new profile, a substantiated positive on any covered branch triggers the existing conditional authorization review. Unknown branches cannot negate an independent positive. Absent a positive, leave the finding open until every branch is adjudicated for the same file. A covered-purpose judgment must include transaction-time knowledge, destination and entity or ultimate-parent headquarters. Apply the named-user check on its existing terms.',
        exceptionsAndLimits='No automatic inference from country label, payment, business role, groupAccess, threshold, service or ownership alone. Nonexclusive examples in 91 FR 74973. No threshold-safe harbor, generic transition, general assertion about multiple users or conclusion from missing evidence. Review other scope, notices, status and all relief under the applicable rules. Distinct beneficiaries require separately scoped professional dispositions.',
        evidence=scope['evidence']+' Require license coverage for ALL triggered bases. Any material change invalidates the former match until re-established.')
    notice=old['ear.notice'] | dict(
        sourceIds=union(old['ear.notice']['sourceIds'],cited),
        inputs=union(old['ear.notice']['inputs'],scope['inputs']),
        interpretation=old['ear.notice']['interpretation']+' Include every reviewed §744.23 branch in the other-license-requirement inquiry before testing §744.24(e). Unresolved basis stays open unless an independent basis determines the notice treatment. Never substitute a notice for a required license.')
    for entry in [scope,hq,notice]:
        assert set(entry['sourceIds']) <= sources.keys()
        assert set(entry['inputs']) <= set(schema.REGULATORY['properties']) | {'action','knowledge',*added}
        assert set(entry)==set(old['ear.hq'])
    return dict(version='private-draft/1',status='proposed only, pending independent export counsel and implementation review',
        basedOn=dict(requirementsVersion=current['version'],liveRegisterVersion=registry['version'],
            interpreter=regulation._PROFILE,roleFile=parties.VERSION,requirements= digest(req),
            sources=digest(src),sourceAnchors=digest(BASE/'pins.json'),script=digest(Path(__file__))),
        existingUnchanged=['ear.cloud','scope.parties','role-file/1','all frozen trials and scores'],
        proposedForNewEditionOnly=[scope,hq,notice],
        citationsByInformationDay=[
            dict(first='2026-11-18',last='2026-11-18',handling='Preserve legacy screen. Earlier worldwide text and enforcement ambiguity. The 16 November public inspection copy may support an inquiry where available. No later printed edition or December FAQ as contemporaneous evidence.'),
            dict(first='2026-11-19',last='2026-11-30',handling='Apply operative §§744.23 and .24 separately. 91 FR 74973 is published interpretive context. Exclude December FAQ.'),
            dict(first='2026-12-01',last='2026-12-15',handling='Use Dec 1 FAQ as additional interpretive context subject to transaction date and usable edition. No blanket relief or backdating. Recheck amendments.')],
        newControlInputs={
            'triStateBooleans':checks,
            'meaning':dict(positive='Specialist determines the covered legal predicate on this action after checking all elements. Does not decide license sufficiency.',negative='Affirmative documented resolution of this branch, including documented nonapplicability. Never default.',unknown='Missing, withheld, disputed, expired, unscoped or unresolved, including unsupported HQ or beneficiary. Fail to inquiry.'),
            'opaqueReviewPointer':dict(name=opaque,type='nullable bounded local alias',meaning='Join to a scoped authenticated review in the authorized institution. No role or country facts inferred from the ID. Null or unresolved cannot support reliance.'),
            'ownerLink':'New required export-only evidence link for-entity, backed by authenticated review and independent verification. Bind its scope dependency to the license link too.',
            'localDataOnly':'No raw telemetry, official EEI, restricted identity material or reusable exposure digest for another institution. Confirm purpose, necessity, authority and retention before access.'},
        migration='Version wire, schema, profile, kernel commitments, evidence schedule and crosswalk together. New client and server inputs, localized findings, continuity and negative controls required. Fail closed for legacy requests under the new profile. Preserve the prior candidate and benchmark separately.')
if __name__=='__main__':print(json.dumps(generate(),ensure_ascii=False,indent=2))
