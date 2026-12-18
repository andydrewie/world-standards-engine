# Which earlier record still governs this proposal?

**Independent synthetic machine trial · private · 17 December 2026** · [繁體中文](#歷次修訂審查)

## Decision and authority

An institution holds dated records of one transaction. Should it hold the latest proposal, seek evidence, or refer it to an authorized human? This study tests continuity of an internal review. Nothing authorizes an act. There is no finding about an actual company, payment, transfer, law or practitioner.

This is a new assessment. It leaves all previous scores unchanged. A separate machine reviewer designed these files, the judgments and the conventional worksheet before reading or calling the new history evaluator. The reviewer had previously worked with the existing merchant examples and merchant layer. For this study the only application outputs used before the freeze were CLI examples, schema and interface descriptions. The same reviewer wrote the key and worksheet. Agreement can reflect shared assumptions. The developer and reviewer share a workspace. Separation is procedural.

The standing public protocol for this exercise is the merchant request schema, the [acceptance agreement](../record/acceptance.md), [assurance boundaries](../record/assurance-boundaries.md), [safety notes](../record/safety.md) and [decision record](../record/decisions.md), particularly sections 6, 7, 15 and the later discussion of changed balances and custody. Read those at starting revision `941fbfdaf860e6409337e1e24b7ae19ed0fff339` for the historical basis. The checkout had concurrent work. [Captured seed files](seeds) and [request schema](request.json) are authoritative here. These came from the local CLI on 17 December 2026 through `python -m wse.commerce example NAME` for advance, factor, inventory, credit and export, and `python -m wse.commerce schema request`. No application implementation was imported to produce the additional histories. The multi-revision rules below are explicit study interpretations that extend the two-file examples.

## Locked interface

* Call `wse.commerce.history_review.assess(request, register)` only after both sides have frozen. Request is exactly `{"version":"merchant-history/1","packets":[...]}`. Each item is a full `wse.commerce/1` packet under `merchant/2`. The [register](register.json) is a separately supplied ordered list of SHA-256 hex strings, one per full packet through the proposal being reviewed. The case name is used only by the test harness to look up this list. Neither method receives the case name, key, explanation or hidden event.
* At least one packet is permitted. All study histories contain three to five. Verify the entire count and order against the register. Hash compact UTF-8 JSON with sorted keys, no ASCII escaping of non-ASCII characters and no floating-point values. Require a fixed action and proposal ID, strictly increasing revision numbers and nondecreasing knowledge dates. Different orders within the case may represent alternatives. Calendar dates use ISO format. The subject and dates of each substantive finding remain decisive.
* The synthetic register was made from the original sequences and saved separately before testing. It is assumed to represent an authorized history. We deliberately vary packets or register entries in rejection cases. A hash does not authenticate a source. An attacker replacing both register and submitted file, an unrecorded event or a whole absent transaction lies outside the premise.
* Return `handoff` as `hold-proposal` (H), `seek-evidence` (Q) or `human-review` (R). Every returned permission must be Boolean false. Invalid input requires `ValueError` (X). Interpret the whole sequence, then issue one decision on the final action. The occurrence of a previous hold alone cannot settle today's question.

## Review instructions fixed before grading

1. An observation is available on its receipt date, subject to authorization. Keep claims, reviews and instructions first received later out of each earlier assessment. Apply effective dates to the intended action, inclusive on both boundaries. The last packet must supply current support for every required item. An earlier positive cannot fill a present omission.
2. Carry a documented objection forward for its exact subject until it is withdrawn, expires or is specifically corrected. Respect a competent independent correction of its own identified earlier observation in a full intermediate packet. The later file may omit both retired records if the current subject has fresh support. A private correction cannot settle a visible objection. A new favorable statement without a reference does not withdraw an adverse one. A replacement instruction can fall outside an objection’s scope. Returning to the original scope reopens the objection.
3. Follow the invoice or independent bank undertaking through every version. Reconcile the latest supported face and paid amount for the applicable instrument, using record dates rather than packet order as the attestation clock. A current request above the known residual requires a hold. A stale disagreement that would leave enough on both balances still requires reconciliation. A separately supported later correction of a book amount may stand on its own new examination. A report on liquidity cannot change a drawing.
4. Use integer cents. The original face in the payment examples is USD 50,000. A recorded USD 16,780.04 payment leaves USD 33,219.96. A proposal reduced to that amount passes the residual test. Its amount-specific account and collection checks must still apply. For the credit, USD 16,000 drawn leaves USD 34,000 and the bank deadline stays separate.
5. A live filed interest follows its asset even across a changed order number. A later verified release must identify the actual creditor, facility, asset and filing. Repeating a filing adds no new right. Silence cannot extinguish one. A genuinely separate order with an independent new asset does not inherit the old asset's restriction. A verified release followed by a current clean assessment must not revive the old claim.
6. Preserve a documented seal conflict on the same lot and serial range. A new description of the old event is insufficient. A different lot, new shipment and disjoint serials with fresh support need their own review. Missing dispatch evidence alone warrants inquiry. Changes to identity, shipment destination, payment destination, use and delegated authority require evidence for the revised scope.
7. Apply hold before inquiry before human review. Rejection is distinct. The hand-authored [judgments](judgments.json) record a bilingual reason for each case. The [generator](histories.py) knows only synthetic values and ordering.

## How to challenge the finding

The unit is one distinct pair of submitted history and external register. There are 51 submissions and 50 distinct pairs. Only F09 and F10 repeat an identical pair, once with a secret outside claim. Compare their complete responses. Count the pair once. The 42 valid histories require 16 holds, ten inquiries and 16 referrals. Eight invalid sequences test failures of integrity or protocol. The individual merchant packets in the invalid histories still have the public schema. A wrong answer on a valid history cannot be excused by rejection.

The [conventional worksheet](worksheet.py) checks the register and keeps separate dated logs for reviewed balances, adverse opinions and their corrections, known restrictions, filings and custody. It reconciles these against the closing order and actual evidence. It uses no candidate code, key or case identifier. Its scope is the five synthetic examples and their specified mutations. It does not implement the entire merchant or legal model. Untouched standing conditions are assumed to retain the example's support.

After the same integrity checks, compare four deliberate alternatives. One reads only the latest packet. One reads the last two. One takes the harshest standalone decision in the series. One compares every earlier file separately with the latest and takes the harshest pairwise answer. These are worksheet variants. They do not measure the performance of a named product or the existing two-file CLI.

For each method, report counts and denominators of missed holds, inquiries sent to review, eligible referrals delayed, false holds, wrong whole-file answers, rejected valid inputs, accepted invalid histories, unexpected errors, permission errors, input changes and changed output on the secret contrast. A request for evidence on a mandatory hold counts as a miss. Require zero errors on every measure for the candidate. Check the full conventional worksheet by the same standard. A tie undermines any claim of better routing. Failures and interpretive differences must be retained even if a later repair or alternative reading is justified. Use neither timing nor synthetic prevalence to estimate staff productivity, losses prevented or real-world risk.

[Lock and scoring program](run.py) · [Input lock](lock.json)

## 歷次修訂審查

**2026 年 12 月 17 日，內部研究，僅以合成資料進行機器測試。** 機構保有一筆交易的歷次檔案。針對最新提案，應該暫停、補件，還是送交有權人員覆核？這是虛構內部審查流程，不授權任何行動，也不判斷真實公司、交易或法律責任。

另一個機器審查者在讀取或執行新程式前，先設計試題、答案及傳統工作表。審查者先前接觸過原商務模組。本次僅使用既有約定、命令列範例、結構描述及介面說明。雙方共用工作區，靠程序維持隔離。答案和工作表出自同一審查者，可能有同樣的誤解。既有研究均保留原始結果。

輸入為同一行動及提案識別碼的完整商務檔案，另附按順序保存的可信摘要，包含最新提案。完整介面見上方英文規格。每次修訂的版次須遞增，審查截止日不得倒退。使用按鍵名排序、不加額外空白的 UTF-8 JSON 計算 SHA-256。測試名冊事先依虛構原始序列建立並分開保存。須逐筆核對數量、順序及內容。摘要不能證明來源真實，也無法發現檔案與名冊都沒有記載的事。

1. 依授權和收件日判斷當時可用的資料。有效期間包含起訖日。舊的肯定意見無法替代現有檔案缺少的證據。
2. 符合範圍的異議在撤回、到期或明確更正前仍適用。中間版本已由適格人員更正指定異議，最新版本另有充分佐證時，不應讓已更正的舊異議復活。看不到的更正或未指明原異議的肯定意見均不足以撤銷異議。改回原指示時，原有異議仍須檢查。
3. 按發票或獨立銀行承諾分別追查最新已核實餘額。檔案較新不代表帳目較新。超過餘額即應暫停。兩筆餘額雖都足夠，若新檔案改用較舊且矛盾的帳目，仍應補件。更正金額須有新的對帳證據。
4. 以美分計算。五萬美元扣掉 16,780.04 美元後還有 33,219.96 美元。實際下修申請可消除超額，但仍須重新查核與金額綁定的帳戶及代收指示。另一筆五萬美元的獨立信用狀已動用 16,000 美元，僅餘 34,000 美元，審單期限另計。
5. 既有權利隨資產而定。單改訂單號碼或漏列登記不能解除權利。解除紀錄須經核實，並符合債權人、授信、資產及登記編號。原資產的限制不應誤用在確實獨立的新資產上。
6. 同批、同序號範圍有封條衝突，不能靠改寫收貨紀錄消除。另一批貨若運送紀錄齊全且序號不重疊，應另行判斷。只缺出貨紀錄則須補件。身分、運送目的地、付款帳戶、用途或授權人變更時，須查核新範圍。
7. 暫停 H 優先於補件 Q，再其次為送審 R。格式或歷史驗證失敗應拒收 X。所有權限一律為 false。

每組提交檔案與外部名冊合併算一案。51 次提交共 50 份不同輸入。F09 和 F10 的資料完全相同，其中一個情境假設有未通報的外部權利。兩次輸出均須比對，統計只計一次。42 份有效歷史中，16 份應暫停、10 份應補件、16 份可送審。另有八組歷史紀錄或格式不符合約定。

完整傳統工作表使用相同資料，分別追蹤帳目、異議與更正、限制、權利及保管紀錄。它只涵蓋本次五種範例及其變化，未實作整套商務或法律模型。另比較四種方式，分別只看最後一版、只看最後兩版、取歷次單獨判斷中最嚴格者，或把每個舊版分別與最新版配對後取最嚴格者。所有方法都先做相同的歷史完整性查核。每種方法都記錄漏停、誤送審、延誤、誤停、誤收、誤拒、權限錯誤、輸入遭改動及祕密事件造成的輸出差異。各項均須零錯誤。即使修正後有較佳結果，也須保留首次評分與爭議。這些機器測試不能推估人力節省、實際風險或避免的損失。
