"""A fictional buyer's bid assumption. Tests exercise both pinned Lean programs."""
from copy import deepcopy
import json
import subprocess
import sys
import unittest

from wse.diligence import EXAMPLES, compare, load, review, scope

DAYS = ('2026-12-14', '2026-12-15', '2026-12-17', '2026-12-18')


class BidReview(unittest.TestCase):
    def setUp(self):
        self.packet = load(EXAMPLES / 'acquisition.json')
        self.ctx = self.packet['context']
        self.rows = self.packet['records']

    def test_public_examples_are_bound_to_the_reviewed_fixtures(self):
        from unittest.mock import patch
        from wse.diligence_site import page

        html = page()
        self.assertNotIn('@@DATA@@', html)
        for key in ('acquisition', 'bond'):
            self.assertIn(f'"{key}":{{"packet":', html)
        self.ctx['customerId'] = 'a different customer'
        with patch('wse.diligence_site.load', return_value=self.packet):
            with self.assertRaisesRegex(ValueError, 'Unexpected example'):
                page()

    def test_four_cutoffs_include_exactly_one_reopened_check(self):
        for day, status in zip(DAYS, ['investigate', 'hold', 'human-review', 'investigate']):
            r = review(self.packet, day)
            self.assertEqual(r['status'], status)
            self.assertEqual(r['metrics'], dict(shareBps=4000, stressSalesTwd=200000000))
            self.assertFalse(r['executionAuthorized'] or any(r['permissions'].values()))
        r = compare(self.packet, DAYS[3], DAYS[2])
        self.assertEqual(r['comparison']['changedFindings'], ['continuity'])
        self.assertEqual(r['comparison']['changedEvidence'], ['waiver'])
        self.assertEqual(r['comparison']['changedMetrics'], [])
        self.assertEqual(r['evidence']['waiver']['fit'], 'withdrawn')
        self.assertEqual(r['comparison']['previousStatus'], 'human-review')
        self.assertEqual(r['handoff'], 'seek-evidence')

    def test_snapshot_and_model_do_not_share_mutable_objects(self):
        report = review(self.packet, DAYS[1])
        before = deepcopy(report)
        self.ctx['customerId'] = 'another customer'
        self.rows[3]['state'] = 'yes'
        self.assertEqual(report, before)
        report['findings'][-1]['requires'].clear()
        self.assertEqual(review(load(EXAMPLES / 'acquisition.json'), DAYS[1]), before)

    def test_knowledge_cutoff_and_record_binding(self):
        old = review(self.packet, DAYS[0])
        self.assertEqual(old, review({**self.packet, 'records': self.rows[:3]}, DAYS[0]))
        self.rows[-2]['scope'] = self.rows[0]['scope']
        stale = review(self.packet, DAYS[2])
        self.assertEqual(stale['evidence']['waiver']['fit'], 'wrong-scope')
        self.assertEqual(stale['status'], 'investigate')
        self.ctx['agreementRef'] += ' changed'
        changed = review(self.packet, DAYS[2])
        self.assertEqual(changed['status'], 'investigate')
        self.assertIsNone(changed['metrics']['shareBps'])

    def test_refused_waiver_does_not_establish_its_own_trigger(self):
        for key in ('sales', 'terms'):
            for state in ('unknown', 'conflict', 'withdrawn'):
                packet = deepcopy(self.packet)
                next(r for r in packet['records'] if r['key'] == key)['state'] = state
                result = review(packet, DAYS[1])
                self.assertEqual(result['status'], 'investigate')
                self.assertIn('continuity', result['open'])
                self.assertFalse(result['blocking'])

    def test_equal_day_conflict_and_expiry(self):
        self.rows.append({**self.rows[-2], 'ref': 'Dispute', 'state': 'no'})
        r = review(self.packet, DAYS[2])
        self.assertEqual(r['evidence']['waiver']['state'], 'conflict')
        self.assertEqual(r['status'], 'investigate')
        self.rows.pop()
        self.rows[-2]['validThrough'] = '2026-12-20'
        r = review(self.packet, DAYS[2])
        self.assertTrue(r['evidence']['waiver']['expired'])
        self.assertEqual(r['status'], 'investigate')

    def test_exact_threshold_separate_from_rounded_display(self):
        for sales, right, expected in [(250000000, True, 'investigate'), (249999999, True, 'human-review'),
                                       (250000000, False, 'human-review')]:
            self.ctx.update(customerSales=sales, terminationRight=right)
            for row in self.rows:
                row['scope'] = scope(self.packet, row['key'])
            r = review(self.packet, DAYS[0])
            self.assertEqual(r['metrics']['shareBps'], 2500)
            self.assertEqual(r['status'], expected)
        self.rows[1]['state'] = 'unknown'
        self.assertEqual(review(self.packet, DAYS[2])['status'], 'investigate')

    def test_waiver_cannot_replace_independent_commercial_work(self):
        self.rows[2]['state'] = 'no'
        r = review(self.packet, DAYS[2])
        self.assertEqual(r['blocking'], ['sensitivity'])
        self.assertIsNone(r['metrics']['stressSalesTwd'])
        self.assertEqual(r['status'], 'hold')

    def test_invalid_inputs_and_times(self):
        for change in ({'customerSales': True}, {'annualSales': 0}, {'interruptionMonths': 13},
                       {'thresholdBps': 10001}, {'terminationRight': 'yes'}, {'unit': 'USD'}):
            p = deepcopy(self.packet)
            p['context'].update(change)
            with self.assertRaises(ValueError):
                review(p, DAYS[0])
        for bad in ['2026-12-22', '2026-12-13', '2026-12-32']:
            with self.assertRaises(ValueError):
                review(self.packet, bad)
        with self.assertRaises(ValueError):
            compare(self.packet, DAYS[1], DAYS[2])

    def test_private_input_cli_does_not_echo_unrecognized_fields(self):
        p = subprocess.run([sys.executable, '-m', 'wse.diligence', '-'],
                           input='{"case":0,"private customer":1,"private customer":2}',
                           capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertNotIn('private customer', p.stderr)
        self.assertFalse(p.stdout)
        p = subprocess.check_output([sys.executable, '-m', 'wse.diligence', 'acquisition'])
        self.assertEqual(json.loads(p), review(self.packet, DAYS[0]))
