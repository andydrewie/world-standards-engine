"""Acceptance checks for scope1-fit/1. The request is independent of the parser."""

from copy import deepcopy
import unittest
from unittest.mock import patch

from apps.scope.example import example
from wse import assurance_fit as legacy
from wse.records import ROOT, canonical, decode_json
from wse.scope import POLICY, assess, export, reopen, _hash
from wse.scope_source import extract


def draft(text=None):
    native = (ROOT / "cases/scope/line4.txt").read_bytes() if text is None else text.encode()
    x = extract(native, "text")
    target = dict(
        name="Example Components Ltd",
        scheme="https://example.org/entities",
        identifier="34561123",
        metric="Scope1",
        amount="342.500",
        unit="tCO2e",
        start="2025-01-01",
        end="2025-12-31",
        population="East site • line 4",
        party="Finance",
        purpose="Review",
        preparer="Example analyst",
        cutoff="2026-04-01",
        level="reasonable",
    )
    links = {
        "entity": "https://example.org/entities#34561123",
        "population": "East site • line 4",
        "terms": "Finance|Review",
    }
    fields = {
        k: [
            dict(
                v,
                status="accepted",
                note="Reviewed synthetic fixture only",
                **({"mapping": links[k]} if k in links else {}),
            )
        ]
        for k, v in x["proposals"].items()
    }
    doc = dict(
        id="a",
        title="Fictional opinion",
        reference="Training archive / A / p. 1",
        version="1",
        known="2026-04-01",
        acquired="2026-04-12",
        withdrawn="",
        conversion=False,
        fields=fields,
        extraction=x,
    )
    return dict(policy=POLICY, target=target, candidates=[doc], reason="Synthetic training", xbrl=None)


def last(p):
    return p["versions"][-1]["result"]


def row(p, i=0):
    return last(p)["candidates"][i]


def states(p):
    return {f["id"]: f["state"] for f in row(p)["facets"]}


class Review(unittest.TestCase):
    def test_dated_public_answers(self):
        p = example()
        self.assertEqual(
            [[r["technical"] for r in v["result"]["candidates"]] for v in p["versions"]],
            [["mismatch", "mismatch"], ["match", "mismatch"], ["withdrawn", "mismatch"]],
        )
        earlier = decode_json(export(p, 2, "json"))
        self.assertEqual(reopen(earlier)["versions"], p["versions"][:2])
        self.assertEqual([x["facet"] for x in last(earlier)["changes"]], ["boundary"])
        self.assertEqual(row(earlier)["reliance"], "unresolved")
        self.assertFalse(last(earlier)["permissionGranted"])
        self.assertEqual(len(row(earlier)["findings"]), 7)
        self.assertEqual(len(states(earlier)), 11)
        for lang, word in [("en", "Reliance unresolved"), ("zh-Hant", "信賴權限未定")]:
            text = export(earlier, 2, lang).decode()
            self.assertIn(word, text)
            self.assertIn("2196516", text)
            self.assertIn("p.1 L", text)

    def test_unresolved_reading_is_separate_from_use(self):
        d = draft()
        d["candidates"][0]["fields"]["procedure"][0]["status"] = "unresolved"
        packet = assess(d)
        en, zh = (export(packet, 1, lang).decode() for lang in ("en", "zh-Hant"))
        self.assertIn("procedure · Unresolved", en)
        self.assertIn("查證程序 · 待釐清", zh)
        self.assertIn("合理確信", zh)
        self.assertIn("信賴權限未定", zh)

    def test_missing_labels_and_edition_never_decide_fit(self):
        source = (ROOT / "cases/scope/line4.txt").read_text()
        for key, original, missing in (
            ("provider", "Example review laboratory", ("N/A", "Unknown", "—", "未提供")),
            ("criteria", "ISO 14064-1:2018", ("未知", "ISO 14064-1")),
            ("procedure", "ISO 14064-3:2019", ("TBD", "ISO 14064-3")),
        ):
            for value in missing:
                with self.subTest(value=value):
                    d = draft(source.replace(original, value))
                    c = d["candidates"][0]
                    self.assertNotIn(key, c["extraction"]["proposals"])
                    self.assertEqual(row(assess(d))["technical"], "unknown")
                    manual = draft()["candidates"][0]["fields"][key][0]
                    manual.update(status="corrected", note="Attempt to insert a placeholder", value=value)
                    c["fields"][key] = [manual]
                    with self.assertRaisesRegex(ValueError, "unresolved"):
                        assess(d)
        different = draft(source.replace("ISO 14064-3:2019", "ISO 14064-3:2006"))
        self.assertEqual(states(assess(different))["procedure"], "no")
        d = draft()
        d["target"]["population"] = "未提供"
        with self.assertRaisesRegex(ValueError, "actual claim"):
            assess(d)

    def test_dates_and_change_history(self):
        d = draft()
        self.assertEqual(row(assess(d))["technical"], "match")
        d["target"]["cutoff"] = "2026-03-31"
        early = assess(d)
        self.assertEqual(set(states(early).values()), {"unknown"})
        d["target"]["cutoff"] = "2026-04-01"
        newer = assess(d, early)
        self.assertEqual(row(newer)["technical"], "match")
        d["target"]["start"] = "2025-02-01"
        later = assess(d, newer)
        self.assertEqual([r["facet"] for r in last(later)["changes"]], ["period"])
        d["candidates"][0]["withdrawn"] = "2026-04-01"
        final = assess(d, later)
        self.assertEqual(row(final)["technical"], "withdrawn")
        self.assertEqual(reopen(final)["versions"][:2], newer["versions"])
        d["candidates"][0]["withdrawn"] = ""
        with self.assertRaises(ValueError):
            assess(d, final)
        d["candidates"][0]["known"] = "2026-03-01"
        d["target"]["cutoff"] = "2026-03-19"
        self.assertEqual(set(states(assess(d)).values()), {"unknown"})
        d["target"]["cutoff"] = "2026-03-20"
        self.assertEqual(states(assess(d))["document-available"], "conflict")
        d["candidates"][0]["known"] = "2026-03-20"
        self.assertEqual(states(assess(d))["document-available"], "yes")
        d["candidates"][0]["known"] = ""
        self.assertEqual(set(states(assess(d)).values()), {"unknown"})
        d["candidates"][0]["withdrawn"] = "2026-03-19"
        with self.assertRaises(ValueError):
            assess(d)

    def test_withdrawn_alias_and_impossible_dates(self):
        d = draft()
        original = assess(d)
        c = d["candidates"][0]
        d["candidates"].append(dict(c, id="other", title="Renamed"))
        c["withdrawn"] = "2026-04-01"
        with self.assertRaisesRegex(ValueError, "duplicates withdrawn"):
            assess(d, original)
        for key, value in (("acquired", "2025-06-03"), ("known", "2025-11-10"), ("issued", "2015-01-01")):
            d = draft()
            c = d["candidates"][0]
            if key == "issued":
                c["fields"][key][0].update(value=value, status="corrected")
            else:
                c[key] = value
            self.assertEqual(row(assess(d))["technical"], "conflict")

    def test_withdrawn_source_other_representations(self):
        d = draft()
        before = assess(d)
        a = d["candidates"][0]
        b = deepcopy(a)
        b["id"] = "b"
        d["candidates"].append(b)
        a["withdrawn"] = "2026-04-01"
        b["extraction"] = extract(a["extraction"]["pages"][0].replace("\n", "\r\n").encode(), "text")
        for ref in (a["reference"], "Another file name"):
            b["reference"] = ref
            with self.assertRaisesRegex(ValueError, "duplicates withdrawn"):
                assess(d, before)
        b["reference"] = a["reference"]
        b["extraction"] = extract((a["extraction"]["pages"][0] + "End of page.").encode(), "text")
        with self.assertRaisesRegex(ValueError, "duplicates withdrawn"):
            assess(d, before)
        b["withdrawn"] = a["withdrawn"]
        self.assertEqual([r["technical"] for r in last(assess(d, before))["candidates"]],
                         ["withdrawn", "withdrawn"])

    def test_no_pooling_or_unreviewed_labels(self):
        d = draft()
        a = d["candidates"][0]
        b = deepcopy(a)
        b["id"] = "b"
        del a["fields"]["level"]
        del b["fields"]["amount"]
        d["candidates"].append(b)
        p = assess(d)
        self.assertEqual([c["technical"] for c in last(p)["candidates"]], ["unknown", "unknown"])
        a["fields"]["entity"][0]["mapping"] = ""
        a["fields"]["population"][0]["mapping"] = ""
        b["fields"]["level"][0]["status"] = "rejected"
        d["target"]["end"] = "2025-11-01"
        p = assess(d)
        self.assertEqual(
            [states(p)[k] for k in ("issuer", "boundary", "period")], ["unknown", "unknown", "no"]
        )
        self.assertEqual(row(p)["technical"], "mismatch")
        self.assertEqual(row(p, 1)["technical"], "mismatch")

    def test_equivalent_scale_and_unknown_crosswalk(self):
        d = draft()
        fields = d["candidates"][0]["fields"]
        fields["amount"].append(dict(fields["amount"][0], status="corrected", value="342.5"))
        self.assertEqual(row(assess(d))["technical"], "match")
        fields["entity"][0]["mapping"] = "unknown"
        with self.assertRaises(ValueError):
            assess(d)

    def test_terms_do_not_determine_fit(self):
        d = draft((ROOT / "cases/scope/line4.txt").read_text() + "Terms: restricted\n")
        p = assess(d)
        self.assertEqual((row(p)["technical"], row(p)["reliance"]), ("match", "restricted"))
        d["target"]["party"] = "Someone else"
        q = assess(d, p)
        self.assertEqual(row(q)["reliance"], "unresolved")
        self.assertEqual(row(q)["findings"], row(p)["findings"])
        self.assertEqual([c["facet"] for c in last(q)["changes"]], ["reliance"])

    def test_conflict_vs_express_correction(self):
        text = (ROOT / "cases/scope/line4.txt").read_text() + "Other reading · limited\n"
        d = draft(text)
        levels = d["candidates"][0]["fields"]["level"]
        levels.append(
            dict(value="limited", page=1, line=14, end=14, status="corrected", note="Competing reading")
        )
        p = assess(d)
        self.assertEqual(row(p)["technical"], "conflict")
        levels.reverse()
        self.assertEqual(states(assess(d)), states(p))
        levels[0].update(status="rejected", note="Applies to a different metric")
        d["reason"] = ""
        with self.assertRaises(ValueError):
            assess(d, p)
        d["reason"] = "Resolved the competing level reading"
        q = assess(d, p)
        self.assertEqual(row(q)["technical"], "match")
        self.assertEqual(q["versions"][0], p["versions"][0])
        self.assertEqual([r["facet"] for r in last(q)["changes"]], ["level"])
        issued = d["candidates"][0]["fields"]["issued"]
        issued.append(dict(issued[0], value="2026-10-01", status="corrected"))
        self.assertEqual(row(assess(d))["technical"], "conflict")
        issued.reverse()
        self.assertEqual(row(assess(d))["technical"], "conflict")

    def test_conflicting_end_dates_are_order_independent(self):
        d=draft()
        readings=d["candidates"][0]["fields"]["period"]
        readings.append(dict(readings[0],value="2025-01-01/2026-12-31",status="corrected"))
        for order in (0,1):
            r=assess(d)
            self.assertEqual(states(r)["document-available"],"conflict")
            self.assertEqual(states(r)["period"],"conflict")
            readings.reverse()

    def test_provenance_is_not_optional(self):
        for change in ("anonymous", "new-field", "page", "altered", "fake", "tampered", "bad-map"):
            d = draft()
            c = d["candidates"][0]
            if change == "anonymous":
                d["target"]["scheme"] = ""
            if change == "new-field":
                c["rights"] = True
            if change == "page":
                c["fields"]["metric"][0]["line"] = 1234
            if change == "altered":
                c["extraction"]["pages"][0] += "!"
            if change == "tampered":
                c["fields"]["amount"][0]["value"] = "0"
            if change == "bad-map":
                c["fields"]["entity"][0]["note"] = ""
            if change == "fake":
                c["extraction"]["proposals"]["amount"]["value"] = c["fields"]["amount"][0]["value"] = "0"
            with self.subTest(change=change), self.assertRaises(ValueError):
                assess(d)

    def test_replace_requires_new_id_and_review(self):
        d = draft()
        p = assess(d)
        c = d["candidates"][0]
        revised = extract((c["extraction"]["pages"][0] + "Revision 2\n").encode(), "text")
        original = deepcopy(c)
        c.update(extraction=revised, version="2", fields={})
        with self.assertRaises(ValueError):
            assess(d, p)
        c["id"] = "b"
        with self.assertRaises(ValueError):
            assess(d, p)
        original["withdrawn"] = "2026-04-01"
        d["candidates"].append(original)
        q = assess(d, p)
        self.assertEqual([r["technical"] for r in last(q)["candidates"]], ["unknown", "withdrawn"])
        self.assertEqual(reopen(q)["versions"][0], p["versions"][0])

    def test_history_integrity(self):
        p = assess(draft())
        with patch("wse.scope_source._propose", side_effect=AssertionError("No re-extraction during replay")):
            self.assertEqual(reopen(decode_json(canonical(p))), p)
        for k in ("rewrite", "mixed", "corrupt", "version"):
            q = deepcopy(p)
            v = q["versions"][0]
            if k == "rewrite":
                row(q)["technical"] = "mismatch"
                v["hash"] = _hash(v)
            if k == "mixed":
                q["model"] = "review/2"
            if k == "version":
                v["draft"]["policy"] = "other"
            if k == "corrupt":
                v["result"]["changes"] = [{}]
            with self.assertRaises(ValueError):
                reopen(q)

    def test_zero_precision_and_bad_numbers(self):
        t = legacy.load(legacy.PACKAGE / "evidence.json")["companies"][0]

        def show(x):
            target = dict(amount=x, period=["a", "b"], level="reasonable", procedure="p", criteria="c")
            return legacy._target_rows(t, target, legacy.DEFAULTS, True)[0]["value"]["en"]

        for value, expected in [
            (0, "0"),
            ("0.00", "0.00"),
            ("10.90", "10.90"),
            (0.33, "0.33"),
            ("9999.000001", "9,999.000001"),
        ]:
            self.assertEqual(show(value), expected + " tCO2e")
        self.assertIn("Evidence needed", show(None))
        for amount in ("0", "0.001", "123456789012345678901234567890.1234567890"):
            d = draft((ROOT / "cases/scope/line4.txt").read_text().replace("342.500", amount))
            d["target"]["amount"] = amount
            self.assertEqual(row(assess(d))["technical"], "match")
        for v in ("", None, 0, 1.2, True, "NaN", "-1", "10e3", "01.2", "1,000.5", "12."):
            d = draft()
            d["target"]["amount"] = v
            with self.assertRaises(ValueError):
                assess(d)
        for v in ("", True, "NaN", "-1", "10e3", "1,000.5"):
            with self.assertRaises(ValueError):
                show(v)
