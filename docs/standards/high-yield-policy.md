# High-yield bond due diligence · 高收益債券（非投資等級）盡職調查

[Credit analysis · 信用分析](../HIGH-YIELD.md) · [Worked example · 操作範例](../DILIGENCE.md) · [Atlas sources · 查找來源](tasks.md#task-high-yield)

**Illustrative investor policy, edition 1 · 14 December 2026.** In this fictional case, Meridian Credit Fund is reviewing Alder Forge’s 8.25% senior unsecured notes due 30 September 2027. [05](#05) asks whether the issuer can draw the funding it counts. [06](#06) asks whether that funding covers payments as they fall due. An indicative offer leaves drawability unconfirmed. If support for a facility is withdrawn, reassess the funding schedule before relying on it.

**投資人政策範例，第 1 版，2026 年 12 月 14 日。** 在此虛構案例中，Meridian Credit Fund 正審查 Alder Forge 發行、票面利率 8.25%、2027 年 9 月 30 日到期的優先無擔保債券。[第 05 項](#05) 確認發行人能否動用所列資金，[第 06 項](#06) 檢查資金能否按期支應各筆付款。初步融資意向尚不足以確認可動撥。若融資佐證撤回，須重新評估資金時程。

Use `--source wse-high-yield` for these questions or `--task high-yield` to include related sources in [Atlas](usage.md). Check issuer status, offering terms and accounting basis before applying US reporting materials. A dollar denomination alone cannot establish their applicability.

以 `--source wse-high-yield` 選取本表，或以 `--task high-yield` 一併選入 [Atlas](usage.md) 的相關來源。適用美國申報資料前，須確認發行人身分、發行條件及會計基礎。僅憑美元計價無法判定適用性。

Record applicability and evidence separately for each question. Cite the instrument, dates, reviewer and private document reference. Leave gaps open, distinguish a confirmed shortfall from missing evidence and reassess affected questions after amendments. Atlas records individual judgments. An authorized investor decides whether to trade.

逐項分別記錄適用性及佐證，註明債券、日期、審查者及內部文件編號。缺件時列為待查，與已確認的資金缺口分開記錄。條款修訂後須重審受影響的項目。Atlas 逐項記錄判斷，是否交易由有權人員決定。

<a name="01"></a>

## 01 · Issue and settlement

**Do the proposed trade and settlement instructions match the intended bond?** Match the issuer, security identifier, currency, principal, coupon, maturity and settlement date to final terms and custodian records.

**擬議交易與交割指示是否對應到要買的債券？** 依最終條款及保管機構紀錄核對發行人、證券代碼、幣別、本金、票面利率、到期日及交割日。

`wse-high-yield.issue`

<a name="02"></a>

## 02 · Earnings and leverage

**Can the analyst reproduce leverage using supportable recurring earnings?** Reconcile reported earnings to adjusted EBITDA, challenge add-backs and tie debt, leases and cash deductions to the same group and period.

**分析師能以有佐證的經常性盈餘重算槓桿比率嗎？** 將報導盈餘與調整後 EBITDA 調節，檢驗加回項目，確認債務、租賃及扣除的現金涵蓋同一集團與期間。

`wse-high-yield.leverage`

<a name="03"></a>

## 03 · Closing and funds flow

**Can the issuer complete the planned financing and repayments in the required order?** Trace proceeds, fees, redemption payments and escrow releases through a dated funds flow. Verify each condition and responsible party.

**發行人能依所需順序完成擬議融資及還款嗎？** 按日期追蹤募集款項、費用、贖回款項及保管專戶撥款。核對各項條件及負責人。

`wse-high-yield.funds-flow`

<a name="04"></a>

## 04 · Cash interest coverage

**Can recurring operating cash cover cash interest on all debt after essential outlays?** Build a payment calendar for fixed and floating debt. Reconcile cash before interest, taxes paid, working capital and maintenance spending without counting a deduction twice.

**經常性營運現金在支付必要支出後，能支應全部債務的現金利息嗎？** 列出固定及浮動利率債務的付息日。核對付息前現金、實付稅款、營運資金及維護支出，避免重複扣除。

`wse-high-yield.interest`

<a name="05"></a>

## 05 · Usable liquidity

**Can the issuer access the cash and draw every facility counted in the funding plan when needed?** Exclude restricted cash. Verify bank balances, undrawn commitments, expiry, borrowing limits and draw conditions for the actual borrower, including any delayed draw.

**發行人能在需要時動用資金計畫所列的現金及各筆融資額度嗎？** 排除受限制現金。核對銀行餘額、未動用的承諾額度、到期日、借款上限及實際借款人的動撥條件，涵蓋延後動撥的融資。

`wse-high-yield.liquidity`

<a name="06"></a>

## 06 · Maturities and refinancing

**Do documented funding sources cover each mandatory payment by its due date?** Compare cumulative available funds with principal, all cash interest and other mandatory uses on each payment date. Identify the first shortfall and any dependence on refinancing.

**有佐證的資金來源足以在各付款期限前支應每筆必要支出嗎？** 逐一按付款日比對累計可用資金與應付本金、全部現金利息及其他必要支出。找出首次資金不足的日期及對再融資的依賴。

`wse-high-yield.refinancing`

<a name="07"></a>

## 07 · Obligors and priority

**Can the analyst establish where these notes rank at each obligor?** Map issuer, guarantors and non-guarantor subsidiaries. Check executed guarantees, release clauses, intercreditor terms and debt ahead of the notes.

**分析師能確認本債券對各債務人的受償順位嗎？** 列出發行人、保證人及未提供保證的子公司。核對已簽署的保證、解除條款、債權人間協議及優先於本債券的債務。

`wse-high-yield.priority`

<a name="08"></a>

## 08 · Collateral and liens

**Does the recovery estimate reflect competing claims on each asset?** Review security agreements, lien searches, asset exclusions and valuation dates. Confirm priority with counsel and identify assets unavailable to unsecured creditors.

**估計回收金額時，是否已反映各項資產上的其他債權？** 審查擔保契約、擔保權查詢結果、排除資產及估價日。向律師確認順位，辨識無擔保債權人無法受償的資產。

`wse-high-yield.collateral`

<a name="09"></a>

## 09 · Covenants and leakage

**Has the analyst measured how much additional debt or value transfer the documents permit?** Read the indenture and amendments. Recalculate ratio tests and unused allowances for liens, dividends, asset transfers and new borrowing.

**分析師是否已估算契約允許新增多少債務或移轉多少價值？** 查閱債券契約及修訂。重算比率測試結果及設定擔保、發放股利、移轉資產與新增借款的剩餘額度。

`wse-high-yield.covenants`

<a name="10"></a>

## 10 · Downside and recovery

**Is the estimated recovery range defensible under a stressed operating scenario?** Stress margins and refinancing costs. Allocate stressed asset values by entity and priority after costs. Reconcile guarantees to avoid double recovery.

**在營運壓力情境下，估計的回收區間有依據嗎？** 測試利潤率下滑及再融資成本上升的影響。扣除成本後，按法人與順位分配壓力情境下的資產價值。核對保證，避免重複計入回收款。

`wse-high-yield.recovery`

<a name="11"></a>

## 11 · Price and call risk

**Does the quoted return reflect the settlement cost and the issuer’s redemption options?** Verify the quote date, accrued interest, fees, payment schedule and call prices. Recalculate yields to maturity and permitted calls, then identify the lowest yield.

**報價所示報酬是否反映交割成本及發行人的提前贖回權？** 確認報價日、應計利息、費用、付款時程及贖回價格。重算到期殖利率及各可提前贖回日的殖利率，找出最低值。

`wse-high-yield.price`

<a name="12"></a>

## 12 · Portfolio capacity and exit

**Can the portfolio absorb this position and exit within its limits under stress?** Compare position size, concentration and stressed loss to the mandate. Inspect recent trades, executable bids, transfer restrictions and time to sell.

**投資組合能承擔這筆部位，並在壓力情境下依限額要求退出嗎？** 將部位規模、集中度及壓力情境損失與投資授權核對。查閱近期成交、可執行買價、轉讓限制及出售所需時間。

`wse-high-yield.exit`
