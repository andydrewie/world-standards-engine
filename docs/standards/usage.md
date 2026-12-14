# Build a source review · 建立規範審查

Pick a decision, its operating site and the date of the proposed action. Use the [directory](README.md) to decide which editions to investigate. Each entry has an authority type, a source locator and a limit. A selected question asks what evidence the reviewer should check. WSE retains who answered, what they relied on and which revision the answer covers.

先指定決策、場址與預定行動日，再從[目錄](README.md)選擇須確認的版本。每筆資料列出依據類別、出處與限制。選擇問題後，由審查者確認適用性與佐證，留下姓名或角色、依據、日期與適用版本。

**Start with a task** in the [offline browser](WSE.html). Try checking a supplier certificate or tracing an EU mineral import. A task narrows the list across domains. You still decide what to include. The [supplier example](supplier.md) follows an issuer’s withdrawal through the review.

在[離線瀏覽器](WSE.html)選擇任務，例如核對供應商證書或追溯歐盟進口礦產。任務可跨領域篩選清單，實際納入的來源仍由你決定。[供應商案例](supplier.md)示範發證機構撤回附表後，哪些項目必須重審。

[Two suppliers, one foundry · 兩家供應商，同一座晶圓廠](intent.md) · [Seven industries · 七個產業](sectors.md)

Use `start --task hardware` to select every source in the hardware task, or choose individual `--source` IDs. The optional `--intent` file binds the review to a specific mandate. Keep the original checkout with earlier packets. If a source or question changes, start a new review to use the new edition.

以 `start --task hardware` 選取該任務的全部來源，或用 `--source` 逐筆選取。加入 `--intent` 檔案可將審查連結到特定的決策目的。請保留舊案件與當時的程式及目錄版本。若來源或問題更新，請另建案件重審。

Review one order from several angles with `--task counterparty --task trade --task payments`. Shared sources appear once. [Replay a change of payee](cross-border.md).

同一筆訂單可用 `--task counterparty --task trade --task payments` 合併審查，重複來源只計一次。[重現收款人變更](cross-border.md)。

[Supplier advances · 供應商預付款](advance.md) adds a dated transaction with an optional `--intent` mandate. Start with `--advance` to apply the illustrative buyer policy. Choosing sources alone gives an ordinary evidence review.

使用 `--advance` 加入交易版本、效期及預付款上限，亦可搭配 `--intent`。單純選取來源僅會進行一般佐證審查。

## See a change · 看一次變更

Follow [local setup](../../README.md#run-the-engine) and run these commands in the repository root. The first call builds Lean and installs Python dependencies. Later reviews can run offline. Only open public source links when permitted.

依[安裝說明](../../README.zh-Hant.md#在本機執行)在專案根目錄執行。首次執行會建置 Lean 及安裝 Python 套件。完成後可離線操作。

~~~sh
./scripts/review --atlas assess research/atlas/line-7.json \
  --cutoff 2026-12-15 --compare-from 2026-12-14 > review.json
~~~

In this [fictional exercise](../../research/atlas/line-7.json), the buyer withdraws a specific approval for process revision C. Its site approval survives. The dates describe simulation time. No real supplier, authority or buyer participated.

這是模擬案例。買方撤回對製程 C 版的同意，原場址的同意仍有效。日期為假設情境，並無企業或主管機關參與。

| Review question · 查核問題 | Result on 15 December · 12 月 15 日結果 |
| --- | --- |
| Does consent cover revision C? 製程改版取得同意嗎？ | Reopened after withdrawal · 撤回後重審 |
| Does the buyer accept the factory? 客戶接受廠址嗎？ | Still supported · 仍有佐證 |
| Does the GRI 2 schedule include this entity? 名單有這家企業嗎？ | Yes · 有 |
| Does the sustainability boundary match the financial entity under the selected S1 question? 永續與財報邊界一致嗎？ | No, a consolidated subsidiary is missing · 遺漏合併子公司 |
| Is equipment cost measurable under the selected IAS 16 question? 設備成本可衡量嗎？ | Yes · 可以 |
| Has the team assessed physical risk for S2? 已評估實體風險嗎？ | Yes · 已評估 |
| Is the processor restricted to documented instructions under the chosen GDPR question? 是否限制受託者依書面指示處理資料？ | No, the contract allows an exception without a legal basis · 條款允許無法律依據的例外 |
| ESRS E3 | Source lookup only · 僅供查閱 |

Inspect `comparison.changed` and `comparison.unchanged`. One finding changed, 40 did not. The new split is five supported, two adverse and 34 unresolved. Unanswered questions remain in the denominator. The buyer preference is supported but supplies no consent and implies no price premium.

查看 `comparison.changed` 及 `comparison.unchanged`。一項改變，40 項維持原判。新結果共五項有佐證、兩項不符、34 項未解。採購偏好有依據，仍不能代替同意書，也無法證明溢價。

## Select editions · 選擇版本

~~~sh
./scripts/review --atlas browser --output sources.html
./scripts/review --atlas find GDPR --kind law --checkable
./scripts/review --atlas find "IFRS S2"
./scripts/review --atlas rules gdpr
~~~

Open the new HTML file locally. To search without installing anything, open [WSE.html](WSE.html) on GitHub and choose **Download raw file**, then open the saved file. Filter by topic, region, authority or question availability. Copy a selection to the CLI. Nothing is sent to a service. The search page contains the source directory, so follow relevant rights restrictions. The CLI returns JSON on stdout. `find` searches catalog metadata, prompts and evidence descriptions. `rules` searches the existing rule registry. These overlap, for instance on [GDPR Article 28](../../COVERAGE.md). The review below executes a generic condition per question. It does not invoke every specialized rule for that topic.

免安裝查詢可在 GitHub 的 [WSE.html](WSE.html) 選 Download raw file。開啟下載或產生的 HTML，可依領域、地區、依據類別及可查核項目篩選，再將選擇複製到命令列。搜尋不會上傳資料。`find` 查詢目錄，`rules` 查詢既有規則。兩者可能重疊。以下流程逐項評估佐證，專用規則仍須按各自的流程執行。

~~~sh
./scripts/review --atlas start --entity EXAMPLE:Manufacturing-01 --site "Factory 7" \
  --period FY2027 --proposal "Install the revised line" --action-date 2027-02-01 \
  --source ias-16 --source eu-gdpr --source wse-buyer-consent > draft.json
./scripts/review --atlas worksheet draft.json --language en --output questions.csv
~~~

Replace the example values with the exact entity identifier, site or defined perimeter, business period, change and action date. Select IDs individually, use `--domain privacy-data` instead of the source flags, or choose `--all` for an initial inventory sweep. Selection never makes a source binding. For a future edition, verify early use, effective dates, local adoption and transition provisions. Record material exceptions and the reviewer’s basis. An organization must supply its actual policy or order before treating a template as binding.

改填實際的主體識別碼、場址或邊界、期間、提案及行動日。可用 `--domain privacy-data` 或 `--all` 取代個別來源。選取不代表適用。查明生效日、提前採用、過渡條款、在地採納與例外，並記錄依據。範本須另經組織確認。繁中表格請使用 `--language zh-Hant`。

## Review a worksheet · 填寫查核表

Open the UTF-8 CSV as text columns. Leave the fixed cells and all rows intact. For a row you can judge, fill **State, Recorded, Reviewer, Reference**. Use an ISO date such as `2026-12-14` and include a precise document version and locator in Reference. Unanswered rows stay blank. A scope row asks about applicability. An evidence row asks whether the requested support exists. A negative scope judgment needs an actual rationale. Use `unknown` for insufficient information. `conflict` and `withdrawn` are explicit states. Keep the original packet and completed worksheet.

以 UTF-8 開啟 CSV，各欄設為文字，保留所有列與固定欄位。填寫判定、紀錄日期、審查者及文件版本與定位。未填答時整列的輸入欄留白。適用性與佐證分開填寫。不適用須有明確理由。`yes` 代表肯定，`no` 代表否定，`unknown` 代表無法確認，`conflict` 代表衝突，`withdrawn` 代表撤回。保存原始案件與填妥的表格。

**Which site does the evidence name?** On evidence rows, a blank `EvidenceEntity`, `EvidenceSite` or `EvidencePeriod` means you are recording the judgment for the matching proposal field. Fill in any differing values exactly. If you cannot establish the match, record `unknown`. WSE does not read identity or dates from free text in Reference. Scope rows always refer to the proposal. Prior worksheets retain their original matching-context interpretation. Generate a fresh sheet to record differences.

**佐證指的是哪個場址？** 佐證列的 `EvidenceEntity`、`EvidenceSite` 或 `EvidencePeriod` 留白表示對提案所列的主體、場址或期間作出判定。若不同，請如實填入。無法確認時請填 `unknown`。系統不會從 Reference 自動判讀身分或日期。適用性列一律以提案為準。舊表沿用原先的提案範圍，需要記錄差異時請產生新表。

Use one packet per certificate and version. Include its identifier and revision in `--proposal` and cite them in evidence references. Reviewers must check that the references concern the same candidate. See [the supplier example](supplier.md) for the CLI equivalents.

每張證書、每個版本分開建案。請把證書編號和版本寫入 `--proposal` 及佐證出處。審查人員須確認出處均對應同一張證書。命令列用法見[供應商案例](supplier.md)。

~~~sh
./scripts/review --atlas import-sheet draft.json questions.csv > reviewed.json
./scripts/review --atlas assess reviewed.json --cutoff 2026-12-14 > result.json
~~~

For direct JSON pipelines, append one dated assessment at a time. Use a new output filename every time. The example shows invented references.

亦可逐筆新增紀錄。每一步請另存新檔。以下為虛構出處。

~~~sh
./scripts/review --atlas record draft.json --key ias-16.cost --lane scope --state yes \
  --recorded 2026-12-14 --reviewer Controller --ref "Sample policy F2 §1" > scoped.json
./scripts/review --atlas record scoped.json --key ias-16.cost --lane evidence --state yes \
  --recorded 2026-12-14 --reviewer Controller --ref "Sample invoice 72, line 7" > supported.json
./scripts/review --atlas record supported.json --key ias-16.cost --lane evidence --state withdrawn \
  --recorded 2026-12-15 --reviewer Controller --ref "Sample correction 73, line 7" > changed.json
./scripts/review --atlas assess changed.json --cutoff 2026-12-15 --compare-from 2026-12-14
~~~

## Read the result · 解讀結果

- `scopeReview` and `evidenceReview` show the latest visible day in each stream. Check `fit`, the record and its reference. Same-day opposites conflict. A withdrawal on that day takes precedence. A later replacement for the wrong subject cannot revive older evidence.
- `satisfied` means both reviewed assertions support this question. `condition-unmet` means an applicable question received a negative assessment. A negative preference result has no force of law. `unresolved` preserves gaps or conflicts. `not-applicable` needs an explicit negative scope judgment.
- `coverageGaps` lists selected entries without a modeled question. A source with some questions can still have other unmodeled provisions. `executionAuthorized` remains false. The process does not authenticate records, determine legal compliance or authorize action.
- `execution` identifies the Lean binaries and wire inputs. `visiblePacketSha256` binds the visible review records. Neither authenticates a file cited in free text. Keep the packet, source revision and original evidence separately. A changed catalog fingerprint calls for a new review. Use the old revision for historical replay. This directory cannot recreate research knowledge before 14 December 2026.
- 逐項查看適用性、佐證與最新紀錄。相同日期的相反判定仍為衝突，同日撤回優先。不同主體的新資料不會恢復舊佐證。有佐證僅限該項問題，偏好不具法律效力。未建模條文、來源真實性及行動授權仍須另行處理。保留原始資料、程式版本與案件檔，供日後重現。目錄不回推至 2026 年 12 月 14 日以前。

Files are unencrypted. Keep private evidence outside the repository. Store authorized references in approved local storage. · 檔案未加密，私密資料請留在核准的儲存空間，切勿提交到版本庫。
