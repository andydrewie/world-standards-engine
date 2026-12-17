"""Boundary, lineage, timing and arithmetic tests. Run here with python3 -B -m unittest -v test_model."""
import copy
import json
import unittest
from decimal import Decimal as D

from evidence import Document, digest
from model import LAST, read, records, report, scenarios
from verify import check_row, joins, panels, validate


def events(cutoff):
    return {r['id'] for r in records(cutoff)['events']}


def cases(cutoff=LAST):
    return report(cutoff)['conditionalTests']


class DatedFacts(unittest.TestCase):
    def test_complete_register(self):
        self.assertEqual(validate()[-1]['inlineObservations'],595)

    def test_no_early_data(self):
        for group in report('2022-01-31')['published'].values():
            self.assertEqual(group,[])
        for cutoff in ('2025-02-29','2026-1-1','2026-12-18','2026-12-17T10:30Z'):
            with self.assertRaises(ValueError):
                report(cutoff)

    def test_every_event_excludes_later_information(self):
        data=records(LAST)
        for dt in sorted({r['known'] for grp in data.values() for r in grp}):
            parsed=report(dt)
            for key, rows in parsed['published'].items():
                self.assertEqual(rows,[r for r in data[key] if r['known']<=dt])
            for test in parsed['conditionalTests'].values():
                self.assertLessEqual(test['known'],dt)
                self.assertTrue(set(test['events'])<={r['id'] for r in parsed['published']['events']})
        self.assertNotIn('H20',json.dumps(report('2025-04-14')))

    def test_prior_demand_control(self):
        self.assertIn('prelim',events('2022-08-08'))
        self.assertNotIn('prior',events('2022-08-23'))
        self.assertIn('prior',events('2022-08-24'))
        self.assertNotIn('outlook22',events('2022-08-30'))
        self.assertIn('outlook22',events('2022-08-31'))

    def test_notice_then_expense(self):
        self.assertNotIn('h20',events('2025-04-09'))
        self.assertIn('h20',events('2025-04-15'))
        self.assertNotIn('reuse',cases('2025-05-27'))
        self.assertIn('reuse',cases('2025-05-28'))
        self.assertNotIn('h20h1',events('2025-08-26'))
        self.assertEqual(report('2025-08-27')['reconciliations']['h20h1']['netUSDm'],4358)

    def test_original_and_recast(self):
        before=report('2025-11-18')
        self.assertNotIn('geoFY26H1',before['reconciliations'])
        self.assertEqual(before['published']['statements'][-1]['geoBasis'],'billing')
        after=report('2025-11-19')
        self.assertEqual(after['published']['statements'][-1]['geoBasis'],'direct-HQ')
        self.assertEqual(after['published']['statements'][-2]['geoBasis'],'billing')
        self.assertEqual(after['reconciliations']['geoFY26H1']['chinaHkDifferenceUSDm'],5353)

    def test_order_before_agreement_publication(self):
        self.assertIn('residual',events('2025-09-15'))
        self.assertNotIn('cloud',cases('2025-09-24'))
        self.assertEqual(cases('2025-09-25')['cloud']['known'],'2025-09-25')

    def test_issue_dates(self):
        for day,key in [('2026-06-15','allocationUSDm'),('2026-06-17','issuerBeforeOtherExpensesUSDm'),
                        ('2026-06-18','netCashFlowGapUSDm')]:
            self.assertNotIn(key,report(day)['reconciliations']['issue'])
        self.assertEqual(report('2026-08-26')['reconciliations']['issue']['netCashFlowGapUSDm'],'20.780000')

    def test_reporting_delay(self):
        report17=report('2026-11-17')
        self.assertEqual(report17['published']['earnings'][-1]['USDm']['inventory'],39724)
        self.assertEqual(report17['published']['statements'][-1]['end'],'2026-07-26')
        self.assertNotIn('equityCrossFootUSDm',report17['reconciliations']['balance'])
        self.assertIn('nonreliance',events('2026-12-04'))
        self.assertNotIn('review',events('2026-12-08'))
        self.assertIn('review',events('2026-12-09'))
        self.assertNotIn('loan45',cases('2026-12-11'))
        self.assertIn('loan45',cases('2026-12-14'))


class EvidenceTests(unittest.TestCase):
    def test_nested_inline_reader(self):
        src=(b'<ix:header><xbrli:context id="d"><xbrli:instant>2022-01-05</xbrli:instant>'
             b'</xbrli:context>hidden</ix:header>  Left '
             b'<ix:nonFraction name="v" unitRef="usd" scale="9" contextRef="d">'
             b'<ix:nonFraction name="w" unitRef="usd" scale="6" contextRef="d">2.3</ix:nonFraction>'
             b'</ix:nonFraction> &amp; right')
        doc=Document(src)
        self.assertEqual(doc.at(1)[0].amount('USDm'),2300)
        self.assertEqual(doc.at(2)[0].amount('USDm'),D('2.3'))
        self.assertEqual(doc.at(1)[1].dates,['2022-01-05'])
        self.assertEqual(doc.text,'Left2.3&right')
        self.assertEqual(doc.span_hash(4,7),digest(b'2.3'))
        with self.assertRaises(IndexError):
            doc.at(0)
        with self.assertRaises(IndexError):
            doc.span_hash(-1,2)
        with self.assertRaises(ValueError):
            doc.at(1)[0].amount('pct')

    def test_changing_early_public_date(self):
        sources,spans,data,_,_=validate()
        row=next(r for r in data['events'] if r['id']=='h20')
        row['known']='2025-04-09'
        with self.assertRaises(ValueError):
            joins(data,sources,spans,read('ecosystem'))

    def test_changed_link_or_issuer(self):
        sources,spans,data,_,_=validate()
        for k,val in [('sha256','0'*64),('issuer','Another firm'),('root','Another source'),('locator','unknown')]:
            graph=read('ecosystem')
            graph[-1][k]=val
            with self.assertRaises(ValueError):
                joins(data,sources,spans,graph)

    def test_type_and_duplicate_facts(self):
        concepts=read('concepts')
        for v in (True,1.0,'100'):
            row=read('statements')[0]
            row['USDm']['inventory'][0]=v
            with self.assertRaises(ValueError):
                check_row(row,concepts)
        row=read('statements')[0]
        row['USDm']['finished'][1]=row['USDm']['inventory'][1]
        with self.assertRaises(ValueError):
            check_row(row,concepts)

    def test_recasting_or_pool_changes_fail(self):
        sources,_,data,concepts,_=validate()
        for edit in ('basis','stock','badgroup','geography'):
            m=copy.deepcopy(data)
            r=m['statements'][0]
            if edit=='basis':
                r['geoBasis']='direct-HQ'
            if edit=='stock':
                r['USDm']['inventory'][0]+=1
            if edit=='badgroup':
                r['arGroups']=[1]
            if edit=='geography':
                r['geoUSDm']['US'][0]+=1
            with self.assertRaises(ValueError):
                panels(m,sources,concepts)


class ConditionalFinance(unittest.TestCase):
    def test_cycle_and_aggregate_scope(self):
        x=report()
        self.assertEqual(x['diagnostics'][13]['reportedDSI'],59)
        self.assertEqual(x['reconciliations']['h20q1']['fixedStockDaysRemovingOnlyChargeFromCost'],'80.219586')
        self.assertIsNone(x['diagnostics'][14]['reportedDSI'])
        self.assertIsNone(x['published']['releases'][14]['supplyUSDb'])
        self.assertEqual(x['reconciliations']['commitments']['broaderChangeUSDb'],132)

    def test_no_increment_if_baseline_equal_or_no_right(self):
        x=cases()['option']['outcomes']
        self.assertTrue(x)
        for r in x:
            if r['test'] in ('no-right','expired','parity','slower'):
                self.assertIsNone(r['minimumShockWeightPct'])
                self.assertTrue(all(D(v)<0 for v in r['netAtShockWeightUSDm'].values()))

    def test_one_day_boundary(self):
        r={z['test']: z for z in cases()['option']['outcomes'] if z['poolBp']==10}
        self.assertEqual(r['last-day']['shockNetUSDm'],'3.929576')
        self.assertEqual(r['expired']['shockNetUSDm'],'-0.040000')
        self.assertTrue(r['last-day']['candidateExercises'])
        self.assertFalse(r['expired']['candidateExercises'])
        self.assertGreater(D(r['buy-right']['minimumShockWeightPct']),D(r['info-only']['minimumShockWeightPct']))
        self.assertLess(D(r['buy-right']['netAtShockWeightUSDm']['5']),0)
        self.assertGreater(D(r['info-only']['netAtShockWeightUSDm']['5']),0)

    def test_rational_no_exercise(self):
        cfg=read('assumptions')
        cfg['option']['cancellationFeePct']='100'
        rows=scenarios(records(LAST),cfg)['option']['outcomes']
        self.assertFalse(any(x['candidateExercises'] for x in rows))

    def test_common_firm_cost_cancels_in_increment(self):
        cfg=read('assumptions')
        b=cases()['reuse']['outcomes']
        cfg['reuse']['firmCashStillDueUSDm']='0'
        a=scenarios(records(LAST),cfg)['reuse']['outcomes']
        self.assertEqual([v['incrementalVersusReuseUSDm'] for v in a],[v['incrementalVersusReuseUSDm'] for v in b])
        self.assertNotEqual(a[0]['resaleNetAfterFirmUSDm'],b[0]['resaleNetAfterFirmUSDm'])

    def test_import_sensitivity_separate_from_observation(self):
        a=cases('2026-02-25')
        self.assertEqual({x['passThroughPct'] for x in a['importSensitivity']['outcomes']},{0,50,100})
        self.assertNotIn('importAtReportedPassThrough',a)
        b=cases('2026-08-26')['importAtReportedPassThrough']['outcomes']
        self.assertEqual({x['passThroughPct'] for x in b},{0})
        self.assertTrue(any(D(x['contributionUSDm'])>0>D(x['incrementalVersusAlternativeUSDm']) for x in b))

    def test_collateral_is_not_advance_rate(self):
        rows=[x for x in cases()['collateral']['outcomes'] if x['haircutPct']==25]
        gaps=[D(x['shortfallUSDm']) for x in rows]
        self.assertTrue(gaps[0]<gaps[1]<gaps[2])
        self.assertLess(D(rows[-1]['signedBreakEvenHaircutPct']),0)
        self.assertIsNone(cases()['loan45']['outcomes'][0]['undrawnFeeUSDm'])

    def test_reimbursement_is_not_immediate(self):
        a=cases()['support']['outcomes']
        r=next(x for x in a if x['netReplacementProceedsUSDm']==50 and x['reimbursementPct']==100)
        self.assertEqual(r['initialCashUSDm'],'50.000000')
        self.assertGreater(D(r['residualCostPvUSDm']),0)
        self.assertEqual(cases()['cloud']['outcomes'][-1]['assumedFeeUSDm'],'0.000000')


if __name__ == '__main__':
    unittest.main()
