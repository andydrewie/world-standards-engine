# Why did 15 of 16 checks still mean hold?

[繁體中文](#買方已拒絕換料) · [Full input](../runs/chain/change.json) → [Full output](../runs/chain/brief.json) · [Compare three replies](https://andydrewie.github.io/world-standards-engine/?example=refused#executive)

**Keep A1 within its approved scope.** On fictional order RFQ 21 at site TW-41, the buyer refused the switch to packaging adhesive A2. The account lead needs fresh consent for a revised proposal.

| Evidence available in 2027 | What changed |
| --- | --- |
| [4 January](../runs/chain/change.json#L147-L152) | The buyer approved A1. |
| [12 January](../runs/chain/change.json#L313-L338) | A2 passed testing. Consent for A2 was still open. Ask the buyer. |
| [13 January](../runs/chain/change.json#L403-L412) | The reviewer recorded `consent = no`. [The brief](../runs/chain/brief.json#L46-L80) now says `hold-proposal`. |

**Trace the rule and the record separately.** [The order policy](../cases/chain/policy.json#L255-L281) cites `phone-rss` for the prior consent requirement. The dated input records the buyer’s response. The [adhesive change](../cases/chain/policy.json#L595-L597) triggers a [required check](../runs/chain/brief.json#L481-L490). Selecting extra checks can broaden review. It cannot waive consent.

The fiber calculation still holds because it excludes adhesive weight. Even written consent for A2 would send this proposal to a person for review. The agent has no permission to execute or publish.

## 買方已拒絕換料

[完整輸入](../runs/chain/change.json) → [完整輸出](../runs/chain/brief.json) · [比較三種回覆](https://andydrewie.github.io/world-standards-engine/?example=refused&lang=zh-Hant#executive)

**16 項中有 15 項有佐證，為什麼還要暫緩？** 在 TW-41 廠的模擬訂單 RFQ 21 中，買方拒絕將包裝黏著劑換成 A2。工廠只能在原核准範圍內沿用 A1。若提案有修改，客戶主管須重新徵求同意。

| 2027 年的佐證紀錄 | 判斷如何改變 |
| --- | --- |
| [1 月 4 日](../runs/chain/change.json#L147-L152) | 買方核准 A1。 |
| [1 月 12 日](../runs/chain/change.json#L313-L338) | A2 通過測試，仍須向買方確認是否同意換料。 |
| [1 月 13 日](../runs/chain/change.json#L403-L412) | 審查人員登錄買方拒絕換料（`consent = no`）。[摘要](../runs/chain/brief.json#L46-L80)改為暫緩提案（`hold-proposal`）。 |

**條款和回覆要分開查。** [訂單政策](../cases/chain/policy.json#L255-L281)引用 `phone-rss` 說明何時須事先取得書面同意。買方回覆則記在有日期的輸入檔中。[變更黏著劑](../cases/chain/policy.json#L595-L597)會觸發[必要查核](../runs/chain/brief.json#L481-L490)。自選項目可擴大審查範圍，無法豁免買方同意。

纖維重量計算排除了黏著劑，因此仍然成立。即使取得 A2 的書面同意，這份提案也只能送交人工審查。代理程式無權執行或發布。

## Inspect both files · 核對兩份檔案

Run `jq` from the repository root to match the saved assessment IDs and display the last record alongside the handoff. This reads the files without running the engine.

在專案根目錄執行 `jq`。兩份檔案的評估識別碼相符時，會一併列出最後一筆紀錄和後續處理方式。這個指令只讀取檔案，不會重新評估。

```sh
jq -es '
  .[0].steps[-1] as $step | .[1]
  | select(.assessment == $step.digest)
  | {record: $step.input.add[], answer, handoff,
     primary, owner, permissions}
' runs/chain/change.json runs/chain/brief.json
```

For [local replay](EXECUTIVE.md#headless-use), retain the input history. The brief alone cannot reconstruct it. Keep original evidence in approved storage. Matching IDs cannot authenticate a buyer’s letter.

[在本機重算](EXECUTIVE.md#使用方式)須保留輸入歷程，僅憑摘要無法還原。請將佐證原件保存在核准的儲存空間。識別碼相符也無法證明買方函件的真偽。

[Decision mandate · 決策目的與權限](standards/intent.md) · [Acquisition and bond cases · 收購與債券案例](DILIGENCE.md)
