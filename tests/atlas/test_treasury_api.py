"""Local UI/API boundary, day changes, exact amounts, and versioned data exchange."""
from copy import deepcopy
import gzip
from http.client import HTTPConnection
import json
from threading import Thread
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator, FormatChecker

from apps.treasury import lab
from apps.scope.server import server
from research.treasury.schema import schema, OUT
from wse import treasury as t, treasury_recheck as rc
from wse.treasury_examples import example
from wse.records import ROOT, canonical, load


def submit(view, op, fields):
    return lab.request(dict(op=op, input=view['input'], digest=view['result']['digest'], fields=fields))


class Exchange(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.limit=lab.present(example('limit'))
        cls.isolated=lab.present(example('initial'))
        cls.record=load(ROOT/'cases/treasury/register.json')

    def test_versioned_examples_and_invalid_structures(self):
        contract=load(OUT)
        self.assertEqual(contract,schema())
        check=Draft202012Validator(contract,format_checker=FormatChecker())
        check.validate(self.record)
        check.validate(t.TreasuryError("receipt").response())
        for name in t.SAMPLES:
            data=example(name)
            r=t.evaluate(data)
            for record in (data,r,rc.recheck(data,r,r['cutoff'],self.record)):
                check.validate(record)
        for field,value in [('permissions',dict(approve=True,execute=False,publish=False)),
                            ('handoff','approve'),('historicalOnly',True),('open',None),('unknown',True)]:
            self.assertFalse(check.is_valid({**self.limit["result"],field:value}))
        for dir_name in ("main","roles"):
            folder=ROOT/'research/treasury/crosscheck'
            fixed=load(folder/(dir_name+'.json'))["cases"]
            inputs=json.loads(gzip.decompress((folder/(dir_name+'.json.gz')).read_bytes()))
            for row, body in zip(fixed,inputs,strict=True):
                if row['expectation']['handoff']!='reject':
                    check.validate(body)

    def test_retained_runner_matches_fresh_substantive_result(self):
        # The installed Lean executable hashes are build-specific. Test locked
        # run data on any OS without using this projection for a live receipt.
        archived_path=ROOT/'runs/treasury/limit.json'
        retained=load(archived_path)
        self.assertEqual(retained['digest'], t.sha({k:v for k,v in retained.items() if k!='digest'}))
        inner=retained["base"]
        self.assertEqual(inner["digest"], t.sha({k:v for k,v in inner.items() if k!='digest'}))
        def comparison(report):
            r=deepcopy(report)
            del r["digest"],r["base"]["digest"],r["execution"]["binarySha256"]
            del r["base"]["native"]["execution"]["binarySha256"],r["base"]["native"]["execution"]["evidenceBinarySha256"]
            return r
        self.assertEqual(comparison(retained),comparison(self.limit['result']))

    def test_review_days_remain_available_when_there_are_no_records_on_the_latest_day(self):
        a=example('initial')
        a['request']['cutoff']='2026-12-17'
        today=lab.present(a)
        history=submit(today,'view','2026-12-14')
        self.assertEqual(history['result']['handoff'],'reassess')
        self.assertIn('register-unknown',history['result']['staleReasons'])
        self.assertEqual(submit(today,'view','2026-12-17')['result'],today['result'])
        for what in ('register','note','controls','terms'):
            with self.subTest(op=what), self.assertRaises(t.TreasuryError):
                submit(history, what, 'matched')
        no=submit(today,'register','newer')
        self.assertIsNone(no['form'])
        self.assertEqual(no['result']['status'],'human-review')
        self.assertEqual(no['result']['handoff'],'reassess')
        for new in ('matched','unknown','newer'):
            with self.assertRaises(t.TreasuryError):submit(no,'register',new)

    def test_boundaries_and_lower_bounds(self):
        for value, gross, assessment, minimum in [
                (3999999,9999999,"within",0),(4000000,10000000,"within",0),(4000001,10000001,"exceeded",1)]:
            r=submit(self.limit,'terms',{**self.limit['form'],'advanceMinor':value})['result']
            x=r['exposure']
            self.assertEqual((x['grossMinor'],x['limitStatus'],x['minimumExcessMinor']),(gross,assessment,minimum))
            self.assertEqual(r['handoff'],'hold-proposal' if minimum else 'seek-evidence')
            self.assertEqual(x['guaranteeCreditedMinor'],0)
            self.assertIn('party-account',r['open'])
        for value, expected in [(4999999,'exceeded'),(5000000,'unknown'),(None,'unknown')]:
            r=submit(self.limit,'terms',{**self.limit['form'],'existingMinor':None,'limitMinor':value})['result']
            self.assertIsNone(r['exposure']['grossMinor'])
            self.assertEqual(r['exposure']['limitStatus'],expected)
            self.assertIn('gross-limit', r['blocking'] if expected=='exceeded' else r['open'])

    def test_reject_invalid_controls_and_reused_inputs(self):
        form=self.limit['form']
        for value in (0,-1,True,3.5,'1',None,t.MAX_CENTS+1):
            with self.subTest(value=value),self.assertRaises(t.TreasuryError):
                submit(self.limit,'terms',dict(form,advanceMinor=value))
        for value in [[], [None], {}, 'yes']:
            with self.assertRaises(t.TreasuryError): submit(self.limit,'controls',value)
        dirty=deepcopy(self.limit)
        dirty['result']['digest']='0'*64
        with self.assertRaises(t.TreasuryError):submit(dirty,'view',dirty['days'][0])
        d=deepcopy(self.isolated['input'])
        d['request']['packet']['context']['entity']='New buyer'
        with self.assertRaises(t.TreasuryError): t.evaluate(d)
        with self.assertRaises(t.TreasuryError): t.read(b' '*(t.LIMIT+1))
        self.assertEqual(self.limit['input'],example('limit'))

    def test_new_evidence_preserves_live_denial_and_uses_new_dated_reference(self):
        def change(view,value):
            settings=[c['value'] for c in view['controls']]
            index=next(i for i,entry in enumerate(view['controls']) if entry['path']==['accounts',0,'status'])
            settings[index]=value
            return submit(view,'controls',settings)
        no=change(self.isolated,'denied')
        yes=change(no,'confirmed')
        self.assertIn('party-account',yes['result']['blocking'])
        self.assertEqual(yes['result']['base']['status'],'human-review')
        self.assertEqual(yes['result']['handoff'],'hold-proposal')
        self.assertEqual(yes['input']['dossiers'][:-1],no['input']['dossiers'])
        self.assertEqual(len(yes['input']['dossiers'][-1]['party']['accounts']),3)
        self.assertEqual(self.isolated['input'],example('initial'))
        self.assertIn('party-account',submit(yes,'view',no['result']['cutoff'])['result']['blocking'])

    def test_inapplicable_undeclared_and_mismatched_buyer_file(self):
        data=self.isolated['input']
        no_file=t.evaluate(t.attach(data["request"],[]))
        self.assertIn('buyer-file',no_file['open'])
        self.assertEqual(no_file['handoff'],'seek-evidence')
        stale=deepcopy(data)
        stale['register']['expectedSha256']='b'*64
        self.assertEqual(t.evaluate(stale)['handoff'],'reassess')
        for key, field, value in [('reviewer','reviewer','nan'),('ref','ref',''),
                                   ('other','previousSha256','d'*64),('holder','subjectSha256','0'*64)]:
            with self.subTest(name=key),self.assertRaises(t.TreasuryError):
                record={**data['dossiers'][0],field:value}
                t.evaluate(t.attach(data['request'],[record]))


class Loopback(unittest.TestCase):
    def test_cli_rest_and_editor_agree_and_reject_external_origins(self):
        data=example('change')
        with server(0,decisions=True) as http:
            thread=Thread(target=http.serve_forever,daemon=True)
            thread.start()
            def post(path,payload,**headers):
                base='127.0.0.1:'+str(http.server_port)
                connection=HTTPConnection('127.0.0.1',http.server_port,timeout=20)
                try:
                    connection.request('POST','/api/'+path,payload,
                                       {'Content-Type':'application/json','Host':base,'Origin':'http://'+base,**headers})
                    response=connection.getresponse()
                    self.assertEqual(response.getheader('Cache-Control'),'no-store')
                    return response.status,response.read()
                finally:
                    connection.close()
            try:
                for headers in ({'Origin':'null'},{'Host':'example.invalid'},{'Content-Type':'text/plain'}):
                    self.assertEqual(post('treasury',canonical(data),**headers)[0],403)
                for ep in ('treasury','treasury-lab','treasury-open','treasury-recheck'):
                    status,body=post(ep,b'{"secret-test":0,"secret-test":2}')
                    self.assertEqual(status,400)
                    self.assertNotIn(b'secret-test',body)
                status,body=post('treasury',canonical(data))
                self.assertEqual(status,200)
                self.assertEqual(body,canonical(t.evaluate(data)))
                receive=dict(op="receive",on=data['request']['cutoff'],
                             request=canonical(data).decode(),saved=body.decode(),statement=None)
                status,missing=post('treasury-recheck',canonical(receive))
                self.assertEqual(status,200)
                self.assertEqual(json.loads(missing)['staleReasons'],['no-independent-statement'])
                status,malformed=post('treasury-recheck',canonical(dict(receive,statement="null")))
                self.assertEqual(status,400)
                self.assertEqual(json.loads(malformed)['version'],'treasury-error/1')
                for ep,payload in [('treasury-lab',dict(op='start',example='change')),('treasury-open',data)]:
                    status,other=post(ep,canonical(payload))
                    self.assertEqual(status,200)
                    self.assertEqual(json.loads(other)['result'],json.loads(body))
                with patch.object(t.treasury_guard,'BIN',ROOT/'missing'):
                    status,error=post('treasury',canonical(data))
                    self.assertEqual(status,503)
                    self.assertEqual(json.loads(error)['error'],'engine')
            finally:
                http.shutdown()
                thread.join(timeout=2)
