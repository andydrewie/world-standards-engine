# Supplier advance review · 預付款審查

[English](#english) · [繁體中文](#繁體中文) · [Local workspace · 本機操作](TREASURY.md) · [Source files · 圖表原始檔](#reproduce)

## English

**Hold the advance.** As of 16 December 2026, the fictional buyer has USD 60,000 outstanding. Advancing another USD 50,000 on 18 December would bring the total to USD 110,000. That exceeds the buyer’s gross cap by **USD 10,000**. The claimed guarantee cannot reduce this total. The treasury reviewer must resolve the excess before resubmitting.

<picture>
  <source media="(max-width: 720px)" srcset="media/treasury-flow/review-en-small-print.svg">
  <img width="100%" src="media/treasury-flow/review-en-print.svg" alt="The supplier advance exceeds the cap. The highlighted row says to hold. The steps below describe the full review and the return path for changes.">
</picture>

[Desktop](media/treasury-flow/review-en-print.svg) · [Phone](media/treasury-flow/review-en-small-print.svg) · [Mermaid](media/treasury-flow/review-en.mmd)

### Read the flow

1. **Propose a payment.** A person or AI agent names the parties, amount and proposed date. The reviewer identifies the [supplier advance workflow](ROUTE.md). The [treasury review](TREASURY.md) adds this buyer’s own conditions and a check against a supplied file reference.
2. **Set the scope.** Reviewers identify which versions of standards, laws and contract terms apply on the proposed date and why. Here the buyer wants to secure materials for Line 7 and caps gross advances at USD 100,000. The example tests a fictional policy. A directory entry alone establishes no obligation.
3. **Check the proposal.** WSE matches evidence known by the cutoff to the parties, terms, revision and dates. It reports hard stops and unanswered questions separately. To compare alternatives, submit each change as a new proposal against the same records.
4. **Read one result.** The brief and JSON show the findings at the cutoff (`status`) and the next step now (top-level `handoff`). Check `owner` and `nextStep` before passing the file on. Invalid input produces an error. Discard the pending review.
5. **Keep the history.** Retain each input and dated result. When a person learns of new terms, evidence or a policy change, submit a new review. WSE does not monitor accounts or discover changes. Only authorized people can decide whether to commit funds. WSE cannot approve or execute a payment.

### Which instruction applies now?

Use the first matching row in the diagram. The [Lean function](../engine/Wse/Treasury.lean) selects one instruction from three flags supplied by the [review code](../wse/treasury.py).

1. **Reassess** (`reassess`) if newer records fall outside the cutoff, the file cannot be confirmed as current, or the cutoff is after the proposed payment date. The file owner retrieves the current record. Keep the dated conclusion for history.
2. **Hold** (`hold-proposal`) when a mandatory condition blocks the proposal, even with open questions.
3. **Seek evidence** (`seek-evidence`) if a required question or manual source review remains open.
4. **Refer** (`human-review`) only when the selected checks support referral. The authorized person decides separately.

### What changed in the file?

- **14 December.** All 12 [original checks](standards/advance-policy.md) support the USD 25,000 proposal. The initial file can go to human review. Replay that date using the file with later changes and the dated result still says `human-review`. The current handoff says **`reassess`**.
- **15 December.** A new payee, account and instruction reopen seven of those checks. Five retain support. Seek evidence. The old callback covers the previous instruction.
- **16 December.** Raising the advance to USD 50,000 leaves nine original checks open. The gross cap independently requires a hold. The [counterparty and contract checks](TREASURY-PARTY.md) and [capital and supply checks](TREASURY-CAPITAL.md) have separate findings. Counts never decide the outcome.
- **17 December · three alternatives.** Start each from the 16 December file. An advance of USD 40,000 reaches the cap exactly. That amount and the original USD 25,000 both require evidence of who may collect the payment. Switching back to the seller while keeping the advance at USD 50,000 still exceeds the cap.

[Replay these examples](TREASURY.md) · [Original policy and arithmetic](standards/advance.md) · [Fictional inputs](../wse/treasury_examples.py)

**Design proposal** · [What if you could show the order and say “Pay the affiliate”?](proposal-intake/README.md) See where you would confirm the request and why the payee would still need verification.

## 繁體中文

**暫緩預付。** 截至 2026 年 12 月 16 日，模擬買方尚有 6 萬美元的預付款未結清。若 12 月 18 日再預付 5 萬美元，總額將達 11 萬美元，**超出上限 1 萬美元**。所稱保證不能抵減這筆總額。資金調度審查者須先處理超額問題，再重新送審。

<picture>
  <source media="(max-width: 720px)" srcset="media/treasury-flow/review-zh-small-print.svg">
  <img width="100%" src="media/treasury-flow/review-zh-print.svg" alt="預付款總額超出上限，圖中標示應暫緩提案。下文逐步說明審查流程及變更後如何重新送審。">
</picture>

[桌面版](media/treasury-flow/review-zh-print.svg) · [手機版](media/treasury-flow/review-zh-small-print.svg) · [Mermaid 原始檔](media/treasury-flow/review-zh.mmd)

### 如何審查

1. **提出付款方案。** 人或 AI 代理列明交易各方、金額及預定付款日。審查人員確認採用[供應商預付款流程](ROUTE.md#本機決策介面)。[資金審查](TREASURY.md)另按買方內規查核，並與所提供的檔案登錄資料比對。
2. **界定範圍。** 審查人員確認付款日適用的標準、法規與合約版本，並說明適用依據。本例的買方希望確保七號線供料，預付款總額上限為 10 萬美元。這項模擬只檢查虛構的買方政策。列入目錄本身不會產生義務。
3. **核對提案。** WSE 依截止日已知的佐證，核對交易各方、條件、版本與日期，分列明確阻礙及待查事項。若要比較替代方案，請以同一份紀錄為基礎，將每項變更另案送審。
4. **讀取同一份結果。** 摘要與 JSON 分列截止日的判斷（`status`）和目前的處理方式（最外層的 `handoff`）。交接前先看負責人（`owner`）與下一步（`nextStep`）。若輸入錯誤，請勿採用待處理的結果。
5. **保存歷程。** 保留各次輸入及有日期的結果。得知條件、佐證或政策有變時，重新送審。WSE 不會監控帳戶或主動發現變更。只有獲授權的人能決定是否承諾支出。WSE 無法核准或執行付款。

### 現在該怎麼做？

由上往下判斷，以最先符合的條件為準。[審查程式](../wse/treasury.py)提供三項判斷，由 [Lean 函式](../engine/Wse/Treasury.lean)選出下一步。

1. **重新審查**（`reassess`）。若檔案含有截止日之後的紀錄、無法確認手上是最新版，或截止日已過預定付款日，請檔案負責人取回最新資料。當時的判斷僅供追溯。
2. **暫緩提案**（`hold-proposal`）。只要確定違反一項必要條件，即使其他問題仍待查，也須暫緩。
3. **補查佐證**（`seek-evidence`）。必要問題仍未釐清，或還有來源須人工查閱時，先補查。
4. **送交人工審查**（`human-review`）。所選查核都支持送審時，才交由獲授權的人另行決定。

### 檔案有何變化？

- **12 月 14 日。** [原有 12 項查核](standards/advance-policy.md)都有佐證，初版的 2 萬 5 千美元預付款提案可送交人工審查。若用含後續變更的檔案回查當天，當時的結果仍為 `human-review`，現在則須 **`reassess`**。
- **12 月 15 日。** 收款人、帳戶及付款指示變更。原有查核中 7 項須重查，5 項仍有佐證。先前的回電只確認了舊指示，須補查佐證。
- **12 月 16 日。** 預付金額提高至 5 萬美元，原有查核中 9 項待查。光是超過總額上限就須暫緩。[交易對手與合約](TREASURY-PARTY.md)及[資金與供料](TREASURY-CAPITAL.md)另有查核結果。處理方式不以通過項數決定。
- **12 月 17 日，三種替代方案。** 分別以 16 日的檔案試算。將預付金額降至 4 萬美元，總額剛好達上限。無論採用這個金額或改回原本的 2 萬 5 千美元，都須補查收款權限的佐證。若改回由賣方收款，但維持預付 5 萬美元，仍會超出上限。

[重現案例](TREASURY.md) · [原始政策與計算](standards/advance.md) · [模擬輸入](../wse/treasury_examples.py)

**設計構想** · [如果能出示訂單，直接說「改付給關係企業」呢？](proposal-intake/README.zh-Hant.md) 看看在哪一步核對提案，以及為何仍須查證代收權限。

## Reproduce

With the [project environment](REPOSITORY_SETUP.md), treasury executables, Playwright and Chromium ready, run from the repository root. The [check](media/treasury-flow/check.py) replays the example, compares editable SVGs and outlined lettering, and tests the responsive pictures offline at 320, 390, 768 and 1366 CSS pixels. Use `--captures DIR` to save the pictures.

完成[環境設定](REPOSITORY_SETUP.md)並備妥資金審查執行檔、Playwright 與 Chromium 後，在專案根目錄執行。程式會重現案例、核對 SVG 與文字外框，並以四種寬度離線檢查圖片。加上 `--captures DIR` 可保存畫面。

~~~sh
PYTHONPATH=. python docs/media/treasury-flow/check.py
~~~

After editing either Mermaid file, use [the renderer](media/treasury-flow/render.py) with Inkscape 1.4, Liberation and Noto CJK fonts. Inspect both layouts and the outline hashes. To test Mermaid syntax separately, pass `--mermaid PATH` to the check with a trusted local browser bundle of Mermaid 11.12.2.

編輯 Mermaid 後，以 Inkscape 1.4、Liberation 及 Noto CJK 字型重新產生圖檔，再檢查兩種版面與外框雜湊。若要另測語法，在檢查指令加上 `--mermaid PATH`，指定可信的本機 Mermaid 11.12.2 瀏覽器版檔案。

~~~sh
PYTHONPATH=. python docs/media/treasury-flow/render.py
PYTHONPATH=. python docs/media/treasury-flow/check.py
~~~
