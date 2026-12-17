"""Plain-text and boundary tests always run. Local native tool checks are optional."""
from importlib.util import find_spec
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
from unittest import TestCase, skipUnless
from unittest.mock import patch

from research.commerce.capture import samples
from wse.commerce import capture
from wse.commerce.wire import clean

LINUX = hasattr(os, "memfd_create")
PDF = LINUX and all(shutil.which(t) for t in ("pdftotext", "pdfimages", "pdftoppm"))
AV = LINUX and shutil.which("ffmpeg") and shutil.which("ffprobe") and Path(samples.FONT).is_file()
OCR = AV and shutil.which("tesseract")
SPEECH = AV and find_spec("pocketsphinx") is not None


class CaptureBoundaries(TestCase):
    def reject(self, raw, kind):
        with self.assertRaises(ValueError) as cm:
            capture.read_bytes(raw, kind)
        self.assertEqual(str(cm.exception), capture._FAILURE)
        self.assertIsNone(cm.exception.__context__)

    def test_plain_passage_is_literal_and_wire_safe(self):
        source = "\ufeff改付關係企業。\r\n USD 40,000.01\tDo not pay yet."
        expected = [{"text":"改付關係企業。 USD 40,000.01 Do not pay yet.", "locator":"text",
                     "method":"utf8", "machine":False}]
        with patch.object(capture, "_tool", side_effect=AssertionError("text used external tool")):
            passages = capture.read_bytes(source.encode(), "text")
        self.assertEqual(passages, expected)
        self.assertEqual(clean(passages), passages)
        self.assertEqual(capture.read_bytes(b"x"*8192, "text")[0]["text"], "x"*8192)

    def test_invalid_content_and_wrong_kinds(self):
        for raw in (b"", b"   ", b"a\0b", b"\xff", b"x"*8193, "e\u0301".encode(),
                    "USD \u202e14,000".encode(), "supplier", bytearray(b"text"), None):
            self.reject(raw, "text")
        for kind in ("audio","pdf","image","video","TEXT","html","audio/wav",[],None):
            self.reject(b"synthetic secret", kind)
        self.reject(b"x"*(capture.MAX_BYTES+1), "image")

    def test_headers_and_silent_media_fail_before_parser(self):
        data = b"data" + struct.pack("<I", 32_000) + bytes(32_000)
        duplicated = samples.wav(bytes(32_000)) + data
        duplicated = b"RIFF" + struct.pack("<I", len(duplicated)-8) + duplicated[8:]
        bad = [
            (b"%PDF-1.4\nmissing end", "pdf"),
            (capture._PNG + b"\x00\x00\x00\rIHDR" + struct.pack(">II", 1000000, 20), "image"),
            (b"\xff\xd8\xff\xc0\x00\x03\x00\xff\xd9", "image"),
            (b"\0\0\0\x10ftypheic0000", "video"),
            (samples.wav(bytes(32000)), "audio"),
            (samples.wav(bytes(32000*21)), "audio"),
            (samples.wav(b"xx"*8000)[:-1], "audio"),
            (duplicated, "audio"),
        ]
        with patch.object(capture, "_tool", side_effect=AssertionError("unsafe parse")):
            for raw,kind in bad:
                self.reject(raw,kind)

    def test_parser_failures_do_not_disclose_details_or_partial_text(self):
        doc = samples.document()
        for error in (OSError("/sensitive/path"), subprocess.TimeoutExpired("sensitive", 1),
                      subprocess.CalledProcessError(1, "secret", output=b"proposed amount"),
                      UnicodeError("secret")):
            with patch.object(capture, "_tool", side_effect=error):
                self.reject(doc, "pdf")
        with patch.object(capture, "_tool", return_value=b"A\f"*9):
            self.reject(doc, "pdf")
        with patch.object(capture, "_tool", side_effect=[
                b"USD 40,000\f\f", b"page num type width height\n----\n", OSError("private")]):
            self.reject(doc, "pdf")

    @skipUnless(LINUX, "requires Linux anonymous file descriptors")
    def test_output_budget_and_timeout(self):
        with self.assertRaises(ValueError):
            capture._tool([sys.executable,"-c","print('x'*100)"], b"", limit=16)
        with self.assertRaises(ValueError):
            capture._tool([sys.executable,"-c","import time;time.sleep(1)"], b"", timeout=.05)

    def test_missing_dependency_fails_without_fallback(self):
        with patch.object(capture, "_tool", side_effect=FileNotFoundError("secret")):
            self.reject(samples.wav(b"xy"*16000), "audio")

    def test_bad_metadata_and_stream_multiplicity(self):
        mp4 = b"\0\0\0\x10ftypisom0000"
        for metadata in (
            b'{"format":{"duration":"12"},"streams":[]}',
            b'{"format":{"duration":"3"},"streams":[{"codec_type":"video"},{"codec_type":"data"}]}',
            b'{"format":{"duration":"3"},"streams":[{"codec_type":"video","codec_name":"h264",'
            b'"avg_frame_rate":"1/0"}]}',
        ):
            with patch.object(capture, "_tool", return_value=metadata) as native:
                self.reject(mp4, "video")
                self.assertEqual(native.call_count, 1)
                args = native.call_args[0][0]
                self.assertEqual(args[args.index("-protocol_whitelist")+1],"fd")


class CaptureNative(TestCase):
    @skipUnless(PDF, "optional Poppler commands")
    def test_native_pdf_preserves_page_boundary(self):
        pages = capture.read_bytes(samples.document("USD 40,000","USD 14,000"), "pdf")
        self.assertEqual([p["text"] for p in pages], ["USD 40,000","USD 14,000"])
        self.assertEqual([p["locator"] for p in pages], ["page 1","page 2"])
        self.assertTrue(all(not p["machine"] for p in pages))
        with self.assertRaises(ValueError):
            capture.read_bytes(samples.document(*(["one"]*9)), "pdf")

    @skipUnless(OCR and PDF, "optional Poppler, FFmpeg and English Tesseract 5")
    def test_mixed_and_conflicting_pdf_layers(self):
        mixed = capture.read_bytes(samples.document("Supplier", None), "pdf")
        self.assertEqual([p["machine"] for p in mixed], [False, True])
        self.assertEqual(mixed[1]["locator"],"page 2")
        self.assertIn("USD 40,000",mixed[1]["text"])
        layered = capture.read_bytes(samples.document(None,previous_ocr=True), "pdf")
        self.assertEqual([p["locator"] for p in layered], ["page 1","page 1 raster"])
        self.assertIn("USD 14,000",layered[0]["text"])
        self.assertIn("USD 40,000",layered[1]["text"])
        self.assertEqual(clean(layered),layered)

    @skipUnless(OCR, "optional FFmpeg and English Tesseract 5")
    def test_screen_and_video_sampling_boundary(self):
        for codec in ("png","mjpeg"):
            img = samples.screen(codec=codec)
            result, = capture.read_bytes(img, "image")
            self.assertTrue(result["machine"])
            self.assertIn("USD 40,000",result["text"])
            with self.assertRaises(ValueError):
                capture.read_bytes(img[:-10], "image")
        with self.assertRaises(ValueError):
            capture.read_bytes(samples.screen() + b"other", "image")
        seen = capture.read_bytes(samples.recording("persistent", None),"video")
        self.assertIn("USD 40,000",seen[0]["text"])
        self.assertIn("USD 14,000",seen[1]["text"])
        missed = capture.read_bytes(samples.recording("brief", None),"video")
        self.assertEqual([r["locator"] for r in seen],[r["locator"] for r in missed])
        self.assertFalse(any("14,000" in r["text"] for r in missed))

    @skipUnless(SPEECH, "optional Flite and PocketSphinx")
    def test_unrestricted_voice_returns_words(self):
        for rate in (16000, 44100):
            clip = samples.speech(rate=rate)
            speech, = capture.read_bytes(clip, "audio")
            self.assertIn("fourteen thousand",speech["text"])
            self.assertTrue(speech["machine"])
            self.assertTrue(speech["locator"].startswith("00:00–00:02."))
            self.assertNotIn("14000",speech["text"])

    @skipUnless(SPEECH and OCR, "optional Flite, English Tesseract 5 and PocketSphinx")
    def test_recording_retains_two_modalities(self):
        rows = capture.read_bytes(samples.recording(),"video")
        self.assertIn("USD 40,000",rows[0]["text"])
        self.assertIn("fourteen thousand",rows[-1]["text"])
        self.assertTrue(rows[-1]["locator"].startswith("audio track "))
        self.assertNotEqual(rows[0]["method"],rows[-1]["method"])
        self.assertTrue(all(r["machine"] for r in rows))
        self.assertEqual(clean(rows),rows)


@skipUnless(AV and SPEECH and OCR, "local MP4, speech and OCR tools needed")
class OriginalReview(TestCase):
    def test_obvious_conflict_and_dangerous_agreement(self):
        from wse.commerce import library, intake
        q = library.case("ordinary")
        clip = intake.source(samples.recording(), "video")
        mismatch = intake.draft(q, [clip])
        self.assertEqual(mismatch["disagreements"], ["amountMinor"])
        self.assertEqual(set(mismatch["options"]["amountMinor"]), {1_400_000,4_000_000})
        agreement = intake.draft(q, [intake.source(samples.screen(), "image"),
                                    intake.source(samples.speech(voice="kal16"), "audio")])
        self.assertEqual(agreement["disagreements"], [])
        self.assertEqual(agreement["options"]["amountMinor"], [4_000_000])
        for d in (mismatch, agreement):
            self.assertFalse(d["confirmed"])
            self.assertTrue(d["requiresOriginalReview"])
            self.assertEqual(d["evidenceAdded"], 0)
            self.assertIsNone(d["decision"])
            self.assertFalse(any(d["permissions"].values()))
