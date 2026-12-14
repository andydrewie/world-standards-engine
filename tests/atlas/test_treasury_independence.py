"""Regressions discovered in a separate 51-case synthetic review."""
from unittest import TestCase

from wse import treasury as t
from wse.treasury_examples import example


def refresh(d):
    return t.attach(d['request'], d['dossiers'])


class Independence(TestCase):
    def setUp(self):
        self.data = example('initial')
        self.party = self.data['dossiers'][0]['party']
        self.capital = self.data['dossiers'][0]['capital']

    def test_placeholders_are_not_staff_or_backup_identity(self):
        for target, key in [(self.party['accounts'][0], 'requesterId'),
                            (self.party['accounts'][0], 'verifierId'),
                            (self.capital['recovery'], 'site'),
                            (self.capital['recovery'], 'supplierId')]:
            original = target[key]
            for placeholder in ('undefined', 'unspecified', 'nan', 'na', 'none', 'tbd'):
                with self.subTest(key=key, value=placeholder):
                    target[key] = placeholder
                    with self.assertRaises(t.TreasuryError):
                        t.evaluate(refresh(self.data))
            target[key] = original

    def test_unknown_outflow_cannot_rescue_clearly_inadequate_cash(self):
        self.capital['operating']['state'] = 'missing'
        for available, expected in ((5499999,'block'), (5500000,'open'), (None,'open')):
            self.capital['cash']['availableMinor'] = available
            result = t.evaluate(refresh(self.data))
            stress = next(x for x in result['checks'] if x['id'] == 'capital-stress')
            self.assertEqual(expected, stress['state'])
            if expected == 'block':
                self.assertIn('capital-liquidity', result['blocking'])

    def test_repeat_listing_keeps_old_confirmation_but_revocation_controls(self):
        record = self.party['contacts'][0]
        later = dict(record, ref='directory-2', recordedOn='2026-12-14', validFrom='2026-12-14')
        self.party['contacts'].append(later)
        self.assertEqual(t.evaluate(refresh(self.data))['handoff'], 'human-review')
        later['status'] = 'revoked'
        self.assertIn('party-account', t.evaluate(refresh(self.data))['blocking'])
        self.party['contacts'] = [dict(later, status='listed')]
        self.assertIn('party-account', t.evaluate(refresh(self.data))['open'])

    def test_independence_in_one_directory(self):
        account = self.party['accounts'][0]
        account['requesterId'] = self.capital['delegation']['checker']
        result = t.evaluate(refresh(self.data))
        self.assertEqual(result['handoff'], 'seek-evidence')
        self.assertEqual(result['open'], ['capital-independence'])
        item = next(c for c in result['checks'] if c['id'] == 'capital-independence')
        self.assertIn(account['ref'],item['refs'])
        account['requesterId'], account['verifierId'] = account['verifierId'], account['requesterId']
        self.assertEqual(t.evaluate(refresh(self.data))['handoff'], 'human-review')
        account['contactId'] = self.party['contacts'][0]['contactId'] = self.capital['delegation']['maker']
        self.assertIn('capital-independence', t.evaluate(refresh(self.data))['open'])
        self.capital['delegation']['checker'] = self.capital['delegation']['maker']
        self.assertIn('capital-independence', t.evaluate(refresh(self.data))['blocking'])

    def test_membership_is_role_specific_and_restrictions_survive(self):
        snapshot = self.data['request']['packet']['context']['advances'][0]
        for provider in ['affiliate-39', 'guarantor-08', 'buyer-42', 'vendor-17']:
            changed = dict(snapshot, providerId=provider)
            items = t.treasury_party.findings(changed, self.party, '2026-12-14', '2026-12-18')
            self.assertEqual([f['state'] for f in items[:2]], ['open', 'open'])
        self.party['restrictions'][0]['status'] = 'restricted'
        items = t.treasury_party.findings(changed, self.party, '2026-12-14', '2026-12-18')
        self.assertEqual([f['state'] for f in items[:2]], ['open', 'block'])
