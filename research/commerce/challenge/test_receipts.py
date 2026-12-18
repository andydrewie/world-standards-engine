"""Checks on receipts and the aggregate projection, separate from the locked outcome grader."""

from copy import deepcopy
import unittest

from assess import FIRST_BYTES, HERE, receipt, saved
from capture import locked
from grade import digest


class ReceiptChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.history = saved(HERE / 'first.json.xz', FIRST_BYTES)
        rows, _ = locked()
        cls.inputs = {r['id']: r['request'] for r in rows}
        cls.answers = {r['id']: r['first'].get('result') for r in cls.history['observations']}

    def review(self, key, change):
        r = deepcopy(self.answers[key])
        change(r)
        # A writer can trivially regenerate the untrusted inline digest.
        r['digest'] = digest({k: v for k, v in r.items() if k != 'digest'})
        return receipt(r, self.inputs[key], self.history['stamp'])

    def test_typed_permissions_and_nested_grants(self):
        self.assertIn('permissions', self.review('A01', lambda r: r['permissions'].update(execute=0)))
        self.assertIn('permissions', self.review('E01', lambda r: r['permissions'].pop('publish')))
        self.assertIn('permissions', self.review('E01', lambda r: r['checks'][0].update(executionAuthorized=True)))

    def test_disappearance_of_a_reason(self):
        self.assertIn('groups', self.review('A03', lambda r: r.update(blocking=[])))
        self.assertIn('tasks', self.review('A03', lambda r: r['review'].clear()))
        self.assertIn('details', self.review('A03', lambda r: r['checks'][0].update(owner='')))

    def test_wrong_input_or_sources(self):
        self.assertIn('input', self.review('E01', lambda r: r.update(requestSha256=digest(self.inputs['E02']))))
        self.assertIn('source', self.review('E01', lambda r: r['reproducibility'].update(implementationSha256='f'*64)))

    def test_missing_or_restricted_record(self):
        self.assertIn('visible', self.review('E14', lambda r: r['observations'].append({'id': 'end-user-verifier-1'})))
        self.assertIn('references', self.review('E14', lambda r: r['checks'][0]['refs'].append('undeclared')))


if __name__ == '__main__':
    unittest.main()
