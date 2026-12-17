"""Historical exercises use dated sources only. All actual orders remain unidentified."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from datetime import date,timedelta

from wse.commerce import desk, ecosystem as graph, history
from wse.commerce.wire import sha, canonical


def prior(d):
    return (date.fromisoformat(d)-timedelta(days=1)).isoformat()


class HistoricalTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=history._data()
        cls.rows,cls.sources,cls.edges=cls.data

    def read(self,*a,**kw):
        return history.view(*a,**kw,_material=self.data)

    def test_source_provenance_edition_lookup(self):
        keys={row["id"] for row in self.rows+self.edges}
        self.assertEqual(len(self.rows)+len(self.edges),len(keys))
        self.assertTrue(all(ref in keys for _,ref,*_ in desk.STEPS))
        self.assertTrue(all(ref in keys for v in desk.GAPS.values() for ref in v[-1].split()))
        self.assertTrue(set(history.CONTROL+history.FLEET)<=keys)
        with TemporaryDirectory() as td:
            root=Path(td)
            (root/"replay").mkdir()
            (root/"replay/lock.json").write_bytes(graph.LOCK.read_bytes())
            f="replay/briefs.tsv"
            (root/f).write_bytes(graph.read_checked(f)+b"modified")
            with self.assertRaises(ValueError):
                graph.read_checked(f,root)

    def test_retro_only_named_parties_only_until_public(self):
        for ident,when,pub in (("aug22-notice","2022-08-26","2022-08-31"),
                               ("oct23-accelerated","2023-10-23","2023-10-24"),
                               ("h20-notice","2025-04-09","2025-04-15"),
                               ("h20-duration","2025-04-14","2025-04-15")):
            for d in (prior(when),when,prior(pub),pub):
                answer=history.matrix(d,_material=self.data)
                self.assertEqual(ident in answer["publicIds"],d>=pub)
                for a, review in answer["desks"].items():
                    for k,v in review.items():
                        notices={r["id"]:r for r in v["noticeView"]}
                        self.assertEqual(ident in notices, a in {"exporter","regulator"} and k!="B" and d>=when)
                        if ident in notices:
                            self.assertEqual(notices[ident]["publicRecord"],ident if d>=pub else None)
                            self.assertEqual(notices[ident]["known"],when)
                        self.assertIsNone(v["shipmentDecision"])
                        self.assertIsNone(v["estimatedSavings"])
                        self.assertFalse(any(v["permissions"].values()))
                    self.assertEqual(len({review[c]["informationDigest"] for c in "ACD"}),1)

    def test_no_early_financial_assumption_or_retroactive_policy_event(self):
        after=self.read("2025-04-14",since="2025-04-08")
        self.assertEqual(after["change"]["noticesAdded"],["h20-notice","h20-duration"])
        self.assertEqual(after["change"]["publicAdded"],[])
        self.assertNotIn(b"h20Indication",canonical(after))
        self.assertNotIn(b"h20-estimate",canonical(after))
        self.assertEqual(after["evaluation"]["windows"][0]["calendarDays"],69)
        self.assertEqual(self.read("2025-04-15","exporter","B")["evaluation"]["windows"][0]["calendarDays"],75)
        self.assertIn(b"h20Indication",canonical(self.read("2025-04-15")))
        self.assertNotIn(b"q1Charge",canonical(self.read("2025-05-27")))
        self.assertIn(b"q1Charge",canonical(self.read("2025-05-28")))
        self.assertEqual(self.read("2025-12-31")["fleetRecords"],[])
        self.assertNotIn("CT-030",self.read("2026-12-07")["ecosystem"]["ids"])
        self.assertEqual(next(r for r in self.read("2026-12-08")["context"] if r["id"]=="CT-030")["status"],"allegation")
        self.assertNotIn(b"hearing-held",canonical(self.read("2026-12-09")))

    def test_changing_later_data_does_not_change_prior_explicit_view(self):
        # Falsification. Rename future counterparties and inject a root identical
        # to the earliest record. There must be no changed hashes, counts or links.
        data=deepcopy(self.data)
        first="2025-04-09"
        for r in data[2]:
            if r["known"]>first:
                r.update(en="future",root=data[2][0]["root"],to="Unannounced")
        for r in data[0]:
            if r["publicOn"]>first:
                r.update(disclosure="not yet announced",figures=[])
        for c in "ABCD":
            self.assertEqual(self.read(first,"exporter",c),
                             history.view(first,"exporter",c,_material=data))
        self.assertEqual(graph.index(first,rows=data[2]),graph.index(first,rows=self.edges))

    def test_rerun_claim_groups_dates_and_no_transitive_certification(self):
        g=graph.index(history.LAST,rows=self.edges)
        clusters={r["id"]:r["overlap"] for r in g["links"]}
        # The same PDF signals scrutiny once even if encountered by two teams.
        for a,b in (("CT-037","CR-016"),("UP-067","DN-030"),("CT-009","FN-018")):
            self.assertEqual(clusters[a],clusters[b])
        self.assertFalse(any(r["maySatisfyTransaction"] for r in g["links"]))
        t=self.read()
        self.assertEqual(len(t["unknowns"]),8)
        self.assertTrue(all(not r["evidenceForLot"] and r["state"]=="open" for r in t["unknowns"]))
        self.assertEqual(sha({k:v for k,v in t.items() if k!="digest"}),t["digest"])
        for field in ("TSMC","Hon Hai","SK hynix","Samsung Electronics","Micron","Quanta Cloud Technology",
                      "GIGABYTE","ASUS","Supermicro","Wistron","Microsoft","CoreWeave"):
            records=graph.index(history.LAST,party=field,rows=self.edges)["links"]
            self.assertTrue(records,field)
            self.assertTrue(all(field in (r["to"],r["from"]) for r in records))

    def test_earliest_derived_amounts_and_same_base(self):
        self.assertEqual(self.read("2025-11-18")["geography"],[])
        half=self.read("2025-11-19")["geography"]
        self.assertEqual(len(half),1)
        h=half[0]
        self.assertEqual((h["billed"],h["headquarters"],h["globalTotal"],h["delta"]),(8291,16617-2973,147811-57006,5353))
        self.assertIsNone(h["matchedBy"])
        q=self.read("2026-05-20")["geography"]
        self.assertEqual([r["delta"] for r in q],[5353,4137,1216])
        self.assertIsNone(q[2]["matchedBy"])
        self.assertTrue(all(r["matchedBy"] for r in self.read("2026-08-26")["geography"]))

    def test_reader_and_role_are_enforced(self):
        for d,a,k in (("2021-12-31","exporter","A"),("2026-12-18","financier","A"),
                      ("2026-02-29","exporter","A"),("2025-04-14","publisher","C"),
                      ("2025-04-14","supplier","F")):
            with self.assertRaises(ValueError):
                self.read(d,a,k)
        for k in ({"party":""},{"status":"confirmed"},{"lane":"unlimited"},{"since":"2026-12-17"}):
            with self.assertRaises(ValueError):
                graph.index(history.LAST,rows=self.edges,**k)
        with self.assertRaises(ValueError):
            self.read("2026-04-06",since="2026-04-07")

    def test_no_double_count_of_exhibits_or_second_delivery(self):
        known = {x["id"]:x["known"] for x in self.edges}
        for pair in (("UP-072","EN-002"),("UP-088","EN-007"),("CT-012","DN-047")):
            start = max(known[k] for k in pair)
            groups=graph.index(start,rows=self.edges)["overlapGroups"]
            self.assertTrue(any(set(pair)<=set(rows) for rows in groups.values()))
            earlier=graph.index(prior(start),rows=self.edges)["overlapGroups"]
            self.assertFalse(any(set(pair)<=set(rows) for rows in earlier.values()))

    def test_changed_public_evidence_changes_a_desk_even_between_curated_prompts(self):
        a = self.read("2026-08-26","observer","B")
        b = self.read("2026-11-17","observer","B",since=a["asOf"])
        self.assertNotEqual(a["evaluation"]["informationDigest"],b["evaluation"]["informationDigest"])
        self.assertEqual(b["change"]["previous"],a["evaluation"])
        self.assertIn("exposure",b["change"]["prioritiesReopened"])
        self.assertEqual("h200-partial",a["evaluation"]["priorities"]["options"]["latest"]["record"])
        self.assertEqual("fy27-q3-preview",b["evaluation"]["priorities"]["exposure"]["latest"]["record"])
        self.assertEqual("2022-02-16",a["evaluation"]["priorities"]["exposure"]["first"])
        self.assertNotIn("independent",a["calculations"]["h1-net-charge"]["limit"])

    def test_testimony_is_neither_a_filing_nor_earlier_confirmation(self):
        for day,ids,latest in (("03",[],"fy27-q3-hopper"),("04",["hearing-question"],"CT-026"),
                               ("07",["hearing-question","shipment-testimony","partner-notification"],"CT-029"),
                               ("09",["hearing-question","shipment-testimony","partner-notification"],"h200-close")):
            v=self.read("2026-12-"+day)
            self.assertEqual([r["id"] for r in v["transcripts"]],ids)
            self.assertEqual(v["evaluation"]["priorities"]["options"]["latest"]["record"], latest)
            self.assertTrue(all(x["available"]<=v["asOf"] for x in v["transcripts"]))
            self.assertTrue(all(x["kind"]=="question-premise" for x in v["transcripts"] if day<"07"))

    def test_third_party_prompts_are_neither_licenses_nor_early_disclosures(self):
        before=self.read("2025-12-02")
        after=self.read("2025-12-03")
        self.assertNotIn("FD-004",before["ecosystem"]["ids"])
        self.assertIn("FD-004",after["ecosystem"]["ids"])
        self.assertNotIn("FD-005",after["ecosystem"]["ids"])
        self.assertEqual("FD-005",self.read("2025-12-08")["evaluation"]["priorities"]["options"]["latest"]["record"])
        self.assertIsNone(after["evaluation"]["shipmentDecision"])
        self.assertNotIn("FD-010",self.read("2026-12-13")["ecosystem"]["ids"])
        self.assertIn("FD-010",self.read("2026-12-14")["ecosystem"]["ids"])

    def test_analyst_revisions_do_not_make_a_policy_request(self):
        self.assertNotIn("FD-011",self.read("2024-12-11")["ecosystem"]["ids"])
        report=self.read("2024-12-12")
        self.assertIn("FD-011",report["ecosystem"]["ids"])
        self.assertNotIn("FD-011",report["controlRecords"])
        self.assertNotIn("CT-037",report["ecosystem"]["ids"])
        self.assertEqual([],report["evaluation"]["windows"])
        self.assertEqual("FD-011",report["evaluation"]["priorities"]["exposure"]["latest"]["record"])
        self.assertNotIn("FD-012",self.read("2026-12-16")["ecosystem"]["ids"])
        g=graph.index("2026-12-17",rows=self.edges)
        self.assertTrue(any({"FD-011","FD-012"}<=set(r) for r in g["overlapGroups"].values()))
        for day,mode,elapsed in [("2025-04-09","A",118),("2025-04-15","B",124)]:
            w=self.read(day,"exporter",mode)["evaluation"]["windows"]
            self.assertEqual([elapsed],[r["calendarDays"] for r in w if r["start"]=="FD-011"])

    def test_fleet_language_editions_share_one_origin(self):
        v=self.read("2026-05-21")
        self.assertEqual(["CT-039"],v["fleetRecords"])
        self.assertEqual(["CT-039","FD-007"],self.read("2026-05-22")["fleetRecords"])
        g=graph.index("2026-08-14",rows=self.edges)
        self.assertTrue(any({"FD-007","FD-008","CT-015"}<=set(r) for r in g["overlapGroups"].values()))
        self.assertFalse(any(x["maySatisfyTransaction"] for x in g["links"]))

    def test_acceptance_clocks_preserve_management_cutoffs(self):
        def readings(day):
            return {r["key"]:r for r in self.read(day)["sourceClocks"] if r["clock"]=="acceptance"}
        self.assertNotIn("B25",readings("2025-04-14"))
        self.assertEqual("2025-04-16T05:22:59+08:00",readings("2025-04-15")["B25"]["taipei"])
        rows=readings(history.LAST)
        self.assertEqual(26,len(rows))
        self.assertEqual(23,sum(r["dayOffset"]==1 for r in rows.values()))
        self.assertEqual(-2,rows["Q223"]["dayOffset"])
        self.assertNotIn("Q223",readings("2023-08-27"))

    def test_retrospective_record_stays_public_for_all_desks(self):
        # A role is not a grant of access to a particular SEC review or
        # compensation file. Even D gets no fabricated internal chronology.
        boundaries={"2025-03-07":(13,), "2026-01-13":range(14,19), "2026-05-12":(19,20)}
        for when, numbers in boundaries.items():
            names={"FD-%03d"%i for i in numbers}
            for actor in desk.ROLE:
                for condition in history.MODES:
                    earlier=self.read(prior(when),actor,condition)
                    later=self.read(when,actor,condition)
                    for v,arrived in ((earlier,False),(later,True)):
                        ids={r["id"] for r in v["context"]}
                        self.assertEqual(ids&names, names if arrived else set())
                        if not arrived:
                            self.assertTrue(all(k.encode() not in canonical(v) for k in names))
                        insights={r["id"] for r in v["counterevidence"]}
                        self.assertEqual("market" in insights, v["asOf"]>="2026-01-13")
                        self.assertEqual("incentives" in insights, v["asOf"]>="2026-05-12")
                        self.assertTrue(all(k["id"] not in names for k in v["evaluation"]["noticeView"]))
                        self.assertFalse(any(v["permissions"].values()))
                        self.assertIsNone(v["evaluation"]["estimatedSavings"])

    def test_march_cash_plan_is_silent_about_product_trigger(self):
        for d in ("2025-03-07","2025-07-31","2025-08-27","2025-09-10","2026-01-12"):
            x=self.read(d)
            self.assertFalse(x["counterevidence"])
            self.assertNotIn("H20",str(next(r for r in x["context"] if r["id"]=="FD-013")))
            self.assertNotIn(b"SEC-COMMENTS-2025",canonical(x))
        x=self.read("2026-01-13",since="2026-01-12")
        self.assertTrue({"FD-016","FD-018"}<=set(x["change"]["contextAdded"]))
        sale=x["counterevidence"][0]
        self.assertEqual(sale["publicBy"],"2026-01-13")
        self.assertEqual(sale["quantities"],dict(periodEnded="2025-07-27",responseDate="2025-07-31",
            filingDay="2025-08-27",correspondencePublicBy="2026-01-13",revenueUSDmApprox=650,
            daysFromCloseToLetter=4,daysFromLetterToPublic=166,daysFromRevenueDisclosureToPublic=139))
        self.assertFalse(sale["incrementalOutcomeKnown"])
        self.assertIsNone(sale["avoidedLossMinor"])

    def test_proxy_holds_realized_results_fixed(self):
        x=self.read("2026-05-12",since="2026-05-11")
        award=x["counterevidence"][0]
        self.assertEqual(award["publicBy"],"2026-05-12")
        q=award["quantities"]
        self.assertEqual([i["aboveOriginalUSDm"] for i in q["metrics"]],[25900,17300])
        self.assertEqual([i["aboveRevisedUSDm"] for i in q["metrics"]],[55900,41300])
        self.assertTrue(q["capReachedInBothAtFixedResults"])
        self.assertEqual(q["cashPayoutCapPct"],200)
        self.assertEqual(q["singleYearEligibleSharesCapPct"],{"CEO":150,"otherNamedExecutives":200})
        self.assertEqual(q["mechanicalChangeAtFixedResultsPctPoints"],0)
        self.assertFalse(award["incrementalOutcomeKnown"])
        self.assertIsNone(award["avoidedLossMinor"])

    def test_existing_control_precedes_fleet_without_lot_claim(self):
        milestones=("2022-08-21","2024-08-23","2025-10-30","2026-03-24","2026-12-09","2026-12-14")
        for at,ident in zip(milestones,history.INCUMBENT,strict=True):
            self.assertNotIn(ident,self.read(prior(at))["incumbentRecords"])
            day=self.read(at)
            self.assertIn(ident,day["incumbentRecords"])
            self.assertNotIn(ident,day["fleetRecords"])
            self.assertTrue(any(row["id"]==ident for row in day["context"]))
            self.assertFalse(day["evaluation"]["specificOrderVerified"])
        for mode in history.MODES:
            info=self.read("2025-04-09","exporter",mode)
            self.assertEqual(info["incumbentRecords"],["FD-021","FD-022"])
            self.assertFalse(info["fleetRecords"])
            self.assertNotIn("FD-023",info["ecosystem"]["ids"])
