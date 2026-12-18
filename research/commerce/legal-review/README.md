# Private legal review · 17 December 2026

[Public inspection and legal timing · 送交公開檢閱與法規時點](INSPECTION.md) · [Whose transaction? · 交易是為誰辦理？](REVIEW.md) · [Proposed review controls · 建議檢核](PROPOSAL.md)

The timing study tests earlier publication channels without changing the historical reconstruction. The separate export study shows how a covered purchaser or remote user can disappear from a single-user screen. All controls are retrospective challenges after reading the studies. No independent blind score, professional determination, historical counterparty file or operational permission is supplied.

## What the checks establish

* [Inspection registry](inspection.json) covers the ten selected Federal Register instruments. It separates a special filing, the PDF update, formal publication, commencement and selected compliance dates. The inspection-day signal and its limit have separate English and Traditional Chinese fields. To reproduce an early view, first filter the filing clock in the relevant timezone. Admit the actual document only with suitable evidence of availability and access. Use inspection wording for a prospective question. Keep later print terms, subsequent changes, comparison results and capture metadata out of that early evidence. Some future dates were already announced, including the covered-entry term of the 14 January tariff proclamation.
* [Filing-law receipts](notice.json) contain 15 source records. [EAR source pins](pins.json) cover 21 bodies and 73 anchors. Dated 1 CFR web sections supplied the text after the XML service returned HTTP 406. The older June BIS FAQ corroborates selected scope under earlier guidance. A direct copy of the referenced 31 May 2026 guidance was not established here.
* [Date tests](dates.json) probe 63 source-day cutoffs, 25 chronological entries, 23 map records, three testimony readings, two subsequent findings and 288 actor/condition snapshots at private-notice boundaries. Day-end admission cannot establish morning availability. A 4 December question, a 7 December witness recollection and the 9 December issuer filing carry different evidentiary weight. None supplies a precise historical last shipment. The 31 July 2025 correspondence remains a January 2026 public observation in this record.
* [Committee pages](pages.json) compare four independent HTML captures with the original passage receipts. All four bodies differed. All four normalized cited spans matched at their original positions. No changed document is substituted for the registered original.
* [Single-leg projections](scope.json) and [separate role reviews](role_scope.json) reproduce the limitations of the reviewed implementation. The two illustrative allocations are stipulated scenarios, with no legal classification inferred from their numerical values. The [draft registry](proposed.json) is a design proposal. No part of this review applies the proposal to any existing score.

## Reproduce both versions

From the repository root in a complete private clone, build the commerce kernel and run `python -B research/commerce/legal-review/versions.py`. This runs the archived checks using the original project files at `c4edd61`. It also compares each current projection with its reviewed capture. The [separate recording](role_scope_current.json) was made at `8f21b1b`. The six input digests and six selected decisions agree between the first and second projections. Four module digests and all six output digests differ. The role check now also considers participant matches in the ownership file. Its additional [tests](../role-join/README.md) show when that difference matters. The original reference and its hash manifest remain intact.

## Reproduce the original review only

From this folder, run the following commands.

```sh
python3 -B check.py
WSE_REVIEW_ROOT=/path/to/built/c4edd61 python3 -B check.py --live
```

The first command uses only this folder, Python and time-zone data. It checks the archived JSON and script hashes in [files.json](files.json), recalculates clock and date relationships and validates selected control outputs. The manifest detects differences relative to this copy. It cannot authenticate a source. The first command does not reread original documents.

The second command requires that earlier checkout. Pointing it to the latest implementation correctly rejects the changed module fingerprints. It additionally reruns `scope.py`, `role_scope.py`, `dates.py` and `draft.py` with exact output comparison. It requires the reviewed project, including its commerce implementation, adapters, research files, checked inputs and normal runtime dependencies. A standalone copy can set `WSE_REVIEW_ROOT` to the project root. Changed inputs, modules, authority registers or downstream digests must be reviewed. There is no path or digest substitution in the comparison. Both modes passed in the original workspace and after relocating the review files with access to the same project modules. A miniature test tree missing the project's adapters package failed to import. Restoring that dependency allowed the relocated run to pass.

## Optional original-body verification

Source bodies are excluded from this package. To check independently retained official bodies, supply a directory containing four files per document number. For example, the remote rule uses `2026-23529.json` for official public inspection API metadata, `2026-23529.pdf` for the inspection PDF, `2026-23529.txt` for the inspection text and `2026-23529.published.pdf` for the GovInfo publication. Each URL is in the register. Run the following command with `RECEIPTS` set to that directory.

```sh
python3 -B check.py --pi-dir "$RECEIPTS"
```

The original-body check verified **40 captured bodies**, 20 date excerpts and 24 shared fragments. It requires Poppler `pdftotext`. A changed capture fails exact verification, including API page-view changes. The separate stable metadata digest excludes only `page_views` and can help diagnose a later version. Retain and review both versions instead of overwriting a receipt. The optional `--archive` mode reproduces the original collection layout, including sibling issuer and committee captures and the collection receipts used by the generators. It requires that temporary layout and lxml. It passed during the review. A reader with only the public source register should use `--pi-dir`. Validation used Python 3.12.14, Poppler 25.03.0 and lxml 6.1.1.

**繁體中文。** 本資料夾保留十份聯邦公報文件的時點、來源及核對記錄。送交檢閱、正式刊登、生效、遵循期限及實際收到文件，各有不同意義。較早看見規則可提示先提出問題，不能據此假定具體交易已有授權或當事人已知情。一般檢查只核對本份資料及時間關係。加上 `--live` 可在相同版本的專案逐位元比對四項重跑結果。另備妥原始官方檔案才可用 `--pi-dir` 查核原文。檔案有變動時應保留版本差異，另行審查。
