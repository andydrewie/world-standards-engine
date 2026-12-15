"""An independently supplied register statement is required at the receiver."""
from copy import deepcopy
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from wse import treasury as t, treasury_recheck as rc
from wse.records import ROOT, canonical, load
from wse.treasury_examples import example

FOLDER = ROOT / 'cases/treasury'


class Receive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load(FOLDER / 'limit.json')
        cls.saved = t.evaluate(cls.data)
        cls.record = load(FOLDER / 'register.json')
        cls.day = '2026-12-16'

    def test_closed_example_and_missing_dated_reference(self):
        self.assertEqual(self.data, example("limit"))
        self.assertEqual(t.verify(self.data, self.saved), "hold-proposal")
        for record, handoff in ((self.record, 'hold-proposal'), (None, 'reassess')):
            result = rc.recheck(self.data, self.saved, self.day, record)
            expected = result.pop("digest")
            self.assertEqual(t.sha(result), expected)
            self.assertEqual(result["handoff"], handoff)
            self.assertEqual(result["savedStatus"], "hold")
            self.assertEqual(result["blocking"], ["gross-limit"])
            self.assertFalse(any(result['permissions'].values()))

    def test_past_action_today_and_fresh_register_cannot_resurrect_prior_refer(self):
        earlier = example("initial")
        result = t.evaluate(earlier)
        self.assertEqual(result["handoff"], "human-review")
        for on in ('2026-12-14', self.day, '2026-12-19'):
            statement = dict(self.record, checkedOn=on, fileSha256=result["fileSha256"])
            check = rc.recheck(earlier, result, on, statement)
            self.assertEqual(check["handoff"], 'human-review' if on == '2026-12-14' else "reassess")
            if on > result['actionDate']:
                self.assertIn('past-action', check['staleReasons'])
            self.assertEqual(check["savedHandoff"], "human-review")
        earlier["register"]["state"] = "newer"
        result = t.evaluate(earlier)
        self.assertEqual(rc.recheck(earlier, result, '2026-12-14',
                          dict(statement, checkedOn='2026-12-14'))['handoff'], 'reassess')

    def test_saved_payment_matches_the_cutoff_not_final_ledger(self):
        data = deepcopy(self.data)
        data["request"].pop("previous", None)
        data["request"]["cutoff"] = '2026-12-14'
        result = t.evaluate(data)
        check = rc.recheck(data, result, self.day, self.record)
        self.assertEqual(check["handoff"], "reassess")
        self.assertEqual(check["savedPayment"]["beneficiaryId"], "vendor-17")
        self.assertEqual(check["savedPayment"]["instructionRef"], "payment-v1")
        self.assertEqual(check["savedPayment"]["advanceMinor"], 2_500_000)
        current = rc.recheck(self.data, self.saved, self.day, self.record)
        self.assertEqual(current["savedPayment"]["beneficiaryId"], "affiliate-39")
        self.assertEqual(current["savedPayment"]["minimumExcessMinor"], 1_000_000)

    def test_unrelated_statements_cannot_support_current_handoff(self):
        for key, val, reason in [
            ('checkedOn', '2026-12-15', 'different-statement-day'),
            ('checkedOn', '2026-12-17', 'different-statement-day'),
            ('fileSha256', 'b'*64, 'different-revision'), ('subjectSha256','0'*64,'different-proposal'),
            ('profile', 'buyer-9', 'different-buyer-policy'), ('actionDate', self.day, 'different-action-date'),
            ('state', 'unknown', 'statement-unknown'), ('state','newer','statement-newer'),
            ('custodian', 'reviewer-2', 'reviewer-is-custodian')]:
            with self.subTest(field=key,value=val):
                result = rc.recheck(self.data,self.saved,self.day,{**self.record,key:val})
                self.assertEqual(result['handoff'], 'reassess')
                self.assertEqual(result['staleReasons'], [reason])

    def test_invalid_statements_and_forged_saved_outputs(self):
        for mod in (dict(custodian="nan"),dict(custodian="na"),dict(ref="na"),
                    dict(checkedOn='2026-02-30'),dict(other=True),
                    dict(fileSha256='wrong'),dict(version='1'),dict(state="approve")):
            with self.assertRaises(t.TreasuryError):
                rc.recheck(self.data,self.saved,self.day,{**self.record, **mod})
        for key,value in [('owner',['other','其他']), ('blocking',[]),
                          ('handoff','human-review'),('permissions',{'execute':True})]:
            forged = deepcopy(self.saved)
            forged[key] = value
            del forged['digest']
            forged['digest'] = t.sha(forged)
            with self.assertRaises(t.TreasuryError):
                rc.recheck(self.data,forged,self.day,self.record)

    def test_raw_input_safe_errors_cli_and_stdin(self):
        command = [sys.executable, '-m', 'wse.treasury']
        def call(*args, body=b''):
            return subprocess.run([*command,*args],capture_output=True,input=body,cwd=ROOT)
        one = call('-',body=canonical(self.data))
        self.assertEqual(json.loads(one.stdout),self.saved)
        self.assertFalse(one.stderr)
        for raw in (b'{"private-tag":1,"private-tag":2}',b'{"private-tag": 1e500}',b'{',b'\xff',
                    canonical({**self.data, 'extra':'private-tag'}),b'['*1200):
            failed = call('-', body=raw)
            self.assertEqual(failed.returncode,2)
            self.assertEqual(failed.stdout,b'')
            self.assertNotIn(b'private-tag',failed.stderr)
            self.assertEqual(json.loads(failed.stderr)['version'],'treasury-error/1')
        with TemporaryDirectory() as directory:
            file = Path(directory) / "result.json"
            file.write_bytes(one.stdout)
            verdict = call(str(FOLDER/'limit.json'),'--verify',str(file))
            self.assertEqual(json.loads(verdict.stdout)['reproduced'],True)
            other = [sys.executable, '-m', 'wse.treasury_recheck',str(FOLDER/'limit.json'),str(file),
                     '--on',self.day,'--statement',str(FOLDER/'register.json')]
            replay = subprocess.run(other,capture_output=True,cwd=ROOT)
            self.assertEqual(json.loads(replay.stdout),rc.recheck(self.data,self.saved,self.day,self.record))
            bad = Path(directory) / 'bad.json'
            bad.write_bytes(b'null')
            refused = subprocess.run(other[:-1]+[str(bad)],capture_output=True,cwd=ROOT)
            self.assertEqual(refused.returncode,2)
            self.assertFalse(refused.stdout)
            missing = subprocess.run(other[:-2],capture_output=True,cwd=ROOT,check=True)
            self.assertEqual(json.loads(missing.stdout)['handoff'],'reassess')
            file.write_bytes(b'{"private-tag":1,"private-tag":2}')
            self.assertEqual(call(str(FOLDER/'limit.json'),'--verify',str(file)).returncode,2)
            invalid = subprocess.run(other,capture_output=True,cwd=ROOT)
            self.assertEqual(invalid.returncode,2)
            self.assertFalse(invalid.stdout)
            self.assertNotIn(b'private-tag',invalid.stderr)

    def test_live_edits_fail_before_during_and_missing_install(self):
        for series in [[None], [dict(t._LOADED, route='other')], [t._LOADED,dict(t._LOADED,service='other')]]:
            with patch.object(t, "_sources", side_effect=series), self.assertRaises(t.TreasuryError) as error:
                t.evaluate(self.data)
            self.assertEqual(error.exception.code, "engine")
        with patch.object(t.treasury_guard,'BIN',ROOT/'missing'),self.assertRaises(t.TreasuryError) as error:
            t.evaluate(self.data)
        self.assertEqual(error.exception.code, "engine")

    def test_receiver_refuses_module_edits_after_replay(self):
        # An edit after reproducing the saved result must not get a fresh receipt.
        with patch.object(rc, '_read_statement',
                          side_effect=lambda record: self._simulate_change()), \
                self.assertRaises(t.TreasuryError) as error:
            rc.recheck(self.data,self.saved,self.day,self.record)
        self.assertEqual(error.exception.code, 'engine')

    def _simulate_change(self):
        changed = patch.object(t, '_sources', return_value=dict(t._LOADED, treasury_recheck='other'))
        changed.start()
        self.addCleanup(changed.stop)

    def test_all_matters_are_dated_individually_covered_and_inert(self):
        for name in t.SAMPLES:
            md=example(name)
            for when in {md["request"]["cutoff"],"2026-12-14"}:
                md["request"]["cutoff"]=when
                result=t.evaluate(md)
                matters = result["followUp"]["matters"]
                self.assertEqual(result["historicalOnly"],result["followUp"]["historicalOnly"])
                reasons=[why for m in matters for why in m["reasons"]]
                self.assertEqual(sorted(why["id"] for why in reasons),
                                 sorted(result['open']+result['blocking']+result['manualSources']))
                if result['blocking']:
                    self.assertTrue(any(x['state']=='block' for x in matters[0]['reasons']))
                for item in matters:
                    self.assertEqual(len(item['owner']),2)
                    self.assertEqual(len(item['request']),2)
        self.assertEqual(len(self.saved['followUp']['matters']),11)
