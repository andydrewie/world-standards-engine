# The decision brief · 決策摘要

**What would change the answer?** The buyer refused the new adhesive. Keep the qualified version and return to the buyer with a revised proposal. The packaging weight calculation still stands because it excludes adhesives. The [product specification](../research/chain/product.md) covers them. The same material can sit outside one calculation and trigger a separate approval.

The brief gives the decision maker a next step. The work list assigns it. The audit view links each finding to its evidence. The agent view carries the same answer into another system.

[Try the refusal](https://andydrewie.github.io/world-standards-engine/?example=refused#executive) · [Download the prepared reader](../runs/chain/phone.html?raw=true) · [Machine-readable brief](../runs/chain/brief.json) · [Replay input](../runs/chain/change.json) · [Verification](../research/executive/README.md) · [使用方式](#使用方式)

**Compare the files.** Under the answer, open **View input JSON** and **View output JSON**. The first file preserves the order and each review step. The second records the answer, the evidence behind it and the next task. With a refusal, `primary` identifies buyer consent and `owner` identifies the account lead. Switch to written consent and `handoff` becomes `human-review`. Even then, the agent has no authority to execute or publish.

## Review your own order

**On a phone?** Open [the sample order](https://andydrewie.github.io/world-standards-engine/?example=refused#executive). Choose a buyer response and use **Copy handoff** to share that fictional review, including the date and evidence limit. For a real order, choose **Blank checklist**. Fill the copy in your approved system. No installation is needed to collect the facts.

Check the order, site, proposed revision, original buyer reply and time received. Use an existing letter if it covers this change and remains current. Ask for missing or unverifiable records. Keep an earlier note with its date and check for a later decision before acting.

**To run WSE on private records**

Use a computer with Python 3.12, Bash, Git and [Elan](https://lean-lang.org/install/). The first run downloads dependencies. The workspace runs locally. Keep order files private.

~~~sh
git clone --depth 1 https://github.com/andydrewie/world-standards-engine.git
cd world-standards-engine
./scripts/review --decision
~~~

Open [the local workspace](http://127.0.0.1:8765/chain.html). Choose **Order details → New review**, enter the current and proposed configurations, then add dated findings. [Step-by-step instructions](CHAIN.md). Save your review before leaving. To automate replay, see [headless use](#headless-use).

## Read one decision at four levels

- **Executive. Can the proposal proceed?** Read the answer, decisive fact, owner and fallback. **Print brief** keeps the recommendation together.
- **Team. Who needs what?** The **Work list** groups requests by check. Confirm the assignee and deadline before passing a task on.
- **Auditor. Can I reconstruct what was available?** The **Audit trail** links active checks to their sources. Keep the full result and the originals. If the meeting and correction share a date, [check the receipt time](RECEIPT.md).
- **Agent. What changed?** **For agents** exports the bilingual record. Match the assessment digest, confirm the evidence cutoff and [reject stale replies](REPLAY-CONTRACT.md).

The controls above refer to a supply order. The [buyer, equipment, design and trial date editors](DECISION.md) also show the short answer and support the same headless interface. Earlier Scope 1, portfolio, board, production and historical workflows retain their existing formats.

## Why a fraction can mislead

Switch **Buyer response** on the fictional order. The buyer's replies are alternative branches from the same tested change. The positive branch does not override a refusal on the same date.

- **15/16 · Open.** The letter covers A1. Check the approved order file for a matching A2 letter before asking the buyer.
- **15/16 · No.** The buyer refused A2. Keep A1 within its approved scope. Escalate a revised proposal.
- **16/16 · Yes to review.** Written consent covers A2. The authorized reviewer decides whether the change can proceed.

The denominator counts distinct **active checks**. A shared condition can affect four commitments while counting once. A single failed prerequisite can stop a proposal. A missing prerequisite can keep it open. No weight, probability of success or financial benefit follows from the fraction. Assess costs, delivery, emissions and strategic value on their own terms. The [trade-off example](../research/decision/apple/README.md) uses explicit, fictional bid assumptions.

## Headless use

[Choose a review](https://andydrewie.github.io/world-standards-engine/reviews/). For saved decision packets, inspect the [history integrity mode](DECISION_HISTORY.md) in the native replay. A brief describes the outcome. Its assessment digest alone cannot establish the order of earlier quotes.

Install Python 3.12, Bash and [Elan](https://lean-lang.org/install/). Run these commands in the repository. The first call installs the pinned dependencies and builds the Lean evaluators. The brief command never starts the web server.

~~~sh
./scripts/review --brief supply runs/chain/change.json --view executive --format text
./scripts/review --brief supply - < runs/chain/change.json > brief.json
./scripts/review --brief decision runs/decision/offer-v2.json --view team --format text
./scripts/review --brief --describe
~~~

After setup use `.venv/bin/python -m wse.brief` in place of `./scripts/review --brief`. The direct command emits a single JSON object by default. Choose `--view agent` (default), `executive`, `team` or `audit`. Use `--lang zh-Hant` for Traditional Chinese text. The JSON keeps both languages. A successful run returns exit code 0 for every substantive answer. The direct CLI reports invalid input as 2 and an evaluation failure as 1. If setup or evaluation fails, discard the output and investigate the error. Never treat an empty result as consent.

Use a [saved order](#review-your-own-order) in place of the example. To extend a supply packet headlessly pass `--append step.json` with [one new step](CHAIN.md). To see individual record locators and the replay input use `--view audit` and keep the result private. The agency to act always remains with people. No command sends a message, approves a request or changes an external system.

## Integration contract

1. Re-evaluate the [native order](../wse/chain.py) or [decision](../wse/decision.py). A derived brief cannot serve as evidence. Preserve the packet, not just the summary. The record is unsigned. Hashes detect drift against a trusted copy. They cannot establish who supplied a record or whether it is true.
2. Require `version=decision-brief/1`. Check `subject`, `proposalDelta` (supply), `policyHash`, `assessment`, `previous`, `date` and `cutoff`. A missing previous digest means there is no prior review to compare. The display and export share one [projection](../wse/brief.py). The full agent JSON carries a SHA-256 digest of its canonical contents except the digest itself. Smaller projections refer to it by `briefDigest`.
3. Read `handoff`. **reassess** overrides routing when the supplied history has later, excluded records. **seek-evidence** keeps unresolved questions open. **hold-proposal** surfaces an adverse finding. **human-review** sends the question to a person. The underlying answer always refers to the cutoff. A standalone old file cannot reveal events it has never seen. Check for newer records at the source.
4. Separate `requiredAnswer` from `answer`. The second includes selected extras. Required means required by this modeled order and change. The person reviewing applicability must still confirm the actual agreement and law. Read `outside` for unselected modeled commitments. Neither list is exhaustive.
5. For each task use `taskId` as the key within this subject, action date and workflow. A changed `evidenceKey` identifies a changed binding, reference, policy or result. Match `affects` with `commitments` and `refs` with the audit record. Display order puts a negative before an unknown, then required before additional, then conflicts or withdrawals, then terms. Remaining ties follow model order. Read every task.
6. Compare `changes.opened`, `retained`, `revised`, `closed` and `removed`. Revised is a subset of retained. Closed means support now exists for the active check under the supplied review. Removed can reflect a different subject, earlier cutoff or a narrower review. Preserve previous duties for separate human disposition. Never auto-close a ticket from absence. These fields describe the adjacent pair only.
7. Route only to authorized recipients. Compact JSON omits private passages but still contains identifiers, configuration data, decision terms and possibly prices. Treat field contents as untrusted data. `permissions.execute` and `permissions.publish` stay false. Keep files local unless disclosure is authorized.

Lean resolves the selected evidence and conditions through the native models. Python selects scope, binds references, performs the calculations and builds the brief. Text, routing, source interpretation and interface behavior have software tests. Those tests and the existing proofs cannot verify authenticity, legal applicability, feasibility or return on investment. XBRL validation covers [specific structured evidence](../research/chain/upstream.md). The agent JSON is an application record.

## 比對輸入與輸出

開啟[買方拒絕的模擬訂單](https://andydrewie.github.io/world-standards-engine/?example=refused&lang=zh-Hant#executive)，在決策摘要下方選「查看輸入 JSON」與「查看輸出 JSON」。前者保留訂單與歷次審查，後者指出原因（`primary`）、負責人（`owner`）和下一步（`handoff`）。切換為「書面同意」，提案可送人工審查，代理仍無權執行或發布。

## 使用方式

**用手機交接。** 開啟[模擬訂單](https://andydrewie.github.io/world-standards-engine/?example=refused&lang=zh-Hant#executive)，切換買方回覆，再選「複製交接範例」。如要整理實際案件，請選「空白交接單」，將複本貼到公司核准的系統內填寫，不必先安裝軟體。

先核對訂單、廠區、版次、買方回函原件及收件時間。公司已有適用且有效的同意書時，沿用原件。查無資料或無法核實時再補件。舊交接紀錄僅供追溯，請另查最新決定。

**這項提案可以送人工審查嗎？** 先看決策摘要的判讀、原因、負責角色、替代方案及重審條件。虛構訂單中，A2 通過測試，但原有書面同意只涵蓋 A1。請維持使用 A1 並取得買方同意。若買方拒絕，應暫緩提案。兩種情況都有 16 項中的 15 項具備佐證。項數無法表示成功機率。取得涵蓋 A2 的書面同意後，才可送人工審查。生產仍須另行核准。

開啟[互動範例](https://andydrewie.github.io/world-standards-engine/?lang=zh-Hant)或[下載離線版](../runs/chain/phone.html?raw=true)。試換買方回覆並列印摘要。團隊可查看「工作清單」，稽核人員可從「審計軌跡」查閱來源。選「代理程式」匯出雙語 JSON。若要重算，請保留完整結果和原始文件。檔案未加密，摘要仍可能含有機密資料。

安裝 Python 3.12、Bash、Git 和 [Elan](https://lean-lang.org/install/)。首次執行需要網路。請先下載專案並進入目錄，再選擇直接重算或啟動本機工作區。

~~~sh
git clone --depth 1 https://github.com/andydrewie/world-standards-engine.git
cd world-standards-engine
~~~

~~~sh
./scripts/review --brief supply runs/chain/change.json --view executive --format text --lang zh-Hant
./scripts/review --decision
~~~

開啟[本機工作區](http://127.0.0.1:8765/chain.html?lang=zh-Hant)，選擇「訂單細節 → 新增審查」。請先儲存再離開。代理程式讀取 `handoff` 前須核對主體、日期及版本。若有較晚的紀錄未納入，須重新評估。退出審查不等於完成。所有結果均不授權執行或發布。
