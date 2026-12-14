# Two suppliers, one foundry · 兩家供應商，同一座晶圓廠

**The second bid gives us another seller. Would it keep Line 7 running if the foundry stopped?** Both suppliers list `fab-07`. Ask for evidence of another qualified site and its capacity before counting the second bid as a backup.

**多一家供應商，就能在晶圓廠停工時維持七號線運轉嗎？** 兩家廠商都列出 `fab-07`。先請供應商提出另一座合格廠區與可用產能的佐證，再判斷能否當作備援。

The [fictional mandate](../../research/atlas/intent.json) separates what the company values from what a reviewer can establish. A company may want to honor delivery commitments and lower absolute net emissions as electricity use grows. A sponsor can state both aims. To test an aim, choose a measurable condition, a boundary and evidence, such as [electricity and emissions](sustainability-environment.md#wse-wse-electricity-and-emissions).

[模擬決策目的](../../research/atlas/intent.json)將企業價值與審查結果分列。企業可以同時要求如期交貨、在用電量增加時降低淨排放總量。若要查核，仍需指定可衡量的條件、邊界與佐證，例如[用電與排放](sustainability-environment.md#wse-wse-electricity-and-emissions)。

## Run the example · 執行範例

After [local setup](../../README.md#run-the-engine), run from the repository root. All example identities, links and dates are illustrative.<br>
依[本機安裝說明](../../README.zh-Hant.md#在本機執行)完成設定後，請在專案根目錄執行。身分、關係與日期均為模擬資料。

~~~sh
python -m wse.atlas start \
  --source nist-sp-1326 \
  --proposal 'Second supplier' \
  --entity 'Example Co' \
  --site 'Line 7' --period 2027 \
  --action-date 2027-01-01 \
  --intent \
  research/atlas/intent.json \
  > supplier-review.json
python -m wse.atlas assess \
  supplier-review.json \
  --cutoff 2026-12-14
~~~

**Read `decisionBrief` first.** The five [NIST SP 1326](software-hardware-supply-chain.md#wse-nist-sp-1326) questions are unresolved. The supplier declarations identify one shared resource. The person reviewing `nist-sp-1326.tiers` must still examine the upstream records. A completed investigation can uncover a real concentration risk.

**先看 `decisionBrief`。** 五項查核仍待釐清。兩份申報指向同一項資源，審查者仍須查看上游紀錄。即使完成調查，供應集中風險仍可能存在。

| Section · 欄位 | What to look for · 判讀重點 |
| --- | --- |
| `intent` | Purpose, objective, version and declaration date · 目的、目標、版本及聲明日 |
| `authority` | Sponsor’s declared decision owner and basis. Execution stays disabled. · 決策者及所稱授權依據，系統無執行權。 |
| `compliance` | Finding counts, questions needing follow-up and manual sources · 查核結果分布、待辦與人工查閱項目 |
| `integrity` | Packet digest and conflicting answers. Authenticity needs independent evidence. · 案件摘要值及矛盾紀錄，真偽須另查。 |
| `resilience` | Resource IDs shared across suppliers and the references behind them · 供應商共用的資源代碼與出處 |
| `economics` | Sponsor’s preference for comparing eligible options · 比較合格選項時的偏好 |
| `stewardship` | Values and people affected · 企業價值與受影響者 |
| `adaptability` | Sponsor’s trigger for a new review · 發起人指定的重審條件 |

**For your own proposal**, copy the example to a private `intent.json` and replace its contents. Use consistent lowercase IDs with digits and hyphens. A shared dependency requires the same `kind` and `resource` across distinct supplier IDs. Use an empty `dependencies` array if you lack a map. Gaps and aliases can hide links. Independence always requires separate review.

**實際使用時**，請複製為私有的 `intent.json`，替換所有範例資料。代碼統一使用小寫英文字母、數字與連字號。只有不同供應商列出相同的 `kind` 與 `resource` 才會顯示共同依賴。無資料時請將 `dependencies` 留為空陣列。漏列或別名可能掩蓋關聯，獨立性須另行確認。

Use [the picker](https://andydrewie.github.io/world-standards-engine/standards/?task=dependencies) to choose sources or replace `--source nist-sp-1326` with `--task dependencies` for the entire list. The task selects sources. The optional `--intent` file supplies the links to compare. Keep it locally with the packet. Never commit confidential identities or account details.

[查找來源](https://andydrewie.github.io/world-standards-engine/standards/?task=dependencies&lang=zh-Hant)可逐項選取，或改用 `--task dependencies` 選取整組。加上 `--intent` 才會比對自填的關係。檔案與案件留在本機，切勿將機密身分或帳戶資料提交到版本庫。

With a mandate, the source packet and result use version 2. Each assertion binds to that full mandate. Keep the original packet and start a new one for changed intent. For changed evidence under the same mandate, [append a dated review and compare cutoffs](usage.md). The core decision brief and the original version 1 source review remain available.

提供決策目的檔案時，來源案件及結果使用第 2 版。每筆審查均綁定整份檔案。若目的變更，保留原檔另建案件。若只有佐證改變，請[新增有日期的紀錄，再比較兩個時點](usage.md)。原有決策摘要和第 1 版來源審查仍可使用。
