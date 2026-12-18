from copy import deepcopy
from datetime import datetime, date, timedelta, timezone
import unittest
from wse.commerce import inspection, server, wire


class PublicFiling(unittest.TestCase):
    def test_each_second_boundary_is_inclusive(self):
        rows=inspection._records()
        self.assertEqual(len(rows),10)
        self.assertEqual(len(inspection.calendar()),60)
        for clock in inspection.calendar():
            t=datetime.fromisoformat(clock)
            x=inspection.review(clock)
            self.assertEqual(x,inspection.review(x["observedBy"]["eastern"]))
            self.assertEqual(x,inspection.review(x["observedBy"]["taipei"]))
            self.assertEqual(x,wire.decode(server.request(wire.canonical(dict(op="inspection",args=dict(at=clock))))))
            self.assertFalse(any(x["permissions"].values()))
            self.assertEqual([r["number"] for r in x["filings"]],
                             [r["documentNumber"] for r in rows if datetime.fromisoformat(r["filedAt"]["utc"])<=t])
            for r,s in zip(x["filings"],rows):
                self.assertEqual(r["title"],s["title"])
                self.assertEqual(r["filed"],s["filedAt"])
                visible=datetime.fromisoformat(s["pdfUpdatedAt"]["utc"])<=t
                self.assertEqual(set(r),{"number","title","filed","url"} | ({"question","limit","pdfUpdated"} if visible else set()))
                if visible:
                    self.assertEqual(r["pdfUpdated"],s["pdfUpdatedAt"])
                    self.assertEqual(r["question"]["zh"],s["earlySignalZh"])
            # Scratch a later entry, final release, PDF question and agency name.
            projected=deepcopy(rows)
            for i,r in enumerate(projected):
                r.update(publicationDate="2001-01-01",publishedTitle="Changed",agency=[],published=None)
                if t < datetime.fromisoformat(r["pdfUpdatedAt"]["utc"]):
                    r.update(earlySignal="later claim",earlySignalZh="先不提供")
                if t < datetime.fromisoformat(r["filedAt"]["utc"]):
                    r.update(documentNumber="NOT_KNOWN",title="unknown")
                    r["filedAt"]["utc"]="2026-12-17T12:10:01Z"
            self.assertEqual(x,inspection._project(t,list(reversed(projected))))

    def test_equal_instants_and_errors(self):
        a=inspection.review("2026-11-16T21:15:00Z")
        b=inspection.review("2026-11-17T05:15:00+08:00")
        self.assertEqual(a,b)
        self.assertEqual("2026-23529",a["filings"][-1]["number"])
        self.assertNotIn("question",a["filings"][-1])
        for bad in [None,33,{},True,"2026-01-01","2026-01-01T18:12:01","2026-12-18T08:00:00+08:00",
                    "2026-11-17T05:15:00-00:00","2026-11-17T05:15:00+01:60","2026-02-29T01:02:03Z",
                    "2026-01-01T24:01:02Z","2026-12-17T01:00:00+14:01","2022-01-01T00:00:00+05:00"]:
            self.assertRaises(ValueError,inspection.review,bad)

    def test_print_is_a_separate_experiment(self):
        days=[(date.fromisoformat(r["publicationDate"])-date.fromisoformat(r["filedAt"]["eastern"][:10])).days
              for r in inspection._records()]
        self.assertEqual(days,[6,7,6,3,2,1,2,4,3,4])
