# One Change · production checks

**The buyer’s approval is still attached to A1.** The viewer should be able to identify that issue by second 18. The next decision is whether to keep the approved configuration or pursue a proposed change. There is no vote, consent request sent, release of production or other business authorization in this film.

## Evidence

On 13 December 2026 UTC we reopened the public decision brief after the [product release](https://github.com/andydrewie/world-standards-engine/pull/10). The [receipt](../captures/receipt.json) pins the browser, screen regions, language, branch, response digest and product source `4bf05a06ff82df5204fcf3781b820f62c4074ca1`. All 16 screenshots came from that publication. We compared each with native evaluation before cropping. Desktop and portrait use different crops. The comparison cards and gold emphasis are explanatory graphics.

| Simulated evidence through | Native packet | Supported | Decision |
| --- | --- | --- | --- |
| Jan 4, 2027 | [Original A1](../captures/base.json) | 12/12 | Yes to human review |
| Jan 12 | [Change then A2 tests](../captures/tested.json) | 15/16 | Open. Prior consent covers another configuration. Keep A1 and seek consent for A2. |
| Jan 13 | [Possible refusal](../captures/refused.json) | 15/16 | No. Hold the proposed change. |
| Jan 13 | [Possible matching consent](../captures/written.json) | 16/16 | Yes to human review. An authorized person still decides. |

Both Jan 13 histories share the Jan 12 parent. The Jan 4 and Jan 12 comparison follows the actual history including the intervening proposed change. The `pack` check remains supported. Reusing the evidence for the US retail fiber calculation does not satisfy buyer consent. The [native regression](https://github.com/andydrewie/world-standards-engine/blob/main/media/tests/replay.py) compares original packets and new evaluation with those captures. Execution and publication remain false in all four records.

## What changed in editing

- Three distinct nine-second openings, a 60-second rough cut, a separate machine continuity check and composition review preceded the full renders. [Direction](../edit/DIRECTION.md) explains the choice. Both replies stay in view together. The refusal and the consent are never shown as consecutive record changes.
- The first narration softened the “A” into an article. We listened to alternative takes, specified the sound of the letter for the account lead's line, and rechecked the full mix without pictures. The selected reading retains the same words. The sample-aligned stems are the authority for sound. [Cue times](../audio/takes.json) are sample bounds, distinct from subtitle display windows.
- A separate machine reviewer got only the English-captioned horizontal film, with no brief or source. On a silent chronological pass of 30 frames spaced two seconds apart it identified the mismatch within 18 seconds, WSE’s comparison, the account lead, both replies and the human decision. It found the full interface small at 864 pixels and asked what “fiber calculation” measured and whether dated meant outdated. The existing close-up carries the decisive reason at readable size. The final edit labels the simulated cutoff at 21 seconds and names the box fiber share by weight and adhesive exclusion at 48 seconds. The first impression was on the prior cut. No human comprehension test or customer study was conducted.
- We selected frame 498 of the physical comparison for both posters after reviewing the two assembled edits. The original comparison uses distinct physical cameras, not a cropped horizontal frame. [Landscape](../posters/landscape.jpg) and [portrait](../posters/portrait.jpg) both give the requested action.
- The first motion scan rejected an intentionally still reading interval. A repeat scan of that horizontal cut showed 12 low-motion intervals in the evidence cards and no consecutive identical decoded proxy frames. Keep the same FFmpeg detector at −58 dB for 1.2 seconds and retain all flags. The final check also compares frame checksums separately, rejects any flag outside an editorial reading hold, and rejects a frozen sequence of 36 or more identical frames. The first encoder set the BT.709 matrix but omitted transfer and primary metadata. The [lossless metadata pass](../edit/color.py) writes both to SPS and MP4 before verification.

## Verification scope

The two 3D scenes were rendered sequentially on CPU. The island renders took about 20 and 18 seconds. The two 390-frame carton renders took 297 and 302 seconds with four geometry samples per pixel. The final edit reused these images and the original score. [Coast](coast-landscape.mkv.json) and [carton](box-landscape.json) receipts record the source and intermediate digests. Large intermediate renders are excluded. Single-frame proofs and provisional audio never substitute for playback.

Machine inspection used Chromium 156 at 1×, once for each revised master. The [local playback record](playback.json) shows the active language, 21 cue changes per screening, elapsed time, browser frame callbacks and dropped frames. English desktop and Traditional Chinese phone-size playback completed in about 60.04 and 60.05 seconds. Amid concurrent encoding Chromium reported 8 and 2 dropped display frames respectively. These are display statistics. The stream checks count all decoded frames. Normal-speed automated playback was muted, with visual readback of selected frames and separate listening to the entire audio track. The final text files omit a trailing blank line. Cue times and words are identical.

The independent machine continuity reviewer checked the revised files against the native records, including the cutoff, unchanged packaging scope, both replies, the dated comparison and permission boundary. The two reviews address different questions. Neither establishes comprehension for real users. Mobile checks use a phone-sized browser viewport. Physical iPhone, Safari and practitioner testing remain unobserved.

See the [render receipt](render.json) for all six distributions, audio identity, per-file digest, frame count, levels, motion flags and shot map, and the [project release log](https://github.com/andydrewie/world-standards-engine/blob/main/research/review-release/README.md) for deployed-player checks. The early low-motion and color-tag experiments remain documented above. Final checks operate on the tagged delivery files.
