"""Cold JSON contract, synthetic files, correction and human-readable routes."""
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase

from wse.commerce import interface as api, library, engine, wire
from wse.commerce.terminal import brief
from wse.commerce.__main__ import parser, execute


ROOT = Path(__file__).resolve().parents[2]


def call(*args, raw=b""):
    return execute(parser().parse_args(args),io.BytesIO(raw))


class Terminal(TestCase):
    def test_echo_compare_verify(self):
        with TemporaryDirectory() as folder:
            p=Path(folder)
            a=p/"a.json"
            a.write_bytes(call("example","ordinary"))
            b=p/"b.json"
            b.write_bytes(call("example","stress"))
            report=p/"report.json"
            report.write_bytes(call("evaluate",str(b)))
            same=call("demo","stress")
            self.assertEqual(same,report.read_bytes())
            self.assertEqual(same,call("evaluate","-",raw=b.read_bytes()))
            expected=json.loads(same)
            self.assertEqual(["capital-stress"],expected["blocking"])
            self.assertEqual(expected["calculations"]["reserveCeilingMinor"],3_500_000)
            self.assertTrue(json.loads(call("replay",str(b),str(report),"--digest",expected["digest"]))["exact"])
            with self.assertRaisesRegex(ValueError,"reference"):
                call("replay",str(b),str(report),"--digest","0"*64)
            self.assertEqual(call("compare",str(a),str(b)),call("pair","stress"))
            edited = json.loads(call("amend",str(a),"-",raw=b'{"proposal.amountMinor":3500001}'))
            self.assertEqual(edited["evidence"],json.loads(a.read_bytes())["evidence"])
            self.assertIn("account",engine.evaluate(edited)["open"])
            self.assertEqual(edited["proposal"]["revision"],2)
            for text in (b'{"proposal.amountMinor":5.2}',b'{"value":1,"value":2}',b'{"evidence":[]}',b'{"asOf":"2025-02-29"}'):
                with self.assertRaises(ValueError):
                    call("amend",str(a),"-",raw=text)

    def test_manual_intake_binding(self):
        with TemporaryDirectory() as folder:
            folder=Path(folder)
            a=folder/"proposal"
            a.write_bytes(call("example","ordinary"))
            raw=b"Pay USD 35,000 to affiliate ACCOUNT-9"
            d=folder/"draft"
            d.write_bytes(call("intake",str(a),"--source","text","-",raw=raw))
            draft=wire.decode(d.read_bytes())
            self.assertEqual(call("intake",str(a),"--text",raw.decode()),d.read_bytes())
            self.assertFalse(draft["confirmed"])
            resolution=dict(digest=draft["digest"],checked=api.intake.CONFIRM,reason="Checked the fictional request",
                            terms={k:v[0] for k,v in draft["options"].items()})
            fresh=json.loads(call("confirm",str(a),str(d),"-",raw=wire.canonical(resolution)))
            self.assertEqual(fresh["evidenceAdded"],0)
            self.assertEqual(fresh["authority"],"proposed-terms-only")
            self.assertIn("account",engine.evaluate(fresh["request"])["open"])
            with self.assertRaises(ValueError):
                call("confirm",str(a),str(d),"-",raw=wire.canonical(dict(resolution,checked=True)))

    def test_no_knowledge_no_inferred_cash(self):
        early=json.loads(call("lease","--as-of","2026-05-05"))
        self.assertIsNone(early["terms"])
        self.assertIsNone(early["issuerSchedule"])
        missing=json.loads(call("lease","--credits-end","unknown"))
        self.assertEqual(missing["state"],"missing-evidence")
        self.assertIsNone(missing["timing"]["nominalFirstDate"])
        late=json.loads(call("lease","--credits-end","2029-11-01"))
        current=json.loads(call("lease"))
        self.assertIsNone(current["actualBenefitMinor"])
        self.assertIsNone(current["availableCashMinor"])
        self.assertEqual(current["timing"]["firstPrincipalMinor"],18975000000)
        self.assertEqual(current["alternate"]["nominalFirstDate"],late["timing"]["nominalFirstDate"])
        self.assertEqual(current["alternate"]["firstDateShiftDays"],181)
        self.assertEqual(current["alternate"]["regularCouponDeltaMinor"],3*18975000000*775//20000)
        for rec in (early,missing,current,late):
            self.assertFalse(any(rec["permissions"].values()))
        for key in api.LEASE_EXCEPTIONS:
            item=json.loads(call("lease","--exception",key))
            self.assertEqual(item["schedule"],[])
        self.assertRaises(ValueError,call,"lease","--credits-end","2029-02-29")
        self.assertRaises(ValueError,call,"lease","--as-of","2027-01-01")

    def test_ancillary_interfaces(self):
        for name in ("request","result","change"):
            self.assertIn("$schema",json.loads(call("schema",name)))
        self.assertIn("requirements",json.loads(call("registry")))
        self.assertEqual(call("joint","change"),call("facility","-",raw=call("facility-example","change")))
        for cmd in (("trace","aligned"),("trial","receipt"),("notice","sent"),
                    ("history","--date","2025-04-10","--actor","regulator","--mode","B"),
                    ("joint","change"),("lease",),("list",),("map","--party","TSMC"),("pair","changed-user")):
            for lang in ("en","zh"):
                out=call(*cmd,"--brief",lang).decode()
                self.assertTrue(out)
                if lang=="zh":
                    self.assertTrue(any(0x4e00<=ord(c)<=0x9fff for c in out))
        self.assertEqual("exporter",json.loads(call("history"))["evaluation"]["actor"])
        self.assertEqual(len(json.loads(call("matrix"))["desks"]),6)

    def test_invalid_input_returns_no_decision(self):
        raw=call("example","ordinary")
        for invalid in (b'{"proposal":0,'+raw[1:],b'{"k":5.2}',b'{"k":NaN}',b'\xff',raw+b'[]',b'[]'):
            with self.assertRaises(ValueError):
                call("evaluate","-",raw=invalid)
        with self.assertRaises(ValueError):
            call("compare","-","-",raw=raw)
        proc=subprocess.run([sys.executable,"-m","wse.commerce","evaluate","-"],
                            cwd=ROOT,input=b'{"k":false,"k":true}',capture_output=True,timeout=20)
        self.assertEqual(proc.returncode,2)
        self.assertEqual(proc.stdout,b"")
        answer=json.loads(proc.stderr)
        self.assertIsNone(answer["decision"])
        self.assertFalse(any(answer["permissions"].values()))

    def test_edition_wide(self):
        # The displayed comparison is the top-level revision decision even
        # when the current standalone request could be read differently.
        for key,row in library.CATALOG.items():
            with self.subTest(case=key):
                op="pair" if row["previous"] else "demo"
                out=api.run(op,name=key)
                self.assertFalse(any(out["permissions"].values()))
                r=out.get("current",out)
                self.assertEqual(r["requestSha256"],wire.sha(library.case(key)))
                self.assertEqual(len(r["questions"]),12)
                for lang in ("en","zh"):
                    self.assertIn(out["handoff"],next(brief(op,out,lang)))
        for key in api.facility_examples.CASES:
            with self.subTest(facility=key):
                value=api.run("joint",name=key,details=False)
                for lang in ("en","zh"):
                    lines = list(brief("joint",value,lang))
                    self.assertIn("Funding only" if lang=="en" else "僅融資部分",lines[0])
                    self.assertIn("Bank review" if lang=="en" else "另行審單"," ".join(lines))
                self.assertFalse(any(value["permissions"].values()))
