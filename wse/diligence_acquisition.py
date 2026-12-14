"""One acquirer's fictional concentration and change-of-control policy."""
from .atlas import fields, input_names, require

EVIDENCE = {
    'sales': ('Controller', '財務主管',
              'Do reconciled sales cover this target, customer, period and currency?',
              '對帳後的營收是否涵蓋本標的、該客戶、期間與幣別？'),
    'terms': ('Deal counsel', '交易法務',
              'Does the signed agreement support the recorded termination right analysis for this deal?',
              '依已簽署合約，這筆交易的終止權判讀有依據嗎？'),
    'stress': ('Commercial lead', '商務主管',
               'Has the team reviewed the interruption scenario against the replacement pipeline?',
               '團隊是否已依替代訂單的實際進度，檢視營收中斷的假設？'),
    'waiver': ('Account lead and counsel', '客戶主管與法務',
               'Has this customer waived the change-of-control termination right in writing for this transaction?',
               '客戶是否已書面同意就本交易放棄控制權變更所生的終止權？'),
}


def fact(key):
    return {'op': 'fact', 'key': key}


# For a material customer with a termination right, require a deal-specific
# waiver before carrying unchanged sales into the committee's price review.
RULES = {
    'revenue': ('Historical revenue reconciles', '歷史營收已核對', fact('sales')),
    'contract': ('Contract interpretation supported', '合約判讀有佐證', fact('terms')),
    'sensitivity': ('Interruption scenario reviewed', '已檢視中斷情境',
                    {'op': 'all', 'args': [fact('sales'), fact('stress')]}),
    'continuity': ('Sales assumption meets buyer policy', '營收假設符合收購方政策',
                   {'op': 'all', 'args': [
                       fact('sales'), fact('terms'),
                       {'op': 'any', 'args': [fact('belowThreshold'), fact('noTerminationRight'),
                                              fact('waiver')]}]}),
}


def validate(ctx):
    fields(ctx, ('subjectId', 'buyerId', 'dealRef', 'preparedOn', 'actionDate', 'period',
                 'unit', 'customerId', 'agreementRef', 'terminationRight', 'thresholdBps',
                 'annualSales', 'customerSales', 'interruptionMonths'))
    input_names(ctx, ('customerId', 'agreementRef'))
    require(ctx['unit'] == 'TWD' and type(ctx['terminationRight']) is bool,
            'Specify whole TWD and a reviewed clause interpretation')
    for key in ('thresholdBps', 'annualSales', 'customerSales', 'interruptionMonths'):
        require(type(ctx[key]) is int and ctx[key] > 0, 'Positive integer required')
    require(ctx['thresholdBps'] <= 10000 and ctx['customerSales'] <= ctx['annualSales']
            and ctx['interruptionMonths'] <= 12, 'Check the policy threshold, annual sales or period')


def analyze(ctx, states):
    customer, total = ctx['customerSales'], ctx['annualSales']
    below = customer * 10000 < total * ctx['thresholdBps']
    derived = {'belowThreshold': 'yes' if below else 'no',
               'noTerminationRight': 'no' if ctx['terminationRight'] else 'yes'}
    # Until the reviewer supports the trigger, a refused waiver cannot
    # independently establish that this clause defeats the bid assumption.
    if states['sales'] != 'yes':
        derived['belowThreshold'] = 'unknown'
    if states['terms'] != 'yes':
        derived['noTerminationRight'] = 'unknown'
    # Round only the display figures, never the threshold test. This is a
    # flat monthly run rate with no replacement or catch-up during the gap.
    known = states['sales'] == 'yes'
    metrics = dict(shareBps=(customer * 10000 + total // 2) // total if known else None,
                   stressSalesTwd=(customer * ctx['interruptionMonths'] + 6) // 12
                   if known and states['stress'] == 'yes' else None)
    return derived, metrics
