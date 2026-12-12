# Scope 1 evidence review · release record

[Start locally](../../docs/SCOPE.md) · [Download the prepared reader](review.zip?raw=true) · [PR #8 and final checks](https://github.com/andydrewie/world-standards-engine/pull/8) · [Frozen checks](../../research/scope/acceptance.md) · [Release manifest](manifest.json) · [File inventory](site-manifest.json)

**12 December 2026 UTC.** Review candidate for a reporting preparer. No company participated. The reviewer receives an evidence comparison, assumptions, source references and outstanding actions. Human reviewers must decide whether the proposed use is appropriate. No operational approval, regulatory eligibility, standards certification or savings are established.

## Development and evaluation

[GPT-6.3 Astra in Codex](../../STATUS.md#development-credit) is the project owner's development credit. The [original manifest](https://github.com/andydrewie/world-standards-engine/blob/d1bb507f992ac262c3a0ca8520eae54f2d96880b/runs/scope/manifest.json) records the GPT-6 family. The updated landing pages describe the broader project. The screenshots below preserve the first review candidate. No rule, assessment, proof, run identity or deployment artifact changed with the editorial update.

## A fresh request and one revision

A fictional preparer imported [one WSE fact](../../adapters/scope_xbrl/example.json), read a [one-page training PDF](sample/training.pdf), confirmed twelve readings and explained the registry and line-list mappings. Example Components Ltd, East site • line 4, 2025, 342.500 tCO₂e and reasonable assurance matched. The opinion supplied no right of reliance for Finance. Obtain the engagement terms before use.

Withdrawal at the same simulated 1 April 2026 cutoff removed all eleven comparisons from active support. The earlier version still replays. These are user-entered simulation dates. The exercise ran on the release assessment date.

| Version | Readable brief | Replay | Validated WSE projection |
| --- | --- | --- | --- |
| 1 · technical match, reliance unresolved | [English](sample/training-1-en.txt) · [繁體中文](sample/training-1-zh-Hant.txt) | [JSON](sample/training-1.json) | [ZIP](sample/training-1.zip) |
| 2 · withdrawn | [English](sample/training-2-en.txt) · [繁體中文](sample/training-2-zh-Hant.txt) | [History](sample/training-2.json) | [ZIP](sample/training-2.zip) |

[GitHub](images/github-en.png) · [中文首頁](images/github-zh.png) · [Local desktop](images/fresh-en-1440.png) · [手機逐欄審查](images/passage-zh-390.png) · [手機結果](images/fresh-zh-390.png) · [Correction with explanation](images/change-en-1440.png) · [Prepared reader](images/prepared-en-1440.png) · [手機範例](images/prepared-zh-390.png)

## What was observed

| Gate | Result and scope |
| --- | --- |
| 1 · First impression | The actual GitHub articles loaded both figure sizes at 320, 390, 890, 1280 and 1440 px. Both led with the same claim, additional-site mismatch and correction as the prepared reader. The [generator](../../docs/media/scope/render.py) verified the illustrations. No comprehension study with people. |
| 2 · Neutral intake | Empty browser storage produced a blank entity, dates, population and evidence. The fictional factory used the same policy as all public examples without company branches. Production eligibility stayed fixed. |
| 3 · Grounding | [PDF and text controls](../../tests/scope/test_source.py) passed. Accepted values bind to proposal, passage and source. Corrections require reasons. Replacement requires review. Unsupported input, hashes, explicit withdrawal, aliases and absent originals have distinct handling. [Limits](../../research/scope/extraction.md). |
| 4 · Positive and adverse | TSMC’s own FY2025 Annex A aggregate matched its direct opinion, with unresolved reliance. Report assurance excluded verification. UMC’s GHG Protocol did not meet the requested criteria. Missing fields, unknown readings, contradictions, restrictions and complementary gaps remained distinct. [Cases](../../tests/scope/test_review.py). |
| 5 · Held-out transfer | [Independent machine adjudication](../../research/scope/transfer/README.md) and [rerun](transfer.json) agreed. Apple’s FY2024 55,200 tCO₂e opinion had nine matches, a GHG Protocol inventory mismatch and unknown ISO procedure edition. Unaffiliated customer use was restricted. The 126-page file exceeded intake limits. The same original’s two opinion pages passed through the excerpt path. Twelve manual fields and one unresolved proposal. Reserve unused. No general layout automation established. |
| 6 · Changes | A population correction affected one comparison. Period, later availability, same-day competitors, corrections and withdrawal have separate controls. Reopening executes each saved version. [Application and proof boundary](../../ARCHITECTURE.md#scope-1-evidence-review). |
| 7 · Persistence | Tested save, refresh, tab close, reopen, completion, export, erasure, tamper rejection and reimport. Restore a trusted export after corruption. Browser storage is unencrypted and can be lost. |
| 8 · Exchange | [Arelle controls](../../tests/scope/test_xbrl.py) checked input changes, dates, population, entity, units, amount, precision, duplicates, nil and unsupported context. Browser, brief, CLI and JSON agreed with the validated projection. No issuer filing is implied by a WSE transformation. |
| 9 · Interaction | Chromium 156 at 1440 and 390 px in both languages completed the whole fresh journey. Also tested 320 px Chinese prepared mode, keyboard, focus, reduced motion, long references, loading, scan recovery and stale downloads. Emulation does not establish hardware Safari behavior. Local managed Chromium blocked file navigation. The extracted offline page passed in an isolated origin. CI requires direct file navigation. |
| 10 · Effort | [Worksheet, cited model and WSE](../../research/scope/effort/README.md) each found 5/5 warnings and both changed outcomes. WSE proposed 15 fields, with 14 accepted, one corrected and four additional manual entries. No measured time, efficiency or adoption advantage. |
| 11 · Regressions | Full local script passed, including four Lean checks, WSE-027’s 24 frozen cases, 800/800 Taiwan 20 decisions and 240/240 expected rejections, 38 historical snapshots and 30 focused review tests. The separately retained proof, benchmark and WSE-027 baseline tree matched. [Failed experiments and repairs](../../research/scope/corrections.md) · [Prior workflow audit](../../docs/review-legacy.md). |
| 12 · Release | Both renderings, source pointers, local launcher, reviewed browser paths, mounted compatibility routes and checksummed deployment assembly verified. [Live head checks](https://github.com/andydrewie/world-standards-engine/pull/8/checks) are recorded in the PR to avoid a self-referential SHA. The candidate is separate from default-branch and Pages publication. |

### Processor and proof limits

Local verification used the authorized original Form 20-F cache. Separately Arelle validated the [four cached Taiwan originals](filings.txt) covering 18,927 facts. Ordinary CI uses retained issuer extracts, provisions the issued taxonomy, exercises Arelle on WSE reports and tests the retained mappings. A passing CI check does not acquire every issuer original. Authorized TSMC and UMC native opinions were separately replayed. The public reader uses WSE summaries. Publisher originals and held-out text are absent.

[Lean’s statements](../../engine/Wse/Targets.lean) concern the executed rule expressions. No proof was added or changed. The translation of human readings, chronology, arithmetic, extraction, identity links, reliance status and version history depend on application checks. A complete replacement of a trusted origin or all stored records requires independent verification. A reviewer must still match aliases with different references and different text. A build digest identifies a binary, without certifying a person or source.

## Rebuild the exact static candidate

[Implementation a80977d](https://github.com/andydrewie/world-standards-engine/tree/a80977d684595cf53c43bf5048ec7cab6fa2ae31) supplied the runtime, policy and generated UI. Later receipts, screenshots, history checks and this account identify that build. The historical README screen captures show the opening at [14a84c0](https://github.com/andydrewie/world-standards-engine/tree/14a84c0b62dc1556585ef933d8c0d40c8e1a47d1). The local integration run spanned edits. Its final combined build reproduced the reviewed site and archive from regenerated portfolio data in the same environment. Elapsed 12m20s, user CPU 10m28s, system CPU 2m01s. The separate clean GitHub runs test the final tree.

Use the PR checkout after [setup](../../docs/REPOSITORY_SETUP.md#processor-and-test-modes). The earlier, publicly indexed portfolio also produced identical bytes. A different platform or toolchain can change recorded build identities. Retain the original receipt and compare the findings.

~~~sh
. .venv/bin/activate
d=$(mktemp -d)
python -m operations.portfolio_site --output "$d/portfolio"
python -m operations.review_site --output "$d/site" --portfolio "$d/portfolio" --revision a80977d684595cf53c43bf5048ec7cab6fa2ae31
python -m runs.scope.check --site "$d/site"
python -m apps.scope.portable --site "$d/site" --output "$d/review.zip"
cmp runs/scope/review.zip "$d/review.zip"
python -m operations.review_archive --site "$d/site" --output "$d/site.zip"
~~~

Site ID `b1be3b1d46db74f9e672b14a4d4cda71c539968f81eb11652c1090a6d6820540` covers 197 payloads. Deployment ZIP SHA-256 `060755e8850b1401beaafd92e2151c0390cc4da33e731258079374d4908ee5dc` includes the inventory. The [portable reader](review.zip?raw=true) is a smaller, standalone version of the same prepared case.

**Publication remains a separate decision.** At inspection, [main](https://github.com/andydrewie/world-standards-engine/tree/240cd51b70cf3981affcafab408d5216684d5550) and [Pages](https://github.com/andydrewie/world-standards-engine/tree/65d1ba505aab447223157bf7621be2f8b6b67aa0) still served the earlier release. A maintainer can review the PR and authorize merge and deployment of the static contents separately. After publication compare the served inventory and routes to this candidate. Keep all loopback services private. Source rights, professional review, legal suitability, an authorized real case and a team returning for another are external dependencies. [T4](../../cases/taiwan/law/edition-verification-requirements.json) remains partial and does not gate this comparison.
