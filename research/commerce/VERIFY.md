# Reproduce the Phase II commerce study

[English guide](../../docs/COMMERCE.md) · [繁體中文操作](../../docs/COMMERCE.zh-Hant.md) · [Acceptance agreement](record/acceptance.md) · [Executive assessment](ASSESSMENT.md) · [Research library](README.md)

**Use a local checkout with all Phase II history.** All commands below run locally. None publishes, sends a transaction or fetches a decision. Use trusted synthetic files. A reproducible failed test is still a failed test. The runner reports those explicitly. It will never mark a decision system ready for use.

## 1 · Identify the release

Clone the complete history of `main`. The website and its media live on a separate branch. Several experiments read earlier revisions directly with Git. A ZIP snapshot or a shallow clone can omit those revisions. The [institutional audit](record/baseline.md) identifies the starting application and Pages revisions.

~~~sh
git clone --single-branch --branch main --no-tags \
  https://github.com/andydrewie/world-standards-engine.git wse-review
cd wse-review
study=d942d9a3c28512005500fd1f342e9b18111c1fe3
git merge-base --is-ancestor 3370492ac3ec1ea408214b467b5d4751bc7934c0 "$study"
git merge-base --is-ancestor "$study" HEAD
git rev-parse "$study^{tree}"
git status --short --branch
~~~

The 17 December study ends at `d942d9a`. Its tree is `3751ef98665131fe320a0d0b7b8aaa5817860c85`. To replay precisely that edition, run `git switch --detach "$study"` in the fresh clone before building. Otherwise stay on the current branch. The [recount](record/recount.py) needs a clean tracked tree and checks the inherited files against the original base. Both revisions contain the research code, synthetic transactions and saved findings.

Older reports refer to a private delivery and use `/workspace/commerce` for the repository root. Substitute the path printed by `git rev-parse --show-toplevel`. The original archive, local logs and licensed source caches are separate from this repository. This guide explains which checks require additional files.

## 2 · Choose a level

| Question | Minimum route |
| --- | --- |
| Can a reader inspect the examples without a development environment? | Compare the [original request](../../cases/commerce/export.json) with the [saved findings](../../cases/commerce/evidence/change.json) and [illustrations](../../docs/atlas/commerce/README.md). |
| Can a different implementation read the structured records? | Node 24 and [the conformance example](../../docs/COMMERCE-PROTOCOL.md). Run `node research/commerce/consumer/tests.mjs`. This tests the reader, not the truth of a record. |
| Does changing the evidence change the action? | Python 3.12, jsonschema 4.26.0, referencing 0.37.0, the specified Lean toolchain and the small run below. |
| Does the research reproduce? | Use the review environment, historical Git objects, [test plan](../../scripts/verify-commerce) and the default groups. |
| Can I check the browser, diagrams and earlier workflows? | Add graphics, Chromium and the inherited suites. For media and the complete staged website, also supply the exact local Pages tree. |
| Do the source references match the original material? | Check each publisher file independently. Cached-body checks and source re-acquisition are separate from offline reconstruction. See section 6. |

The original review used Linux x86-64, CPython 3.12.14, Lean 4.24.0, Node 24.22.3 and Chromium 156.0.8078.79. [Direct Python dependencies](requirements-review.txt) include the [project requirements](../../requirements.txt). The review ran the optional modules in a second environment with lxml 6.1.1, the inherited Arelle checks under lxml 6.2.1. A local installation using the project-compatible versions is sufficient for the ordinary workflow. Dependency versions alone cannot guarantee identical OCR, browser fonts, file metadata or runtime. The reference proof is tied to its Lean toolchain.

Prepare tools in advance. If installing, use a separate virtual environment and approved sources. The review itself needs no remote service.

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r research/commerce/requirements-review.txt
python -m pip check
lean --version
lake build wse-commerce Wse.CommerceProofs
python -m research.commerce.record.recount --git
python -m research.commerce.record.walkthrough --check
~~~

For full verification put `python`, `python3`, `node`, `git`, `bash`, `openssl`, `lake` and the native tools on PATH. Use a normal interpreter, with optimization disabled. The proof, signing, OCR, language and browser checks have additional prerequisites.

* [Lean sources](../../engine/Wse/Commerce.lean) and the [source lock](record/kernel.sha256) are included. Make the toolchain in [lean-toolchain](../../lean-toolchain) available before going offline. The kernel verifies its source manifest. No assurance of a trusted binary or operating system follows from that manifest.
* The controlled [intake experiment](capture/) uses a Linux host, Poppler `pdftotext` and `pdftoppm`, Tesseract 5 with English data, FFmpeg and FFprobe with the filters and codecs in [samples.py](capture/samples.py), including Flite, DejaVu Sans and the local PocketSphinx US English model. The run used FFmpeg 7.1.5 and Tesseract 5.5.0. The tested PocketSphinx 5.0.4 CPython 3.12 x86-64 wheel SHA-256 was `efd1ab4a14560764b4d635f4995994e6d94d6fa70a00f5e38d08418a90ea8547`. The recognition output is an experiment in fallibility. Confirm all source terms.
* For the offline research library use Pandoc 3.1.11.1 with its GFM reader and `--sandbox`, plus lxml. The static text pages have no scripts. Both interactive players use the pinned response archive.
* Install the [Atlas fonts](../../docs/atlas/commerce/EDITING.md), including Noto CJK, Liberation and DejaVu. Use Playwright with an isolated local Chromium and set `WSE_CHROMIUM_BIN` to its path. `MERMAID` is a trusted browser bundle, the tested Mermaid 11.12.2 distribution file with SHA-256 `d0830a6c05546e9edb8fe20a8f545f3e0dc7c4c3134d584bad9c13a99d7a71e0`. It is needed for the editable graph test. The saved images are SVG.
* The [public filing profile](../../adapters/company_ixbrl/) supports reprocessing issuer files and taxonomies from a local cache. Set `WSE_COMPANY_IXBRL_CACHE` only to the independently acquired collection matching its manifest. The inherited test for those originals skips without it. Report that skip as such. Do not redistribute third-party taxonomies.

## 3 · Inspect the most informative decisions

Run at the repository root. Replace `en` with `zh` for the Traditional Chinese terminal. Omit `--brief` to inspect JSON, including the reviewer, dates and evidence.

~~~sh
python -m wse.commerce pair changed-user --brief en
python -m wse.commerce roles minority --brief en
python -m wse.commerce principal beneficiary --brief en
python -m wse.commerce service idle-right --brief en
python -m wse.commerce service permitted --brief en
for case in withdrawn continuing cleared attached; do
  python -m wse.commerce continuation "$case" --brief en
done
python -B research/commerce/continuation/rescore.py
for case in visible removed pending resolved reopened no-access; do
  python -m wse.commerce objection "$case" --brief en
done
python -B research/commerce/objection/study.py --check
python -m wse.commerce sequence gap --brief en
python -m wse.commerce queue shared --brief en
for c in ordinary stress advance cent delay; do
  python -m wse.commerce demo "$c" --brief en
done
for c in partial unconfirmed; do
  python -m wse.commerce borrowing "$c" --brief en
done
for at in 12:01 13:10; do
  python -m wse.commerce wire minute-after --at "$at" --brief en
done
~~~

Look for the following. The revised user reopens 19 findings and retains 17 supported conclusions. A reported owner appears as processor, then separately as beneficiary. No-use evidence misses an unused competing right. One earlier payment changes the maximum unpaid balance by one cent relative to the proposal. Two individually feasible orders exceed one shared limit. The reserve ceiling falls to $35,000. Another recovery day fails a separate condition. The same rejected $900,000 request has two different ranges of alternatives. Knowing the payment deadline does not establish when the funds moved.

For the historical comparison use the four modes on the same day and with the same role. Then change the date and role separately.

~~~sh
for mode in A B C D; do
  python -m wse.commerce history --actor exporter --date 2025-04-09 --mode "$mode" --brief en
done
python -m wse.commerce history --actor exporter --date 2025-04-15 --mode B --brief en
python -m wse.commerce inspection --at 2026-11-16T21:15:11Z --brief en
python -m wse.commerce trial withdrawal --date 2025-06-04 --brief en
python -m wse.commerce option receipt --brief en
~~~

The public record and direct notice serve different actors. In the historical reconstruction we add no undocumented private information. The later trial and price examples are separate invented scenarios.

## 4 · Run the verification plan

Choose a new output path **outside** the repository. Use a separate path for each run. The complete plan and the expected exit for each subprocess are inspectable without executing it.

~~~sh
work=$(mktemp -d)
python scripts/verify-commerce --list --all > "$work/plan.txt"
python scripts/verify-commerce baseline core --out "$work/smoke"
python scripts/verify-commerce --out "$work/research"
python scripts/verify-commerce --all --out "$work/full"
~~~

The default includes the initial build, inherited catalog comparison, unit and correspondence tests, research and financial studies, held-out challenges, historical replays, spreadsheets, signed-message and intake checks, plus regeneration and verification of both saved readers. With `--all` it adds vector proofing, live and saved browser comparisons and the full inherited `scripts/verify`. Include `--site` to exercise the release-specific checks below. GitHub Actions runs the [inherited suite](../../scripts/verify) through `.github/workflows/verify.yml`. Run `scripts/verify-commerce` separately for Phase II.

`receipt.json` records the revision, interpreter, working directories, exact arguments, timings, expected and observed exits, per-check log lengths and digests. A missing executable fails its step. Treat unexpected exits, missing markers, skips and timeouts as distinct outcomes. The runner continues independent groups after an error. Actual wall time and browser screenshots are environment-dependent. Compare substantive outputs, digests where specified and declared denominators. Never add overlapping case counts to estimate independent observations.

For a short recovery test, run `python -B research/commerce/custody/experiment.py --check`. The [16 deliberate interruptions](custody/README.md) and coordinated rollback are checked under `controls`. A reproduced counterexample is a successful test of the stated limitation.

Three **expected negative tests** preserve unresolved objections. Without `--strict` the wrapper succeeds when the failure and identifying output are reproduced and all other checks match. With `--strict` it returns nonzero even if all three failures reproduce exactly. To inspect them directly run the following separately.

~~~sh
python research/commerce/challenge-current/verify.py --live --require-pass
python research/commerce/joins/compare.py --rerun --require-pass
python research/commerce/attribution/compare.py --live --require-pass
~~~

The first retains W03 and W06, which the older rubric counted as eligible. The current engine requests more evidence. The second retains the disagreement about whether a correction can travel in the opposite direction across two files. The third records the [additional hold at E08](attribution/). [Original conclusions](challenge-current/) · [Separate correction dispute](joins/). A failed historical criterion cannot be repaired by rewriting its label.

## 5 · Review the website without deployment

Use a trusted, local copy of GitHub Pages commit `742873c92f72c16935ff8c1ca4f59574d3b219d9`. Its content and film inventory are checked against the baseline. No live publication is part of verification. For an existing local repository containing that commit, extract its contents to an empty directory.

~~~sh
site="$work/base"
mkdir "$site"
git -C "$PAGES_GIT" archive 742873c92f72c16935ff8c1ca4f59574d3b219d9 | tar -x -C "$site"
python scripts/verify-commerce --all --site "$site" --out "$work/complete"
~~~

`PAGES_GIT` must point to that separate local repository. The application bundle does not include the unrelated Pages branch. For the UI alone run `python -m wse.commerce serve --port 8781` and open the printed loopback address. For saved readers use the HTML files in the delivery. [Site staging](../../operations/commerce_site.py) only writes a fresh directory. The seven adjusted entry pages and two new reader pages leave the film bytes unchanged. [Browser procedure](../../tests/commerce/browser.py) · [Staged site](../../tests/commerce/site.py) · [Film checks](../../tests/commerce/film.py).

A [two-edition legal check](legal-review/README.md) reconstructs the prior code from Git and reuses the locked Lean primitives only after checking their hashes. It compares both current and historic role responses to their own recordings. Running only the old comparison against the latest code reports a fingerprint change, as it should.

## 6 · Audit originals separately

[Compare every source behind the relationship map](record/public-receipts.md) · [繁體中文說明](record/public-receipts.zh-Hant.md). The baseline checks the index. To compare all 232 actual copies, use `python -m research.commerce.record.receipts --public-files "$public_source_dir"` with one or more dedicated public-only directories. A missing original fails this optional comparison.

The source registries preserve publisher, scope, identifiers, dates, locators and hashes where available. They do not grant redistribution rights. Check access terms before acquiring any third-party record. When a live publisher has replaced the file, record that separately and compare with the named historical object. Never silently update a hash.

| Question | Starting points for original-file checks |
| --- | --- |
| When was an SEC statement accessible? | [Filing dates and acceptance times](edgar-clock/) · [Accounting amounts](net-actual/) · [Reporting basis](after-tax/) · [Cost of the outside sale](sale-basis/) · [Earlier planning](option-falsification/) |
| Do corrections survive the loss of inspection rights? | [Register](objection/) · [First comparison and privacy test](objection-test/) · [Receipt timing and public agreements](participation/) |
| What can a counterparty relationship establish? | [Manufacturing](nv-upstream/) · [Downstream evidence](nv-downstream/) · [Cross-document joins](bridges/) · [Counterparties](counterparty/) |
| Are the public events and rules timed correctly? | [Rule corpus](regimes/) · [Public inspection](legal-review/INSPECTION.md) · [Orders and admissions](adjudication/) · [Adjudication rows](record/columns.py) |
| Are the device and environmental signals independent? | [Fleet](nv-controls/fleet.md) · [Version study](device-bounds/) · [Environmental originals](nv-environment/SOURCES.md) |
| Which monetary claim is being tested? | [Finance](nv-finance/) · [Loan documents](lease/) · [Renesas and Wolfspeed](finance/) · [Entitlement to funds](minimum-test/) |

Keep the primary material separate from the synthetic cases. Acceptance on synthetic premises establishes neither a legal conclusion nor an independent measurement of private outcomes.

## 繁體中文複核摘要

依第一節複製儲存庫並核對版本及原始碼樹。離線閱讀器只能查看預先算好的範例。修改自訂交易須在本機執行評估器。第三節列出最短重現路徑，將 `--brief en` 改成 `--brief zh` 即可閱讀繁體中文摘要。

第四節的 `--list` 可先列出每一項命令及預期結束碼。`--all` 加上瀏覽器、向量圖與既有功能，另指定 `--site` 才會檢查綁定版本的完整網站及影片。請用全新的專案外目錄，查看 `receipt.json` 和逐項紀錄。原始檔與授權條款須依第六節分開檢查。

部分測試會讀取先前的 Git 版本，請保留完整歷程。若要重現 12 月 17 日的研究原貌，可在新複製的目錄中執行 `git switch --detach "$study"`。舊報告中的 `/workspace/commerce` 指本機儲存庫根目錄。GitHub 的例行檢查只涵蓋既有流程，第二期測試須另行執行。

三項負面測試必須保留。舊評分認為 W03、W06 可送審，新條件仍要求補證。另一項爭議是兩份檔案之間能否反向沿用更正。E08 則多攔一件角色有爭議的訂單。一般模式確認失敗可重現，`--strict` 會把這些差異列為不通過。沒有任何測試能授權出貨、付款或公開資料。

## 7 · Read locally and check print quality

The reader is an index of the underlying records. It contains no trusted approval service. Open `index.html` or `zh-Hant.html` in the unpacked library. On a phone, try `reading-en.html` or `reading-zh-Hant.html` in a browser. The two standalone files contain the assessment, paper, institutional study and acceptance notes. Source locators in these files identify material in the bundle. The full library lets you follow the links. The interactive `workbench-*.html` files have separate script and decompression requirements. Use the terminal or local application for new transactions.

To repeat only the typesetting and navigation checks after building the saved cases, choose new destinations outside the checkout. This uses the system Pandoc and locally installed Chromium. During browser testing Playwright supplies the generated files directly. No real server or access to the cited websites is needed.

~~~sh
python -m operations.commerce_library --book "$work/complete/cases.json.gz" --out "$work/edition"
python -m tests.commerce.library "$work/edition" --full --pdf "$work/papers"
~~~

The validator checks local paths, section IDs, responsive image choice, overflow, mobile table labels, contents navigation and selectable text in the English and Chinese papers. It requires vector output, a minimum measured text size of 8.45 points and no missing measured segments. The dedicated Atlas check separately matches source labels to its printed vector plates. Font versions, print engines, metadata and timestamps affect PDF bytes. Neither a rendering test nor an accessible structure tree establishes usability for all people and devices. The links to independent publications require a network if a reader deliberately follows one. They can change and are outside the offline link check.
