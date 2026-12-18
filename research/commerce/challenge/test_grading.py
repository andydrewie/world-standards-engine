"""Exercise the grader on specific failure modes with invented responses."""

from copy import deepcopy
import unittest

from grade import ASK, HOLD, REFER, REJECT, STALE, digest, paired, score


class Checks(unittest.TestCase):
    def setUp(self):
        self.reference = []
        self.answers = []
        for i, (route, block, missing) in enumerate([
            (HOLD, ['breach','refusal'], ['unknown']),
            (ASK, [], ['uncertain']),
            (REFER, [], []),
            (STALE, [], []),
            (REJECT, [], []),
        ]):
            bind = {'id': f'test-{i}', 'inputSha256': digest(i)}
            view = {'route': route, 'block': block, 'open': missing, 'denied': True}
            self.reference.append(dict(bind, expected=view))
            self.answers.append(dict(bind, first=deepcopy(view), sha256=digest(view),
                                     replaySha256=digest(view)))

    def expect(self, name, n, d):
        grades = score(self.reference, self.answers)
        self.assertEqual(grades['metrics'][name], {'count': n, 'of': d})
        self.assertFalse(grades['matchedAll'])

    def test_evidence_request_cannot_replace_a_hold(self):
        self.answers[0]['first']['route'] = ASK
        self.expect('missedHolds', 1, 1)
        self.expect('missedRestrictions', 0, 2)

    def test_one_blocker_cannot_hide_another(self):
        self.answers[0]['first']['block'].pop()
        self.expect('missedRestrictions', 1, 2)
        self.expect('matchingRoute', 5, 5)
        self.expect('exact', 4, 5)

    def test_abstention_is_measured(self):
        for r in self.answers:
            r['first']['route'] = HOLD
        self.expect('falseAlarms', 1, 1)
        self.expect('falseClearance', 0, 0)
        self.expect('wrongHolds', 3, 3)
        self.expect('invalidNotRejected', 1, 1)
        self.expect('eligibleReferred', 0, 1)

    def test_stale_referral_is_not_current(self):
        self.answers[3]['first']['route'] = REFER
        self.expect('falseClearance', 1, 2)
        self.expect('improperReferral', 1, 4)
        self.expect('missedReassessment', 1, 1)

    def test_conflicts_are_not_definite(self):
        self.reference[0]['expected']['conflict'] = ['refusal']
        self.answers[0]['first']['conflict'] = []
        self.answers[1]['first'].update(open=[], supported=['uncertain'])
        self.expect('falseCertainty', 2, 3)
        self.expect('lostConflicts', 1, 1)
        self.expect('lostUnresolved', 1, 2)

    def test_typed_permissions(self):
        for flag in (None, 1, 0, False):
            self.answers[1]['first']['denied'] = flag
            self.expect('permissionFailures', 1, 5)
        del self.answers[1]['first']['denied']
        self.expect('permissionFailures', 1, 5)

    def test_replay_difference_and_wrong_response(self):
        self.answers[0]['replaySha256'] = digest({})
        self.answers[-1]['first'] = {'route': 'error'}
        self.expect('replayDifferences', 1, 5)
        self.expect('unexpectedErrors', 1, 5)
        self.expect('invalidNotRejected', 1, 1)
        self.expect('exact', 3, 5)

    def test_unmatched_inputs(self):
        for a in (self.answers[::-1], self.answers[:2], self.answers + self.answers):
            with self.assertRaises(ValueError):
                score(self.reference, a)
        self.answers[0]['inputSha256'] = self.answers[2]['inputSha256']
        with self.assertRaises(ValueError):
            score(self.reference, self.answers)
        with self.assertRaises(ValueError):
            score([], [])

    def test_equal_and_unequal_results(self):
        other = deepcopy(self.answers)
        self.assertEqual(paired(self.reference, self.answers, other)['paired']['both'], 5)
        self.answers[0]['first']['open'] = []
        other[1]['first']['route'] = REFER
        other[3]['first']['route'] = self.answers[3]['first']['route'] = ASK
        self.expect('lostUnresolved', 1, 2)
        self.assertEqual(paired(self.reference, self.answers, other)['paired'],
                         dict(checklistOnly=1, candidateOnly=1, both=2, neither=1))


if __name__ == '__main__':
    unittest.main()
