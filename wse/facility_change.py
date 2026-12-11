"""Map site-specific simulation evidence into the shared Lean evaluator."""

from .evidence import mapped_claims

PREFIX = 'tw.fac.use.'
REGULATION = 'wse.src.tw.building-use-regulations.20250513'
CITY_DIRECTIONS = 'wse.src.tw.new-taipei.small-change-of-use.20220912'
BUILDING_ACT = 'wse.src.tw.building-act.20220511'
COMMENCEMENT_ACT = 'wse.src.tw.central-regulation-standard-act.20040519'
PUBLISHED = '2025-05-13'
EFFECTIVE = '2025-05-15'
REVIEW_THROUGH = '2026-12-11'
ISSUED = '2026-12-01'
CHECKED = '2026-12-11'
ORDER_ISSUED = '2026-12-03'
EXEMPTION_LIMIT_M2 = 500
PERMIT_LABELS = {
    'missing': ('Final authorization record unavailable.', '最終核准文件未提供。'),
    'issued': (f'Final City approval for this floor and use, issued {ISSUED}.', f'市府於 {ISSUED} 核發的同址同用途最終核准。'),
    'construction-consent': ('Interim construction consent only. The fictional status check confirms no final approval.',
                             '僅有施工同意文件；假設查核確認尚未取得最終核准。'),
    'wrong-building': ('Final authorization identifies a different building.', '最終核准文件所載建築物不同。'),
    'not-issued': ('Fictional City status check confirms no final approval for this use.', '假設市府查核確認尚未核發該用途最終核准。'),
}


def _pair(en, zh):
    return {'en': en, 'zh-Hant': zh}


def _row(id, label, value, kind, **details):
    return {'id': id, 'label': _pair(*label), 'value': _pair(*value), 'kind': kind, **details}


def _state(value):
    return 'unknown' if value is None else 'yes' if value else 'no'


def _claims(facts, **reference):
    return mapped_claims('hypothetical-facility-record', {'state': 'available',
                         'facts': {PREFIX + key: value for key, value in facts.items()}}, **reference)


def _permit_state(permit, action, knowledge):
    if permit == 'issued' and ISSUED <= min(action, knowledge):
        return 'yes'
    if permit in {'not-issued', 'construction-consent'} and action == CHECKED and knowledge >= CHECKED:
        return 'no'
    return 'unknown'


def prepare(company, parameters):
    action, knowledge = parameters['actionDate'], parameters['knowledgeDate']
    variant = parameters['variant']
    inputs = parameters.get('inputs', {})
    office = inputs.get('proposedUse', 'office') == 'office'
    new_taipei = inputs.get('siteJurisdiction', 'new-taipei') == 'new-taipei'
    prior_operation = variant == 'operation-started'
    permit = inputs.get('permitRecord', 'not-issued' if prior_operation else 'missing')
    area = None if variant == 'exemption-unresolved' else 499 if variant == 'small-scale-exempt' else 500
    reviewed = (EFFECTIVE <= action <= REVIEW_THROUGH and PUBLISHED <= knowledge <= REVIEW_THROUGH)
    # The simulation fixes commercial zone, first floor and applicable planning confirmation.
    size_exemption = area < EXEMPTION_LIMIT_M2 if area is not None else None
    exemption_state = _state(size_exemption if new_taipei and reviewed else None)
    scope = _state(True if new_taipei and reviewed else None)
    permit_state = _permit_state(permit, action, knowledge) if new_taipei and reviewed else 'unknown'
    order_known = prior_operation and ORDER_ISSUED <= min(action, knowledge)
    order_state = _state(order_known if not prior_operation or order_known else None)
    facility_id = f'sim-{company["id"]}-new-taipei-c2'
    matched = {'companyId': company['id'], 'actor': company['taiwanIssuer'], 'facilityId': facility_id,
               'actionDate': action, 'asOf': knowledge, 'variant': variant}
    scoped = _claims({'scopeKnown': scope, 'groupChanges': _state(office), 'localExemption': exemption_state,
                      'landAndReview': scope}, **matched, sourceId=CITY_DIRECTIONS, recordId=f'{facility_id}-site-dossier')
    approval = _claims({'finalApproval': permit_state}, **matched, sourceId=REGULATION,
                       recordId=f'{facility_id}-permit-{permit}')
    occurrence = _claims({'correctionOrderReceived': order_state,
                          'correctionClosed': 'no' if order_known else 'unknown'},
                         **matched, sourceId=BUILDING_ACT, recordId=f'{facility_id}-corrective-order')
    claims = {}
    for alternative, proposed in (('proceed-with-change', 'yes'), ('defer-change', 'no')):
        claims[alternative] = [scoped, approval, occurrence,
                               _claims({'proposed': proposed}, **matched, decisionAlternative=alternative)]

    gaps = []
    if not new_taipei:
        gaps.append('The building authority is outside the reviewed New Taipei City route.')
    if not reviewed:
        gaps.append('The selected action or knowledge date is outside the reviewed building-use editions.')
    facts = [
        _row('site', ('Fictional site', '假設場址'),
             (f'{facility_id}, ordinary New Taipei commercial-zone site, first whole floor.' if new_taipei else 'Site authority outside the reviewed New Taipei rule.',
              f'{facility_id}，新北市一般商業區，地面第一層整層。' if new_taipei else '場址主管機關超出經檢視的新北市範圍。'), 'hypothetical'),
        _row('original-use', ('Existing authorized use', '原核定用途'), ('C-2 warehouse, matched fictional occupancy permit.', 'C-2 倉庫，假設原使用執照範圍相符。'), 'hypothetical'),
        _row('new-use', ('Selected use', '選定用途'), ('G-2 general office.', 'G-2 一般辦公室。') if office else ('Retain C-2 storage.', '維持 C-2 倉儲。'), 'hypothetical'),
        _row('area', ('Whole-floor area', '整層樓地板面積'), (f'{area} m².', f'{area} 平方公尺。') if area is not None else ('Measured area unavailable.', '實測面積未提供。'),
             'hypothetical' if area is not None else 'missing'),
        _row('exemption-limit', ('City scale criterion', '市府規模要件'),
             ('General office in the selected commercial zone, floors 1–14, strictly less than 500 m² and City confirmation of permitted land use.',
              '指定商業區內的一般辦公室，第 1 至 14 層，樓地板面積小於 500 平方公尺，並須經市府確認符合容許使用。'),
             'public-evidence', sourceId=CITY_DIRECTIONS),
        _row('national-edition', ('National edition dates', '全國法規版本日期'),
             (f'This edition was published on {PUBLISHED} and took effect on {EFFECTIVE} under Article 13.',
              f'本版本於 {PUBLISHED} 發布，依中央法規標準法第 13 條於 {EFFECTIVE} 生效。'),
             'public-evidence', sourceId=COMMENCEMENT_ACT),
        _row('dossier', ('Planning and design review', '土地使用與設計檢討'),
             ('Fictional City confirmation of permitted land use and applicable building review for the identified floor.',
              '假設市府確認該樓層符合土地容許使用及適用建築檢討。') if new_taipei else ('Competent authority and review documents unavailable.', '未取得主管機關及檢討文件。'),
             'hypothetical' if new_taipei else 'missing'),
        _row('approval', ('Changed-use approval', '變更使用核准'), PERMIT_LABELS[permit],
             'missing' if permit == 'missing' else 'hypothetical', sourceId=REGULATION),
    ]
    if permit == 'issued' and permit_state == 'unknown' and new_taipei and reviewed:
        facts.append(_row('approval-date-gap', ('Authorization timing', '核准時間'),
                          ('The specimen issue date is after the action or knowledge date.', '假設核發日遲於使用日或證據基準日。'), 'derived'))
    if prior_operation:
        facts.append(_row('occurrence', ('Prior use and corrective order', '先前使用及改正命令'),
                          ('Fictional prior use began 2026-11-18. The 2026-12-03 corrective order has no recorded closure.',
                           '假設已於 2026-11-18 變更使用；2026-12-03 的改正命令尚無結案紀錄。') if order_known else
                          ('Order unavailable within the selected knowledge date.', '所選證據基準日尚無該命令。'),
                          'hypothetical' if order_known else 'missing', sourceId=BUILDING_ACT))
        if order_known:
            facts.append(_row('statutory-range', ('Statutory administrative fine range', '法定行政罰鍰範圍'),
                              ('NT$60,000–300,000 for the scoped infringement under Article 91. The simulation records no imposed fine.',
                               '第 91 條所列該項違規的法定罰鍰為新臺幣 6 萬元至 30 萬元；本案例未紀錄實際科處金額。'),
                              'public-evidence', sourceId=BUILDING_ACT))
    private = [
        _row('actual-dossier', ('Actual premises documents', '實際場址文件'),
             ('Company configuration supplies issuer identity. This decision does not assert a real site, lease, use, purchase or city approval for the issuer.',
              '公司設定提供發行人識別；案例並未認定公司有實際場址、租約、用途、收購或市府核准。'), 'missing'),
        _row('cost', ('Compliance and delay estimates', '合規與延遲成本估計'),
             ('Obtain quotes for plans, inspections and any retrofit, plus relocation or deferral costs and schedule exposure.',
              '須估算圖說、查驗、必要改善、搬遷或延後的支出及時程影響。'), 'missing'),
    ]
    return {'claims': claims, 'sources': [], 'gaps': gaps, 'hypothetical': True,
            'coverageSourceIds': [REGULATION, COMMENCEMENT_ACT] if not reviewed else [], 'evidence': {
        'title': _pair('Facility decision evidence', '場址決策證據'),
        'sections': [{'id': 'route', 'title': _pair('Permitting route and simulation', '許可途徑與假設'), 'rows': facts},
                     {'id': 'private', 'title': _pair('Private and commercial evidence', '內部與商業證據'), 'rows': private}],
    }}
