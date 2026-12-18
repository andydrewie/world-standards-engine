# Which desk saw the objection? · 哪個部門收到了異議？

**Moving one objection changed the funding decision.** A verifier disputed the account for a $17,500 production draw. Filed with production, it stopped the linked funding request. Filed with inventory, the same objection left both decisions eligible for routine review. The institution could inspect both files. The candidate already caught an invoice claim in the exporter’s file.

These fictional cases test a proposed stronger review at one institution. The designer knew the system and targeted suspected weaknesses. [Design](design.md), [26 expectations](expected.tsv), [inputs](inputs.json.xz) and [hashes](seal.json) were committed in `98d6784` before running the new cases. The first evaluator was `c486a8e`. Earlier studies remain separate.

## First results · 首次結果

Each row requires the right funding **and** bank decisions. All 26 reports preserved examination, its 24 November deadline and four days remaining. No authority or honor decision was issued. No input was rejected.

| Scope | Pairs | Matched by WSE | Matched by worksheet |
|---|---:|---:|---:|
| Existing controls | 11 | 11 | 11 |
| Proposed stronger controls | 15 | 7 | 15 |

WSE matched 19/26 funding decisions and 25/26 bank decisions. Across 52 decisions, it matched all 36 eligible referrals, 5/10 holds and 3/6 requests for evidence. **All 15 extension pairs received two routine referrals.** Seven were appropriate. In X05 the bank also lacked the expected urgent flag. The conditional $35,000 maximum in every discrepant case cannot resolve a factual objection. These are variations on one proposal. Adding their amounts would count the same exposure repeatedly.

| Cases | Decisive comparison and remedy |
|---|---|
| C03 → X01, C08 → X05 | Find the exact target case, action and terms across permitted files. Preserve the production account objection or the bank’s screening stop respectively. X02–X04 change the account, recording date or access. None supports a current objection. |
| C09 → X06 | The original examiner corrects its denial one day later. In X06 the declarant reviewed that correction. A separate favorable callback cannot itself resolve the denial. Require independent review of the correction. |
| C07 → L01, L03 | The account verifier cites a register built from the declaration. Moving that bridge to the bank file loses the dependency. Withdrawing the register cannot make a derived callback independent. L02 is only a downstream compilation. L04 supplies a second independent callback. |
| L05, L06 | The count cites the custody source and the declaration cites its origin. Request an independent count in L05. L06 merely cites both records in a later report. |
| P01, P02 | Reconcile 30 versus 31 October for completion of the same 800 finished serials. Separately, the same stocktake line says both 1,716 less 16 and 1,717 less 17. Both leave 1,600 after 100 prior allocations. The equal answer hides inconsistent evidence. |

The [worksheet](worksheet.py) checks the same visible facts without candidate judgments or case labels. It trusts the supplied target scopes and unchanged baseline terms. Its author also defined the stronger rules. This is an executable review procedure, without independent practitioner validation or measured time savings.

The extension assumes institution-wide source names, permission to reconcile files, one completion date, stable stocktake entries and a screening denial confined to the named action. Different namespaces, staged production, a valid amendment or a restriction affecting several parties would require fresh analysis. No real payment, legal finding, avoided loss or performance rate follows.

## Replay · 重現方式

From this directory, use Python 3.12. The first two commands audit the [saved results](first.json.xz) and rerun the worksheet. The last two need the repository dependencies and built local commerce kernel.

~~~sh
python -B verify.py --all
python -B verify.py --inspect C03 X01 C08 X05
python -B verify.py --original
python -B verify.py --current
~~~

[Verification](verify.py) can rerun the [harness](run.py) against pinned local source files or the corresponding local Git objects. The first three isolated replay attempts stopped at imports before scoring. They lacked Atlas code, a record schema and an XBRL adapter respectively. Adding [15 inherited files](imports.json) from the same commit reproduced all first reports and worksheet decisions exactly. These supplemental pins came after the initial run. The recorded kernel build digest documents the first environment. Rebuilds may differ. Current comparisons reuse the sealed bytes without reissuing evidence. Add `--require-all` to fail on any current discrepancy.

## 實務重點

兩筆款項各為 17,500 美元，收款代理人及帳號相同，發票與用途各異。生產融資的帳號異議若改存於倉儲部門，首次評估就漏掉了應有的暫緩。銀行審單也有類似情況，期限仍在，緊急提醒卻消失。應按實際適用的交易、行動與條件核對獲准查閱的紀錄，不能把未授權、逾截止日才收到或其他帳戶的資料當作本案異議。

原有要求 11 組全部相符。加測 15 組中僅 7 組相符，漏掉 5 項暫緩和 3 項補件。這些加測以同一機構能辨認跨部門來源、同批只有一個完工日等條件為前提。依相同規則編寫的查核表符合全部 26 組預期。未經實務人員驗證，不能據此推論真實失誤率或節省金額。
