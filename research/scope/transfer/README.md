# Can the verified amount be used for this request?

**No, under this review policy.** Apex reported reasonable assurance over Apple Inc.’s direct Scope 1 assertion of **55,200 tCO₂e** for 1 October 2023 through 30 September 2024. The [statement in Appendix C](https://www.apple.com/environment/pdf/Apple_Environmental_Progress_Report_2025.pdf#page=104) uses WRI/WBCSD GHG Protocol inventory criteria. The request specifies ISO 14064-1:2018. The amount, period and population can agree while this material difference remains.

The statement references principles of ISO 14064-3 without establishing the 2019 edition. The procedure stays **unresolved**. The reviewed terms limit the benefit to Apple. The proposed unaffiliated customer’s reliance is **restricted**. Ask the inventory owner for evidence under the requested inventory basis, the verifier for the procedure and edition, and the rights holder for separate reliance terms. A new document needs its own review.

**繁體中文**　本次比對以查證聲明本身的範疇一數量、期間與母體為限。55,200 公噸 CO₂e 及合理確信程度吻合，但盤查依據為 GHG Protocol，與請求的 ISO 14064-1:2018 不符。ISO 14064-3 的適用版本待查。聲明限制獨立客戶信賴使用，應另向權利人確認。這是獨立機器審閱，未經執業人員核准。

## What was held out

An independent machine reviewer selected the primary and reserve in order before acquisition, then adjudicated both against the same fixed request before seeing the evaluator. The [published adjudication](adjudication.json) contains the exact sealed bytes. Its SHA-256 is `1057cdef65288e29348ced6153d2d523297fb6b29d81d408f24d6ea15839fefd`, committed in [the original acceptance record](https://github.com/andydrewie/world-standards-engine/blob/ac85d44f70e8a4b3281b51f0c72ef8acab4ad653/research/scope/acceptance.md). The embedded selection note has a separate digest. The reviewer exercised [the frozen core](https://github.com/andydrewie/world-standards-engine/tree/b03be91c130a501e0001fb22f36bb313fb81a2a8) in a detached checkout before revealing the result. The commitment makes edits detectable. Custody relied on workstream separation within a shared environment.

The target is the opinion’s **own** Scope 1 assertion for its stated worldwide occupied properties. It makes no claim of correspondence with a broader site list. The request for reasonable direct verification under both specified ISO editions was fixed independently. Unaffiliated customer reliance is a hypothetical use. External reviews, organizational authorization, legal suitability, authenticity and actual emissions accuracy remain outside this result.

- The [Apple index](https://www.apple.com/environment/reports/) links the 2025 progress report. The report contains all six Apex statement panels on physical pages 104–105. The dated attestation is 18 March 2025. Evidence availability was established conservatively by public retrieval on 12 December 2026 UTC, the cutoff. No earlier online date is inferred.
- The [reserve](https://sustainability.google/reports/google-2025-environmental-report/) contains an Alphabet Inc. schedule and review despite the Google title. The sealed order retains the initial label and the adjudication records the correction to the engagement principal. Both originals were accessible, so the reserve was never scored. No replacement occurred.

## Attempts and manual work

| Step | Observation |
| --- | --- |
| Original document | The first direct intake rejected the intact 126-page, 22,928,608-byte PDF with exit 2. The PDF limits are 64 pages and 12 MiB. |
| Recovery on that same original | The documented text-excerpt path accepted the two complete pages. The native file, layout text, supplied excerpt and WSE text array have separate hashes. |
| Proposals | One proposal across 13 fields. An ISAE reference captured only part of the procedure discussion. The reviewer left the procedure unresolved after checking the entire panel. |
| Manual mapping | Twelve fields needed manual entries and passage citations. This includes identity, population and terms mappings. No suggested value was accepted unchanged. The process provided little transcription assistance on this layout. Human time was unmeasured. |
| First and only scored primary | Nine matching facets, one inventory mismatch, one unresolved procedure. The shared Lean evaluator returned six satisfied findings and one blocked criteria finding. The Python review bridge evaluated the separate use restriction. |
| Reproduction | Original digest, cited lines, locked proposals, reopening, source verification, both briefs, packet and Arelle 2.48.1 exchange passed. The projection had eight facts. Reimporting its single-assertion file and evaluating again preserved the candidate’s findings. |

The [mapping](mapping.json) is a reviewed data record. Its values are separate from the [answer key](adjudication.json). The source text is omitted. In the layout extraction, line numbers start at one with blank lines retained. Physical page 104 maps to excerpt lines 1–128 and page 105 to 129–221. Check the middle panel on 104 for the Scope 1 row (lines 89–93) and reasonable assurance list (12–25). Adjacent columns contain other quantities. The left panel identifies the client, procedures and testing. The right panel on 105 provides the affirmative conclusion, date and restrictions. Both rendered pages were visually checked.

The reviewer linked the principal named in the statement, on Apple’s own reporting channel, to the [SEC submissions record](https://data.sec.gov/submissions/CIK0000320193.json) using its name and CIK fields. That external mapping is a reviewed interpretation. The CIK is absent from the statement. SEC metadata can change and replay preserves the mapping rather than fetching a new register.

## Reproduce locally

Use the project’s Python environment, pinned packages, built Lean evaluator and Poppler `pdftotext` 25.03.0. Obtain the permitted original through the publisher. Keep the PDF outside the checkout. From the repository root run

~~~sh
python research/scope/transfer/replay.py /path/to/Apple_Environmental_Progress_Report_2025.pdf
~~~

The [script](replay.py) checks the original and complete Poppler output against the sealed hashes before joining only pages 104–105 without form feeds. The CLI verifies the excerpt. It cannot reconstruct the absent original from a packet. A wrong input was rejected before extraction. Changed public files or layout output require a version review. Do not change the pins to pass.

The [first-run receipt](receipt.json) includes the actual compiled evaluator and Lean input hashes, findings, processor receipts and hashes of local-only outputs. A diagnostic printer initially used a missing field name after scoring. Inspecting the retained packet by `ruleId` recovered the same findings without a new evaluation. The script compares semantic results, reports exact revision and output identity separately, and discards temporary working files. Different binaries can change revision hashes. The WSE exchange is a transformation of the reviewed request. It carries no issuer filing status.

Public materials contain factual mappings, original research interpretations and locators only. Originals, passages, unabridged briefs and native packets remain local. Publisher and verifier rights remain with their respective owners. No company participation or practitioner approval is claimed.
