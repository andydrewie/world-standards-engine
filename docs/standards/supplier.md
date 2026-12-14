# The certificate is active. Which plant does it cover?
# 證書有效，涵蓋哪一座廠？

**Simulated procurement review.** The buyer wants the South plant to package Cedar firmware. The supplier sends a certificate entry for the North plant. Ask the issuer for the South plant annex before relying on this certificate for the order.

**模擬採購審查。** 買方要委託南廠封裝 Cedar 韌體。供應商提供的證書附表只列出北廠。採購人員應先向發證機構索取南廠的場所附表，再判斷這張證書能否支持本次委外。

| Evidence available in December 2026 · 當時取得的佐證 | South plant · 南廠 | Certificate on 14 Dec · 12 月 14 日證書狀態 |
|---|---|---|
| 14 Dec · North entry only 僅有北廠紀錄 | Wrong site · 場所不符 | Active · 有效 |
| 15 Dec · Supplement S received 收到補充附表 S | Supported · 有佐證 | Active · 有效 |
| 16 Dec · Issuer withdraws S 發證機構撤回附表 S | Reopened · 須重查 | Active · 有效 |

Only the site finding changes. The seven other findings stay the same. The reviewer matched the holder, edition, issuer accreditation and dated status. This order asks about one date, so continuous coverage is outside its scope. Two questions still need evidence even on 15 December.

只有場所這一項改變，其餘七項維持原判斷。審查者已核對持有人、版本、發證機構的認證範圍及當日狀態。本次僅審查單日狀態，無須判定全期是否持續有效。即使在 12 月 15 日，仍有兩項待補件。

- **Procurement · 採購** — Obtain the [certificate scope and exclusions](cybersecurity-ot.md#wse-iaf-certsearch-scope) for firmware packaging at this plant. 索取驗證範圍及排除項目，確認是否涵蓋南廠的韌體封裝作業。
- **Release engineering · 發布工程** — Compare [SLSA provenance](software-hardware-supply-chain.md#wse-digital-slsa-provenance) field `runDetails.builder.id` with the required `cedar-prod`. 比對建置來源紀錄中的識別碼與發布政策指定的建置系統。

## Replay the withdrawal · 重現撤回事件

```sh
./scripts/review --atlas assess research/atlas/supplier.json \
  --cutoff 2026-12-16 --compare-from 2026-12-15
```

In `comparison.changed`, inspect `iaf-certsearch-scope.site`. The [packet](../../research/atlas/supplier.json) contains fictional reviewer statements. WSE checks their scope and dates offline. Registry verification and purchase approval remain separate.

查看 `comparison.changed` 中的 `iaf-certsearch-scope.site`。範例紀錄均為虛構，WSE 離線核對適用範圍與日期。登錄資料查證及採購核准仍須另行辦理。
