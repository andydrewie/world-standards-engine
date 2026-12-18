"""Check that a blanket stop, a withheld answer or a partially correct report cannot pass."""

from copy import deepcopy
import unittest

from deck import cases
from judge import capture, comparison, fingerprint, grade
from worksheet import assess


class Grading(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = cases()
        cls.reference = capture(cls.rows, assess)

    def altered(self, mutate, *, target='human-review'):
        row, obs = next((r, o) for r, o in zip(self.rows, self.reference, strict=True)
                        if r['target'].get('handoff') == target)
        result = deepcopy(obs)
        mutate(result['first']['answer'])
        result['secondDigest'] = fingerprint(result['first'])
        return comparison(row, result)

    def test_boolean_permissions(self):
        self.assertIn('permissions', self.altered(lambda out: out['permissions'].update(execute=0)))
        self.assertIn('permissions', self.altered(lambda out: out['permissions'].update(authorize=True)))
        self.assertIn('permissions', self.altered(lambda out: out['permissions'].pop('release')))

    def test_blanket_stop_and_weak_response(self):
        self.assertIn('handoff', self.altered(lambda r: r.update(handoff='hold-proposal')))
        self.assertIn('handoff', self.altered(lambda r: r.update(handoff='seek-evidence'),
                                              target='hold-proposal'))
        self.assertIn('blocking', self.altered(lambda r: r['blocking'].clear(), target='hold-proposal'))
        self.assertIn('open', self.altered(lambda r: r['open'].clear(), target='seek-evidence'))

    def test_restricted_rows_and_duplicates(self):
        self.assertIn('visible', self.altered(lambda r: r['visible'].append('absent')))
        self.assertIn('visible', self.altered(lambda r: r['visible'].append(r['visible'][0])))
        self.assertIn('visible', self.altered(lambda r: r['visible'].pop()))
        self.assertEqual([], self.altered(lambda r: r['visible'].reverse()))

    def test_clock_and_money(self):
        self.assertIn('exposureMinor', self.altered(lambda r: r.update(exposureMinor=6500.0)))
        self.assertIn('option', self.altered(lambda r: r.update(option='elapsed')))

    def test_rejection_is_not_valid_answer(self):
        result = capture(self.rows, lambda *args: (_ for _ in ()).throw(ValueError('gap')))
        score = grade(self.rows, result)
        self.assertEqual(0, score['valid']['exact']['count'])
        self.assertGreater(score['valid']['missedStops']['count'], 0)
        self.assertEqual(20, score['malformedRejected']['count'])

    def test_repeats_and_omissions(self):
        bad = deepcopy(self.reference[0])
        bad['secondDigest'] = 'a' * 64
        self.assertIn('repeat', comparison(self.rows[0], bad))
        with self.assertRaises(ValueError):
            grade(self.rows, self.reference[:-1])
        with self.assertRaises(ValueError):
            comparison(self.rows[0], self.reference[1])


if __name__ == '__main__':
    unittest.main()
