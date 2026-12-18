# A clean balance can rest on the wrong amount

Private independent assessment • 17 December 2026 • fictional records only

**The desk check distinguished all 36 frozen decisions. A conventional worksheet supplied with the same source records could do so too.** The arithmetic balance alone agreed on only 12 because it takes the submitted allocation as an input. A team with an accurate shared register would still need a way to verify the amounts and link each movement to its evidence. This test establishes no advantage in cost, speed or accuracy over doing that carefully by other means.

## A pair that changes the decision

The [Census FAQ](https://www.census.gov/foreign-trade/regulations/ftrfaqs.pdf), pp. 7–8, illustrates a $100,000 license, a $10,000 sale, $250 of domestic freight and insurance, $10,250 of export value and $10,000 of license value. I added $170 of hypothetical foreign carriage to create a delivered invoice of $10,420. I also added prior usage, a strict no-overage mandate and ten devices. All license amounts below are independent assumptions.

| Frozen calls | USD room before batch | If charged the invoice | If charged the rounded export figure | If charged the reviewed draw |
|---|---:|---:|---:|---:|
| D01–D02, $10,000 draw | $10,000 | $420 over | $250 over | Exact fit |
| D06, $10,500 draw | $10,500 | $80 left | $250 left | Exact fit |
| D07, same draw | $10,499.99 | $79.99 left | $249.99 left | **$0.01 over** |

Both shortcuts would obstruct D01–D02 and miss the breach in D07. D08–D10 check whole-dollar reporting by rounding the combined domestic and goods amount once. The figures include a 49-cent sum and two 25-cent fractions reaching 50 cents. The authorized dollar draw retains its separate cent precision.

In D11, D16 and D35, every visible input agrees after removing the source records of units and value assigned to each leg. One carrier split really matches two proposed movements. The others shift a dollar between legs or reverse the device counts. Neither group totals nor a filing confirmation can resolve this. The commercial movement, source reference and acceptance identifier perform different jobs.

## What is genuinely measured?

The [scope](scope.md), [generator](freeze.py), [casebook](cases.json) and [scorer](score.py) were sealed before viewing the candidate. Both [first](first.json) and [second](second.json) outputs matched **19 holds, eight requests for evidence and nine human referrals**. The separate six malformed calls per version raised validation errors. Six other predeclared probes were outside the score. Changing a future receipt or future group's details produced byte-equivalent response objects to those with no such evidence. None of the returned reports granted operational permissions, a reservation or filing authority. The source-level reviewed draw appeared only on human referrals. A positive nested ledger number alone is insufficient.

In the same 36 cases, [the balance calculation](comparison.json) caught three arithmetic holds and referred the rest for review. It would miss the 16 other holds and all eight evidence gaps if used as the whole source decision. Its stated job is narrower. To see whether **any** fixed rule using fewer inputs could succeed here, I also grouped the calls by exact visible information, excluding records learned later. A deterministic rule must give identical answers within a group. Even choosing each group's most frequent correct label with hindsight yields the ceilings below.

| Information observed | Distinct observations | Most possible correct out of 36 |
|---|---:|---:|
| Normalized schedule | 6 | 21 |
| Schedule, decision minute, stage and prior references | 8 | 22 |
| Everything except constituent movements | 27 | 32 |
| Everything except each leg's units and draw | 31 | 34 |
| Everything except carrier, port and departure time per leg | 31 | 34 |
| All visible fields | 34 | 36 |

This post-score bound applies only to these paired examples. It is neither an external error rate nor a benefit estimate. Full inputs cannot detect an omitted event, authenticate a document or establish that the reviewer supplied the right grant. A merchant invoice, a reporting answer and an official balance remain distinct.

## Conventional source comparison

The [worksheet](worksheet.csv) is generated with [standard SQL and integer arithmetic](worksheet.py). It groups independent rows by parent record, compares movement quantities and cents to the register, tests duplicate references and joins the visible receipt and timing evidence. The prior-use tab is deliberately limited to these direct shipments and a separate reservation with an optional exact release. It does not operate a live ledger.

**This comparison was unblinded.** The assessor had seen the implementation, key and first results. The calculations read case inputs and use no verdict labels or candidate functions. I saved both columns before inspecting version 2 results. Both match all scored cases. The narrow column accepts the supplied deadline, checks receipt status at dispatch and relies on an authorized register current to the decision minute. The cautious column adds visible disputes at planning, tests timing and term compatibility and requests missing intraday release times. Agreement demonstrates reproducibility given the evidence and rules. Nobody timed a practitioner, obtained access to a live account or measured operational disagreements.

## Defects sought after scoring

The [16 additional probes](explore.py) and their [original](explore-first.json) and [revised](explore-second.json) outputs remain separate. Version 1 matched the narrow worksheet on these. Version 2 changed eight handoffs following the additional challenge.

* **A02–A03.** Planning legitimately needs no positive filing receipt. The original nevertheless referred files with an explicit dispute or reused confirmation already visible. Version 2 holds both.
* **A05–A09.** A split reviewed on 15 December with its last scheduled movement on 22 December still passed version 1 when the line ended on the 21st. Version 2 holds it and retains the exact-end-date control. It requests a status check after scheduled departure and holds two impossible supplied deadlines in this profile. The clock does not prove goods moved.
* **A10–A13.** Both versions retain an independent USD discrepancy despite an unresolved unit, or a device discrepancy despite an unresolved currency. Without such a discrepancy, an unsupported conversion prompts a question.
* **A04 and A14 are the two differences from the cautious worksheet.** A04's commercial record is a copy. A reviewer can reasonably ask whether its disputed receipt belongs to the sale. Version 2 stops on the recorded dispute pending resolution, which is defensible under the stricter mandate. A14's conditional worksheet shows a fit after an unclocked release while requesting its receipt time. Version 2 excludes the unverified credit. Only nine devices and $9,000 remain against ten and $10,000 requested. It retains the clock question and holds. This better preserves the known exposure until the release can be used.

The separate [eleven clock probes](clocks.py) check the revised rule. A release known at 14:20 UTC counts at 14:20. At that cutoff a 14:21 receipt, even with a changed alias and adverse flag, produces the same report as its absence. It counts at 14:21. An additional debit with no same-day minute requires evidence. A confirmed debit at the cutoff stops this batch. Two malformed minute mappings were rejected.

**Is there time to act?** In a [post-score planning comparison](comparison.py), the D03 port-value discrepancy is visible at 13:00, 60 minutes before the supplied deadline. The equally early D02 facts support review. These are independent illustrations, with no actual correction or exercise. In D28 the late citation becomes known at 14:21. That is 99 minutes before departure yet 21 minutes *after* the deadline. Later information could support reconciliation but cannot retroactively secure timely performance.

## Interpretation and reproduction

[15 CFR part 30](https://www.ecfr.gov/on/2026-12-15/title-15/part-30), §§30.1(c), 30.4(b)(2)(i)–(ii), 30.6(a)(14)–(15),(17),(19), (b)(15) and 30.28 supply the distinctions. A filer shipment reference has a nonreuse requirement. One qualifying carrier split can share an ITN across manifests. The rule also contemplates use of an original ITN data element when a new record is needed. The private anti-reuse test covers distinct new groups only and excludes corrections. Vessel filing timing is anchored to **loading**. Sailing minus 24 hours gives at most a necessary outer bound. It cannot validate earlier loading, local time, exceptions, amendments or other conditions. The exercise assumes a specific air/vessel profile, elapsed UTC windows and professional scope review. No interpretation or filing instruction for an actual shipment follows.

[Source digests and nine passage checks](sources.py) refer to retained public eCFR and Census receipts. The FAQ footer is dated 7 April 2026. Its first availability was not established. No original documents are redistributed.

Run locally from this folder with Python 3.11 or newer. The first command verifies sealed inputs, stored records, worksheet and comparisons without a checkout. The second also requires a trusted local repository, the pinned shared Python modules and a built wse-commerce. It loads the two committed adapters via local git show without checking out files. The third independently checks the retained source bytes named now30 and ftrfaq using pdftotext.

```sh
python3 -B verify.py
python3 -B verify.py --root /path/to/commerce
python3 -B verify.py --raw /path/to/retained-public-receipts
```

The [manifest](SHA256SUMS) SHA-256 is `04e2078cc5ec7c9d5f10dbe6fe72736d8144110e5e0efca04a49f9516b4e0614`. Runtime revisions are `618ee57a24ccb16010fdefc6443d54e3544bf8f3` and `f120f38e246cf73b9cb48ae961a1c2d4b1dd5e88`. [Replay](runtime.py) and [verification](verify.py) pin adapters, shared modules and outputs. Both versions reproduced byte for byte against the recorded build.

## 繁體中文摘要

兩版均答對事前封存的 36 組判斷，其中 19 組須暫停、8 組須補證、9 組可轉人工審查。事後建立的傳統工作表使用相同來源資料也能答對。工作表作者已看過程式、答案與首輪結果，這部分沒有盲測。案例證明逐筆核對的必要，尚無法證明本工具比維護良好的台帳更快或更省錢。

美國人口普查局範例的貨價為 10,000 美元，美國境內費用為 250 美元，出口申報價值為 10,250 美元，許可證對應金額為 10,000 美元。本測試另加假設的境外運費 170 美元，發票金額變為 10,420 美元。若可用額度剛好是 10,000 美元，誤用另兩個金額都會造成不必要的暫停。另一例經獨立認定須占用 10,500 美元，餘額僅 10,499.99 美元。沿用發票或出口申報價值反而漏掉一美分超額。分批運送即使總數正確，個別批次仍可能互相錯配。

另行測試發現，第一版在規劃階段忽略已知的爭議，也放行至人工審查一筆末批預定出貨晚於期限的案件。第二版修正這些情境，並保留原始結果。缺少當日確認時間的撤銷紀錄暫不回補額度。案例 D28 在離預定出發仍有 99 分鐘時才得知問題，但已晚於指定期限 21 分鐘。不得據此宣稱可以避免損失。所有識別碼均為虛構，測試不會申報、授權或鎖定額度。
