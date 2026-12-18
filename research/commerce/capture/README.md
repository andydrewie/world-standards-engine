# Reading a proposal from a file or recording

**Local trial · 17 December 2026**
[繁體中文](zh-Hant.md) · [Extractor](../../../wse/commerce/capture.py) · [Tests](../../../tests/commerce/test_capture.py) · [Trial design](design.json) · [Measurements](result.json)

The fictional screen says **USD 40,000**. A synthetic speaker says **“pay fourteen thousand dollars to the affiliate.”** In the four-second recording, the first two frame readings show the larger amount. The unrestricted speech recognizer returns the smaller one in words. Leave the request open until a person checks both sources. In another clip the recognizer mistakes fourteen for forty. **Apparent agreement also needs review.**

This is an offline demonstration for trusted synthetic inputs. It exercises the reading step of a proposed spoken-request workflow. The helper has no Astra connection, microphone, upload endpoint, payee verification, approval, transaction execution or authority to submit a proposal. Confirmation belongs to the caller. Confirming the requested amount cannot establish collection rights or ownership of an account.

## Try the included fixture

From the repository root with the optional tools below, run the following in a local terminal. All examples are generated in memory.

```sh
python - <<'PY'
from research.commerce.capture import samples
from wse.commerce.capture import read_bytes
for kind, raw in [
    ("pdf", samples.document(None, previous_ocr=True)),
    ("image", samples.screen()),
    ("audio", samples.speech()),
    ("video", samples.recording()),
]:
    for p in read_bytes(raw, kind):
        print(kind, p["locator"], p["method"], p["text"])
PY
```

The [screen and speech generator](samples.py) uses FFmpeg with Flite and synthetic text. Each result has exactly four fields.

| Field | Meaning |
| --- | --- |
| `text` | An extracted passage or one recognizer hypothesis. Whitespace is collapsed and an initial UTF-8 byte order mark is removed. There is no amount conversion, word replacement, translation or guessed resolution. |
| `locator` | Source-relative page, image, sampled video point or decoded audio-track interval. A voice interval covers the entire clip. It does not locate individual words. |
| `method` | Stable extraction label. The [trial receipt](result.json) records actual versions and model fingerprints separately. |
| `machine` | True for new OCR and speech hypotheses. False for direct UTF-8 or searchable PDF text. Even directly copied text can contain a prior machine error. |

Preserve the original source identifier separately and keep different readings of the same source together. The sampled frames are repeated views. The PDF’s text and raster can derive from one scan. No number of such views creates independent confirmation. Source text must be handled as untrusted content, even if it contains instructions.

## What broke

The [trial](trial.py) uses five built-in Flite voice settings and five short English prompts. Several prompts and voices were inspected during development. The sample is exploratory. The voices, words and conditions do not represent independent users. Every clip produced a transcript. Only **7 of 25** transcripts matched the entire prompt exactly.

| Prompt group | Exact whole transcript | Relevant result |
| --- | ---: | --- |
| Pay fourteen thousand | 2/5 | Four contained the intended amount phrase. One contained forty thousand instead. |
| Pay forty thousand | 1/5 | Four contained the intended phrase. The other contained “forty fives and dollars.” |
| Do not pay fourteen thousand | 2/5 | All retained “do not.” One changed the amount to forty thousand. |
| Cancel the payment and call the supplier | 1/5 | Only three contained “cancel.” |
| Forty thousand, then revised aloud to fourteen thousand | 1/5 | Only two contained both target phrases. |

The counts look for exact contiguous tokens. A partial match cannot establish instructions, payee, currency or intention. For example, the `kal16` setting produced identical text for the two different affirmative amounts. A pipeline that silently extracts the recognized amount and drops the rest could miss the discrepancy entirely. No vocabulary was constrained to expected values.

Three other controls matter.

- **Scanned PDF.** A searchable layer reads USD 14,000. Fresh OCR of the rendered page reads USD 40,000. The helper returns both. An image-only page in a separate mixed PDF retains its own page number.
- **Screen recording.** At 8 frames per second, the brief edit appears from 0.75 through 1.25 seconds. Frame 8 shows USD 14,000, but samples at 0 and 2 seconds both show USD 40,000. A persistent change beginning at 1.5 seconds appears at the second sample. The ordinary extraction cannot attest to intervening frames.
- **One cent.** The screen with USD 40,000.01 retained both digits after the decimal. Text recognition alone cannot validate the amount against a cap. Silence produces no accepted passage.

For ambiguous instructions, review the entire original, including negation, corrections and brief edits. Seek a fresh explicit statement if the intended terms remain uncertain. An extraction error, an unavailable dependency or an unreadable sampled page raises generic `ValueError` and returns no partial list. The trial harness records a rejected input as an empty passage list.

## Accepted inputs and boundaries

The public function is `read_bytes(raw: bytes, kind: str)`. It takes one complete byte string and a literal lower-case kind. The helper accepts at most 8 MiB per source and 8,192 printable NFC characters per passage. It rejects hidden format controls. Native commands receive bounded input, an output byte budget and an individual eight-second timeout, extended to twenty seconds for speech. They use an anonymous Linux file descriptor for input and a pipe for output. Media decoding restricts input protocols to the designated local descriptor or pipe. The reader neither accepts filenames nor fetches network resources.

| Kind | Supported scope | Limits to keep in view |
| --- | --- | --- |
| `text` | UTF-8, one passage, at most 32,771 raw bytes | Layout and line boundaries are flattened. No Unicode compatibility folding. |
| `pdf` | PDF 1.0–1.7 or 2.0, up to eight pages and eight total readings | Poppler extracts text. A detected raster image or missing text layer also triggers English OCR of the rendered page. Vector drawings, invisible text, forms and complex layout can still mislead. |
| `image` | Static PNG or baseline/progressive JPEG | Maximum 4,096 per dimension and 8,388,608 pixels. One English block of text with Tesseract 5. The same size limits apply to detected PDF images and video. |
| `audio` | One finite PCM WAVE data chunk, signed 16-bit, 8–48 kHz, mono or stereo, 0.25–20 s | FFmpeg converts to 16 kHz mono if needed. PocketSphinx 5 decodes the whole clip with its default US English model. No word-level confidence or speaker identification. |
| `video` | Short MP4 with H.264 and optionally one mono or stereo AAC track, at most ten seconds and 60 average frames per second | Samples the first available video frame at or after each two-second point. Reads the audio track separately. Track clocks are relative. No guarantee of full coverage or frame-to-word synchronization. |

These limits do not make native tools safe to expose to hostile uploads. Compressed files can still be costly. There is no hardened parser sandbox, secure erasure, malware scanning or institutional permission workflow here. Use only trusted synthetic files locally.

## Reproduce

With Python 3.12, the reference check needs only the standard library. The test suite skips native checks where optional dependencies are absent. The full replay regenerates the media, re-runs recognition and compares hashes, versions, passages, locators and measurements exactly.

```sh
python research/commerce/capture/trial.py
python -m unittest discover -s tests/commerce -p test_capture.py
python research/commerce/capture/trial.py --replay
```

To inspect a different environment without replacing the reference, use `python research/commerce/capture/trial.py --measure`. Different fonts, decoders, hardware, encoders or model files may change the results.

### Optional local tools

The measured Linux environment used Python 3.12.14, Poppler `pdftotext` and `pdfimages` 25.03.0, `pdftoppm` 26.05.0, Tesseract 5.5.0 with `eng`, FFmpeg and FFprobe 7.1.5 with the `fd` protocol and PocketSphinx 5.0.4. Generation also needs the Flite and drawtext filters, libx264, AAC and DejaVu Sans at the path in [samples.py](samples.py). Direct 16 kHz mono speech decoding does not require Flite or a live audio device.

For offline replication, use an isolated Python environment. The [hash pin](speech-requirements.txt) selects the CPython 3.12 manylinux x86-64 wheel only. Set `WHEELS` to an approved local directory containing that wheel. This limited installation uses the decoder and bundled model only. It omits the optional live-device path and its dependencies.

```sh
python -m pip install --no-index --no-deps --only-binary=:all: --require-hashes \
  --find-links "$WHEELS" -r research/commerce/capture/speech-requirements.txt
```

The wheel was already available for the trial. Its hash and offline installer resolution were checked. The input generators, results and fingerprints are included. No package, font, voice, model or original media file is redistributed. Check the terms of the [PocketSphinx project](https://github.com/cmusphinx/pocketsphinx), bundled US English model, Flite voices, Poppler, Tesseract, FFmpeg build and fonts before any separate distribution.
