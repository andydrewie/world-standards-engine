# Before You Say Yes · 在你答應之前

**What got the budget signed?** The team found a gap of just one letter, then had to account for four days. Follow a proposed production change from a budget hold to a signature.

**預算為何能核准？** 一個字母、四天落差，讓這條產線的預算從暫緩到簽准，經過五次審查。看看哪份佐證改變了結果，哪些判斷依然成立。

[▶ English](https://andydrewie.github.io/world-standards-engine/before/twin-pinions.html) · [▶ 國語版](https://andydrewie.github.io/world-standards-engine/before/twin-pinions.html?lang=zh-Hant) · [Two-page brief · 雙語決策摘要](paper/decision.pdf) · [Production ZIP](https://andydrewie.github.io/world-standards-engine/before/sign.zip)

## Download the film · 下載影片

Every file runs 59.400 seconds at 30 fps. Clean masters keep the rendered lettering and story titles. The sharing copies include the indicated captions on the picture. Narration is synthetic.

| Voice · 旁白 | Captions · 字幕 | 1920 × 1080 橫式 | 1080 × 1920 直式 |
| --- | --- | --- | --- |
| English | English | [MP4][le] | [MP4][pe] |
| 國語 | 繁體中文 | [MP4][lt] | [MP4][pt] |
| English | 繁體中文 | [MP4][lz] | [MP4][pz] |
| English | Clean | [MP4][l] | [MP4][p] |
| 國語 | 無字幕 | [MP4][lc] | [MP4][pc] |

[English VTT](en.vtt) · [SRT](en.srt)　[國語 VTT](cmn.vtt) · [SRT](cmn.srt)　[英語配繁中 VTT](zh-Hant.vtt) · [SRT](zh-Hant.srt)　[Wide poster](../before/posters/landscape.jpg) · [Vertical poster](../before/posters/portrait.jpg)

## Five reviews

LINE-07 is a fictional proposal to fund a packaging line in Taiwan. These are scenario dates in December 2026. A public filing supplies one reported fact. The proposal, terms, cost estimates, records, judgments and signature are simulated. No company participation is implied.

| Review | What changes | What the team can conclude |
| --- | --- | --- |
| 12 Dec | The buyer approved B. The partner proposes C. | There is no matching consent on file. Put the budget on hold. |
| 13 Dec | The upper estimate falls from NT$760m to NT$710m. | A lower estimate leaves the consent gap open. It establishes no savings. |
| 14 Dec | The buyer accepts C. | Only the partner plan qualifies. The conditional choice still calls for a backup test slot. |
| 20 Dec | A record supporting the deadline extension is withdrawn. | The 4 Feb water recovery test is four days past 31 Jan. Can the team still rely on 10 Feb? One finding reopens. The other 71 stand. |
| 21 Dec | Replacement evidence supports the same 10 Feb deadline. | Only the deadline finding changes. The partner plan qualifies again. A person signs the partner budget. |

**The signature covers the budget alone.** The engine retains the need for board review and the open backup test slot due 10 January 2027. The signature is the filmmaker’s illustration of a human decision. There is no execution grant, completed condition or paid invoice in the record.

**片中的簽名只核准協力方案預算。** 董事會仍須複審，製程負責人也須在 2027 年 1 月 10 日前確認備用測試時段。啟動生產或撥款須另行授權。片中日期屬模擬情境。

The [original four reviews](../before/truth/README.md) pin the engine at [215845ad](https://github.com/andydrewie/world-standards-engine/tree/215845ad3c02b6d6a3ef14c1d5210d9608c983d0). The [fifth review](restore.json) adds one scoped attestation. [Replay code](restore.py) checks the original chain, compares all 72 findings and reproduces 14 and 20 Dec with the later evidence present. A record about **11 Feb** fails the scope check. The date remains unresolved in that control.

* The buyer condition follows a simulated contract. People determine which requirements apply and whether a source can be trusted. The industrial landscape illustrates the [wider ambition](../../CHARTER.md).
* A retained XBRL processor extract supplies consolidated assets at 31 Dec 2025. The 0.01% planning limit is an assumption. Funding needs its own evidence. The [original issuer check](../before/truth/issuer-check.json) is separate from this replay.
* Lean evaluates modeled requirements and checks [specific properties](../before/truth/proofs.txt). Arelle validates the five transformed WSE reports during replay. Python binds evidence, calculates dates and costs, orders eligible plans and preserves the review history. Neither authenticates the documents.

With the [engine setup](../../docs/REPOSITORY_SETUP.md) and both Lean executables built, run from the repository root. Use a new output directory.

~~~sh
PYTHONPATH=. python media/sign/restore.py --out /tmp/line07-reviews
python media/sign/verify.py
python media/sign/check_readmes.py
~~~

## Make the film

The [timed script](cues.json) and [titles](titles.py) use the [revised timeline](timeline.json). The [selected camera](restore_scene/signal.hpp) follows the price down, then brings the buyer’s B and the partner’s C together above the new estimate. Each XBRL key lights its own circuit as it lands. Eight of the thirteen shots use new camera sources in both framings. See [the opening, fold and signature](pen/return.cpp), [the two original toy operators](crew/crew.cpp) and [the level cameras for the estimate, assets, alternatives and evidence](restore_scene/restore.cpp).

**Read the amounts.** The upper estimate turns from NT$760 million to NT$710 million. Both fit the illustrative cap. The [drum inscriptions](amounts.py) use millions and trillions in English, 億元 and 兆元 in Mandarin. Rounded summaries carry ≈ or 約. The three ivory keys identify the filing context. The amount, currency and scale turn together from the reported group assets to the assumed planning limit. The [review record](restore.json) preserves the full NT$7,932,842,500,000 and the NT$793,284,250 cap calculated before rounding. That cap is an assumption, and funding requires separate evidence.

**Watch the nib.** The original lettering spells “Morris” in a continuous stroke. The pen lifts after the s and returns to dot the i. The printed signature rule stays in place. The name and [two seals](pen/seals.py) are fictional. 七號產線 identifies LINE-07 and 莫里斯印 identifies the signer. This visual detail makes no claim about required company formalities.

**Watch the checks with the sound off.** At 14.23 seconds a cross marks the gap between B and C. At 36.83 seconds a [green pulse](alarm.py) travels out from the partner’s check when the buyer accepts C. At 46.83 seconds only the water test row lights up. The [date scale](deadline.py) holds the test at 4 February so the change in deadline is visible. Buyer consent stands throughout that second review.

**Twin Pinions.** After the buyer accepts revision C, the two rejected plates turn edge-on. A [pair of brass pinions](restore_scene/pinions.hpp) draws them inward on opposed racks. The wheels follow the partner row as it rolls away. The movement illustrates eligibility in the modeled case. The budget stays with the human decision maker. The [camera comparison](pinions.json) records the match to the selected movement before titles and dialogue.

**Follow the lift.** The partner strip rolls up over the top rail. The guides stay visible as the next panel rises from below. Two pistons drive the dated records up to the upper rail. A [spring and damper](restore_scene/riser.hpp) let the loaded board settle while the camera holds. The two halves of the deadline ruler share a nine-pixel stroke on both visits. [Decoded measurements](motion.json) track the moving edge of the water key, every day marker, both strokes and the two [rubber stamps](sound/stamp.py) in the final soundtracks. Recheck with `python3 inspect_motion.py /tmp/line07-signed/output`.

**With sound on**, a falling pair of tones at the mismatch returns in reverse order when consent arrives. Listen for a quieter echo as the deadline is confirmed. See [the score and mix](sound/SCORE.md) for the continuous 11–13 second transition, dialogue sidechain and signature effects.

[English voice](en.flac) · [國語旁白](cmn.flac) · [Music](sound/music.flac) · [Effects](sound/foley.flac) · [English mix](sound/en.json) · [國語混音](sound/cmn.json)

Use Linux with Bash, GCC 14 and OpenMP, Python 3.13, NumPy, SciPy, Pillow, FFmpeg and ffprobe 7.1 with x264, libass and WebP, and the Noto core and CJK fonts. See the [reference build](../before/README.md#edit-and-reproduce). Allow several GB of working space. From this folder in the repository or the extracted production ZIP, run the following with a fresh destination. Optionally pass an original full-resolution negative directory as the second argument.

~~~sh
bash render.sh /tmp/line07-signed
python3 preview.py /tmp/line07-signed/output /tmp/line07-github
~~~

Both orientations and languages use **Follow the signal**. The renderer builds a full-view intermediate, then [splices](alternate.py) the selected factory and XBRL shots from 19.000 to 31.500 seconds. The [comparison check](compare.py) checks all 1,407 surrounding video packets per film and the two soundtracks. The [full-view receipt](full-view.json) preserves the earlier composition. Run `python3 compare.py` to check that receipt against the [selected B before the lift](selected-b.json). The full rebuild compares a new pair with the same updated soundtrack.

For the earlier lift and seals pass [polish.py](polish.py) also accepts the earlier selected B movies, a directory of new WATER, GATE and REOPEN negatives, a directory with both rebuilt WAV mixes and a fresh destination, in that order. It checks the incoming SHA-256 and every assembled H.264 packet. Only frames 492–569 and 945–1443 are re-encoded. Each movie retains its other 1,205 original video packets, including the signature. The effects stem adds two seal impressions. The two performances, music and subtitle clocks stay in place.

The [earlier shuttered](with-shutters.json) and [open-rail](open-rail.json) receipts preserve the two preceding edits. The [Twin Pinions edit](open_rail.py) accepts the exact open-rail films as its input. Supply the new GATE and unchanged REOPEN negatives in the same folder, with the two orientations numbered 0 and 1. The quick camera command `bash restore_scene/render.sh /tmp/line07-gate 1080 GATE` generates just the two new GATE negatives. Run `python3 open_rail.py PRIOR NEGATIVES WORK` with a fresh work folder. The output goes to `WORK/release`. The edit copies each AAC stream and joins at the first independent frame after GATE, retaining 1,532 or 1,533 surrounding H.264 packets. The standard full build above also contains the selected motion.

[Release hashes](dist.json) and [decoder measurements](decoded.json) identify the ten finished exports and six subtitle files. Encoding can vary by platform. The [preview manifest](previews.json) ties the four archived silent previews to their captioned releases. Open the player for sound, controls and selectable subtitles.

Stock Kokoro voices use [am_michael](../before/records/RIGHTS.md) and [zf_019](https://huggingface.co/onnx-community/Kokoro-82M-v1.1-zh-ONNX/blob/6cc0f0d2ebe369a68b0df87c2b65c1af8c0ac3e3/voices/zf_019.bin). No voice cloning or model weights are included. [English takes](read_en.py) and [placement](place_en.py) use the same v1 model files as the original. [Mandarin takes](read_cmn.py) use the [timed phonemes](read.json) and [pinned model](../mandarin/README.md#narration-sources) with the new female preset. A fresh synthesis can vary at the sample level. The production build uses the retained voice stem to preserve the performance. Rights and attribution for the fonts, terrain, prior effects and source material follow the original records. No general project license is granted by the film package.

## Rebuild the base film package

For the responsive release use [the distribution instructions](#reproduce-the-distribution). To rebuild its base from [the exact film source](https://github.com/andydrewie/world-standards-engine/tree/eb497a27b4edc0108349d9a050f9534b6ab40fb4), check out that commit and provide the Pages tree at [4905f3f8](https://github.com/andydrewie/world-standards-engine/tree/4905f3f871513f091c53ccf5a96badf6bf586e03), the verified releases and a new output path. Use Python 3.12 with the project dependencies, Playwright and H.264-capable Chromium. The [brief builder](paper/build.py) also uses Chromium.

~~~sh
python media/sign/stage.py /path/to/previous-pages /path/to/releases /tmp/line07-site "$(git rev-parse HEAD)"
python media/sign/playback.py /tmp/line07-site
python media/sign/home_test.py /tmp/line07-site
~~~

The [site manifest](https://andydrewie.github.io/world-standards-engine/site-manifest.json) maps deployed bytes to source. The [player manifest](https://andydrewie.github.io/world-standards-engine/before/release.json) lists delivery files. Browser and media checks are machine tests. Human audience and physical device tests remain unmeasured.

[Earlier English cut](../before/README.md) · [前一版國語配音](../mandarin/README.md) · [One Change](https://andydrewie.github.io/world-standards-engine/film/)

[l]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/landscape.mp4
[le]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/landscape-en.mp4
[lz]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/landscape-zh-Hant.mp4
[lc]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/landscape-cmn.mp4
[lt]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/landscape-cmn-zh-Hant.mp4
[p]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/portrait.mp4
[pe]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/portrait-en.mp4
[pz]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/portrait-zh-Hant.mp4
[pc]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/portrait-cmn.mp4
[pt]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/portrait-cmn-zh-Hant.mp4

## GitHub playback

A GitHub branch test stripped the inline video element. [Lean U.S. Law](https://github.com/lexifina/lean-us-law/blob/07d1dc154aefdea4e156a0fdb794ed8ac71d43cc/README.md#L122-L124) uses a linked poster. Here the poster and the [player](https://andydrewie.github.io/world-standards-engine/before/twin-pinions.html) share a media query. An upright touch phone up to 560 CSS pixels wide gets the vertical film. A rotated phone or a desktop gets landscape. A manual choice takes priority. Browser autoplay policy may require a tap.

The four captioned shares and six other exports come from [Twin Pinions at `2f3acec92609`](https://github.com/andydrewie/world-standards-engine/tree/2f3acec92609f35d71dc8c80beb7361215cf70f0/before). [The public site](https://github.com/andydrewie/world-standards-engine/tree/c252f1b5c9cba60a3ad8fce6f6ebb291e9d818db) uses that immutable media commit. Its [manifest](https://andydrewie.github.io/world-standards-engine/site-manifest.json) identifies the media and the underlying production source separately. All ten videos and six subtitle files matched [the original export digests](dist.json) on both distribution and Pages on 14 December 2026. The [mobile and desktop checks](verify_playback.py) exercise playback, language, rotation, the lift and the signature.

Two earlier Pages deployments timed out. The old links could return an older cut or an empty response. Treat a wrong digest as a failed release even when playback starts. The dedicated player accepts a recovery copy only after checking the complete digest.

### Reproduce the distribution

Use a clean, unmodified checkout of the distribution as input. The following checks download the public assets twice. Browser verification requires Playwright and Chromium.

~~~sh
git fetch --depth=1 origin 2f3acec92609f35d71dc8c80beb7361215cf70f0
git worktree add --detach ../wse-film-input 2f3acec92609f35d71dc8c80beb7361215cf70f0
./scripts/review --diligence acquisition --cutoff 2026-12-15 > /dev/null
.venv/bin/python -m wse.atlas_docs --check
.venv/bin/python media/sign/stage_playback.py ../wse-film-input ../wse-playback --reader
python media/sign/check_readmes.py
python media/sign/distribution.py
python media/sign/distribution.py --pages
python media/sign/verify_playback.py --shots /tmp/wse-film-check
~~~

The [current reader](../../runs/route/field.md) adds the [meeting cutoff](../../docs/RECEIPT.md) and [community shortlist](../../docs/COMMUNITY.md). Its publishing build has artifact ID `1951731f0f2187bff549c79fc4bddf6d289a1888acecfcd881b899fa04d6c6e0`. The player links to the decision questions and identifies the scope of the budget signature. All ten films and their caption files retain their existing hashes.

The [dated evidence reader](../../docs/MATCH.md) and [purchasing rehearsal](../../docs/TRIAL.md) use artifact ID `495839eafb54d16000629ef700f1441015afcac98835c240af0e0953a1ab3705` on the publishing build. They share the existing ten exports. The [verification record](../../runs/route/scope.md) distinguishes the new decisions from the film.

The [preceding reader](https://github.com/andydrewie/world-standards-engine/tree/dc6409793e6d41fbe50af199d0b6dcf75935a265) with the [supplier advance](https://andydrewie.github.io/world-standards-engine/advance/) and [production line](https://andydrewie.github.io/world-standards-engine/capacity/) has artifact ID `744be8dd26e7cda59d2fdce3a97024cad2f8f780a31b053fcc2ca4dacf6232b5` on the publishing build. It adds a dated order trace. The distribution and all ten film exports are unchanged. New builds can differ in local executable hashes.

The [preceding bilingual reader](https://github.com/andydrewie/world-standards-engine/tree/8960b64c3555fcf9d41c240b8850bb5d73c53a10) with the decision diagrams (artifact `07ad2a3f0b4d38a7596aa713b0a08c0ec99bbf41b31edf383ff717762cc9a14c`) keeps a shared link in sync with the selected buyer reply. The [preceding 26-task reader](https://github.com/andydrewie/world-standards-engine/tree/f44c1848968ce426d1d0f15287040145a4507a88) (artifact `bfd722b0ee99e613048053ed8644238f8c0df6b1e9283cf3a927b7bafcd4de23`) includes two [precomputed diligence examples](../../docs/DILIGENCE.md). The command above prepares both Lean programs and the Python environment. The [24-task edition](https://github.com/andydrewie/world-standards-engine/tree/699ed48a3f924e506f2998dcf1f179afa66b33a0) with the supplier advance example has artifact ID `573bbd26fc05e57a7ecf3518830fd94135ad010c027057018b5e480628f7e479`. Reproduce the 20-task edition (`5606796b76757c96dda48abd97491bd4899844fb6be534733c8ced2e0bee8297`) at [4e0f7fc](https://github.com/andydrewie/world-standards-engine/tree/4e0f7fc7f5116b0b45dda2fb2411e75e0f3b8646). Reproduce the preceding seven-task edition (`333b74db098d5cf5fa7ae29f23e6ef0b33b980c3d892e127f61dadcf41ff05c4`) at [43ad08a](https://github.com/andydrewie/world-standards-engine/tree/43ad08aaff62b05436c45309ff3f6a84b4077f91). For the earlier order reader (`18009cd56ffcaf6a0fb17962e4fb11097c84bd677c42c93c624412b4c7b795c9`), use the same command at [bc3ed85](https://github.com/andydrewie/world-standards-engine/tree/bc3ed852d1d78cd5eb1f57b0f07cea31a2682fd3). The `orderReader` section of `site-manifest.json` identifies the reader component and current offline file. Earlier source references and `standaloneSha256` describe the preserved base snapshot. The historical film-only build used the original staging script without `--reader` for the previous site (`081e033f21c0dbf211faf9de7900c7bb4761da7b8e0a737be63b06b275a92467`). Both serve the same films. For the underlying render, see [Make the film](#make-the-film).
