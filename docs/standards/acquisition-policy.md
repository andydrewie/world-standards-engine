# M&A due diligence for a share purchase · 股權收購盡職調查

[Evidence requests · 佐證清單](../ACQUISITION-DILIGENCE.md) · [Worked example · 操作範例](../DILIGENCE.md) · [Atlas sources · 查找來源](tasks.md#task-acquisition)

**Illustrative buyer policy, edition 1 · 14 December 2026.** In this fictional case, Harbor Capital wants to acquire control of Taiwanese chip designer Island Logic. Customer A accounted for 40% of FY2025 revenue and can terminate on a change of control. Silence leaves [06](#06) open. A refusal means the waiver condition is unmet. In either case, revisit [05](#05) assuming Customer A leaves. Even a valid waiver cannot guarantee orders.

**買方政策範例，第 1 版，2026 年 12 月 14 日。** 在此虛構案例中，Harbor Capital 擬取得臺灣晶片設計公司 Island Logic 的控制權。客戶 A 占標的公司 2025 會計年度營收的 40%，控制權變更時有權終止合約。若客戶未回覆，[第 06 項](#06) 仍待釐清。若明確拒絕放棄終止權，該條件即未滿足。兩種情況均須以失去客戶 A 的情境重估 [第 05 項](#05)。即使棄權書有效，訂單量仍無保障。

Use `--source wse-acquisition` for these questions or `--task acquisition` to include related sources in [Atlas](usage.md). Check the reporting basis and jurisdiction before applying any external source. This selection leaves Taiwan investment and merger clearance for [local counsel](../ACQUISITION-DILIGENCE.md#13).

以 `--source wse-acquisition` 選取本表，或以 `--task acquisition` 一併選入 [Atlas](usage.md) 的相關來源。引用外部資料前，請確認報導基礎及適用法域。臺灣投資及結合審查另由[當地律師](../ACQUISITION-DILIGENCE.md#13)確認。

Record applicability and supporting evidence separately for each question. Cite the reviewer, date, deal version and private document reference. Missing evidence leaves a question unresolved. A documented refusal can support a negative answer. Reassess affected assumptions when the terms change. Atlas records these judgments individually. The investment committee decides whether to bid.

逐項分別記錄適用性與佐證，註明審查者、日期、交易版本及內部文件編號。缺件時列為待查，有明確拒絕紀錄時可據以作否定判斷。條款變更後須重審受影響的假設。Atlas 逐項記錄判斷，是否出價由投資委員會決定。

<a name="01"></a>

## 01 · Ownership and title

**Can the sellers transfer the shares that give the buyer control?** Reconcile the share register, options, pledges and voting agreements. Trace beneficial owners through nominees and confirm signing authority.

**賣方能移轉足以讓買方取得控制權的股份嗎？** 核對股東名簿、選擇權、質權與表決權協議。追查代持關係背後的實質受益人，確認簽署權限。

`wse-acquisition.ownership`

<a name="02"></a>

## 02 · Quality of earnings

**Can finance reproduce recurring earnings from the accounts?** Tie monthly sales to audited statements. Test year-end shipments against acceptance, credits and collections. Substantiate each adjustment.

**財務團隊能從帳冊重算經常性盈餘嗎？** 將每月銷售額與經查核財報核對。抽查年底出貨的驗收、折讓與收款紀錄，逐項核實調整依據。

`wse-acquisition.earnings`

<a name="03"></a>

## 03 · Debt and working capital

**Does the proposed equity price account for closing debt and normal working capital?** Reconcile bank confirmations, restricted cash and payoff amounts to the price calculation. Test monthly receivables, obsolete chips and payables for omissions or double counting.

**擬議股權價格是否已反映交割時的債務及正常營運資金水準？** 將銀行函證、受限制現金及清償金額與價格試算表核對。逐月檢查應收款、呆滯晶片及應付款有無遺漏或重複計入。

`wse-acquisition.working-capital`

<a name="04"></a>

## 04 · Tax exposure

**Does the cash forecast reflect unresolved tax exposures and credit conditions?** Check open tax years, assessment notices, related-party royalties and research credit eligibility by jurisdiction.

**現金流量預測是否反映未決稅務風險與抵減條件？** 依各法域查核尚未核定年度的申報資料、核定通知、關係人權利金及研發抵減資格。

`wse-acquisition.tax`

<a name="05"></a>

## 05 · Strategic purpose and valuation

**Can the sponsor defend a bid ceiling with and without the anchor customer?** Compare buying with licensing. Show standalone cash flows, lost contribution margin, committed wafer costs and the timing and cost of synergies in both cases.

**若主要客戶留下或離開，提案人都能說明出價上限的依據嗎？** 比較收購與取得授權的方案。兩種客戶情境均須列出獨立營運現金流量、減少的邊際貢獻、已承諾的晶圓成本及綜效的時程與成本。

`wse-acquisition.valuation`

<a name="06"></a>

## 06 · Customer change of control waiver

**Has the anchor customer validly waived its right to terminate on this change of control?** Reconcile the customer’s share of revenue. Match the signed waiver to the contract, amendments, parties, transaction, effective dates and conditions. Confirm signing authority and check order commitments separately.

**主要客戶是否已有效放棄因本次控制權變更而終止合約的權利？** 核對主要客戶的營收占比。確認已簽署的棄權書與合約、修訂、當事人、本次交易、生效日期及條件相符。確認簽署權限，另查訂購承諾。

`wse-acquisition.customer`

<a name="07"></a>

## 07 · Intellectual property

**Can the target and the proposed users keep using the chip designs after closing?** Trace employee and contractor assignments. Review patent disputes and affiliate restrictions in chip block and design tool licences.

**交割後，標的公司與預定使用者能繼續使用晶片設計嗎？** 追查員工及承包商的權利讓與文件。審查專利爭議及矽智財與設計工具授權中對關係企業的限制。

`wse-acquisition.ip`

<a name="08"></a>

## 08 · AI, cybersecurity and privacy

**Is the planned use of design files and personal data supported by permissions and security controls?** Map data sent to AI providers. Check retention terms, access logs, incidents, recovery tests and authority to share data before migration.

**設計檔案及個人資料的預定用途是否具備相應授權及資安管控？** 盤點傳送給 AI 服務商的資料。移轉前查核保存條款、存取紀錄、事件、復原測試及分享權限。

`wse-acquisition.data`

<a name="09"></a>

## 09 · Continuity and quality

**Can the target maintain promised delivery and quality if its main foundry stops?** Map shared fabrication, packaging and test sites. Verify reserved capacity, yields, returns and recovery tests at qualified alternatives.

**主要晶圓代工廠停工時，標的公司能維持承諾的交期與品質嗎？** 盤點共用的晶圓製造及封測據點。核對備援廠商資格、預留產能、良率、退貨紀錄及復原測試。

`wse-acquisition.supply`

<a name="10"></a>

## 10 · Workforce and sites

**Does the operating budget cover key staff departures and site liabilities?** Review anonymized retention terms, management succession, labor disputes, leases, environmental notices and cleanup estimates.

**營運預算能因應關鍵人員離職及場址相關負債嗎？** 查閱去識別化的留才條件、管理層接班計畫、勞資爭議、租約、環保通知及整治估算。

`wse-acquisition.workforce`

<a name="11"></a>

## 11 · Integrity and disputes

**Has the buyer investigated unexplained commissions and material disputes?** Trace distributor fees to services, approvals and payees. Compare counsel’s claims summary with investigation findings and remediation records.

**買方是否已調查來源或用途不明的佣金及重大爭議？** 將經銷費用追溯到服務、核准紀錄及收款人。比對律師的爭議摘要、調查結果與改善紀錄。

`wse-acquisition.integrity`

<a name="12"></a>

## 12 · Trade controls and sanctions

**Are planned shipments and design access permitted for these recipients and uses?** Obtain counsel’s assessment of classifications, destinations, ownership screening, end uses and licence conditions for each transfer.

**就這些接收人與用途而言，擬議出貨及設計資料存取是否獲准？** 請法務逐筆評估分類、目的地、所有權篩查結果、最終用途及許可條件。

`wse-acquisition.trade`

<a name="13"></a>

## 13 · Foreign investment and competition

**Do applicable investment and merger review requirements allow closing on the proposed date?** Have local counsel check investor control, voting rights, market overlap and sales by territory against filing rules, exemptions, waiting periods and actual decisions.

**依適用的投資及結合審查要求，能在預定日期交割嗎？** 請當地律師依投資人控制關係、表決權、市場重疊及各地銷售額，查核申報規定、豁免、等待期與實際審查決定。

`wse-acquisition.clearance`

<a name="14"></a>

## 14 · Integration

**Can the integration team maintain operations from day one within the proposed budget?** Identify service owners, transition agreements, staffing and system permissions. Assign each saving a baseline, delivery date, cost and accountable owner.

**整合團隊能在預算內自交割首日起維持營運嗎？** 確認服務負責人、過渡期合約、人力與系統權限。逐項列出節省金額的比較基準、實現日期、成本及負責人。

`wse-acquisition.integration`
