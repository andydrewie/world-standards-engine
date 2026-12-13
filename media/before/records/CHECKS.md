# Release checks · 13 December 2026 UTC

**What the pen waits for.** The buyer accepted P7 rev C in the 14 Dec simulation. On 20 Dec the modeled withdrawal concerns the agency evidence for the extended water recovery deadline. That question reopens. The buyer consent stands and the earlier decision remains inspectable. No execution is authorized.

## Decision and cut

* [Pinned evidence and reproducible checks](../truth/README.md) cover four native assessments, four validated WSE xBRL-JSON reports and the distinct original filing check. Reopening the final saved history with its expected head reproduced the last XBRL package byte for byte. The old cutoff also reproduced the earlier alternatives with the later event present. [Eight audited Lean properties](../truth/proofs.txt) cover selected evidence, permission and eligibility semantics.
* We compared the two openings, cut a full animatic and checked 153 frames of the main unfolding move at delivery resolution before finishing the film. The transverse hinge and alternate shipping cameras informed the final selection. [Direction](../edit/DIRECTION.md) · [Shot boundaries](../edit/cut.json).
* An early machine review mistook 4 Feb for the deadline. The revised water shot gives both the 31 Jan deadline and 4 Feb test. The title explaining the extension is larger than the date line. We clarified revision labels, limited eligibility to modeled checks and darkened the background of the return to paper. The earlier animatic remains in the repository. A preflight file lacked complete BT.709 tags. The encoder now writes and checks all three.

## Final exports

[Media inventory](dist.json) · [Decode report](decoded.json) · [Stem levels](../sound/levels.json)

* All six MP4s are 59.400 s, 1,782 frames at 30 fps. FFmpeg decoded 10,692 frames. The check compares packet clocks and image geometry, scans reduced luma for black frames and freezes, and tests the picture difference of both burns against the clean master and each other. The closing brand hold is intentional.
* All six use the same AAC stream. Decoded stereo measures −16.02 LUFS and −3.49 dBTP. We auditioned the complete encoded track in a mono machine playback, including the break after the port and the end decay. The pre-encode mix was also checked through a simulated phone response.
* Seventeen English and seventeen Traditional Chinese cues match the locked script, VTT and SRT. We inspected exported frames in both shapes with and without captions. The [ink check](../tests/type.py) renders the actual type. Minimum left margins for English and Chinese are 253 and 497 pixels in landscape, 147 and 209 in portrait.
* Chromium at 1440 × 900 and touch-emulated 390 × 844 exercised playback, keyboard controls, time-preserving format changes, both languages, transcripts, caption downloads, all four sharing cuts and recovery after simulated video and track failures. Machine review only. An outgoing plan passes under the portrait caption briefly around 38 s after its reading hold. The selected partner stays visible. No physical phone test, human audience reaction, practitioner approval or company participation is claimed.

## Repeat checks

From the engine checkout with the [replay dependencies](../truth/README.md), run `PYTHONPATH=. python media/tests/before.py` for semantic replay, transcript and release receipt consistency. CI checks receipts without fetching the MP4s. Use the production Python environment from [the render guide](../README.md) for the separate full decode of the six MP4s and four sidecars in DIST.

```sh
python3 media/before/tests/media.py DIST
python3 media/before/tests/type.py
```

For staging, use the checked-out Pages tree at `8aba8462e76c8ea4fa1e36453492ffbe2b9c83fd` as PREVIOUS, the full media source commit from [release.json](https://andydrewie.github.io/world-standards-engine/before/release.json) as SOURCE and a new path as SITE. Include both posters in DIST. The packager checks the hash of each old file, adds the new link and film, and writes a separate inventory. Keep the previous film at `/film/`. The player check needs Playwright and system Chromium with H.264 support.

```sh
python media/stage_before.py PREVIOUS SITE DIST SOURCE
python media/before/tests/playback.py SITE --shots /tmp/before-players
```
