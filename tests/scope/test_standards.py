"""Catalog refresh can open a source review, never silently edit a decision."""
import unittest
from unittest.mock import patch

from wse import standards as watch
from wse.records import canonical, load


class SourceWatch(unittest.TestCase):
    def test_published_receipts(self):
        current = load(watch.BASE/"catalog-check.json")
        previous = load(watch.BASE/"prior-catalog.json")
        pins = load(watch.BASE/"control-pins.json")
        self.assertEqual(current["tag"],watch.TAG)
        self.assertEqual(current["reviewChecks"],[])
        self.assertEqual(previous["reviewChecks"],["integrity","isolate"])
        for source,controls in watch.MAPPING.items():
            info = current["catalogs"][source]
            self.assertEqual(info["fileSha256"],watch.SOURCE[source]["sha256"])
            self.assertEqual(info["controls"],pins[source]["controls"])
            self.assertEqual(current["urls"][source],watch.source_url(source,watch.TAG))
            old = previous["catalogs"][source]
            self.assertNotEqual(info["fileSha256"],old["fileSha256"])
            for control in controls:
                self.assertEqual(info["controls"][control]["textSha256"],old["controls"][control]["textSha256"])
        self.assertEqual(previous["catalogs"]["nist-csf-20-oscal"]["comparison"]["ID.RA-09"],
                         "control-context-changed")

    def test_fresh_and_changed(self):
        def fixture(name):
            controls = [dict(id=k, parts=[dict(id=v[0],name="statement",prose="first")])
                        for k,v in watch.MAPPING[name].items()]
            return canonical(dict(catalog=dict(metadata={"version":"example"},groups=[{"id":"a","controls":controls}])))

        pins = {k:watch.extract(k,fixture(k)) for k in watch.MAPPING}
        with patch.object(watch,"SOURCE",{k:dict(sha256=v["fileSha256"]) for k,v in pins.items()}):
            self.assertEqual(watch.analyze(fixture,pins)["reviewChecks"],[])
            csf = "nist-csf-20-oscal"
            for value, expected in [(b"second","statement-changed"),(b"","unavailable-or-invalid")]:
                def read(k):
                    return fixture(k).replace(b"first",value) if k==csf else fixture(k)
                r = watch.analyze(read,pins)
                self.assertEqual(r["reviewChecks"],["integrity"])
                row = r["catalogs"][csf]
                self.assertEqual(row.get("error") or row["comparison"]["ID.RA-09"],expected)
            failed = watch.analyze(lambda _:b"unreadable", pins)
            self.assertEqual(failed["reviewChecks"],["integrity","isolate"])

    def test_source_lock(self):
        with self.assertRaises(ValueError):
            watch.source_url("nist-csf-20-oscal","main")
