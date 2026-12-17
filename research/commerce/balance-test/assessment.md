# What shared capacity changes

17 December 2026 · independent synthetic check for one fictional line

**Both frozen versions matched all 50 expected batch decisions. A competent maintained worksheet also matched all 50.** Checking net availability for each new file separately missed four compulsory holds. This is evidence for combining known demands before review. It provides no measured advantage over a shared register with equally complete information.

The [agreement and scoring rules](scope.md), [generator](freeze.py) and [casebook](challenge.json) were sealed before candidate access. The handoffs are hold-proposal, seek-evidence and human-review. None approves shipment, executes an action or records a reservation. The artificial inputs assume scope and the extra company undertaking have been checked elsewhere. No instrument, actor, filing, buyer or outcome from a real trade is represented.

## First result and repeat

| Method on the identical core batches | Exact / 50 | Required holds correctly held / 23 | Holds routed to evidence | Holds routed to human review | Other disagreements |
|---|---:|---:|---:|---:|---:|
| Single file against full limits | 39 | 12 | 2 | 9 | 0 |
| Single file net of previous use | 46 | 19 | 0 | 4 | 0 |
| Maintained worksheet with joint demand | 50 | 23 | 0 | 0 | 0 |
| [Version 1](first.json) | 50 | 23 | 0 | 0 | 0 |
| [Version 2](second.json) | 50 | 23 | 0 | 0 | 0 |

Each version returned the expected five requests for evidence and 22 referrals for human review. No input changed between submission and return. All 55 responses per version set every operational permission to false. None recorded a reservation or restored rights after return. Eight malformed inputs in each run raised ValueError. These include duplicate entry identity, invalid chronology, a boolean quantity and a value beyond the bound. Malformed inputs and five policy questions were outside the 50 from the start.

After the primary score, [verify.py](verify.py) compared amounts for 44 batches with hand-reconciled prior usage. All 176 per-limit unit or cent calculations and 68 standalone fit flags matched per version. In six fully evidenced but broken histories the reference deliberately assigns no dependable prior amount. Both candidates held the batch and left supportedRemaining empty. A numeric subtotal in an unresolved file should never be represented as usable capacity.

## Why decisions diverge

* B11 and reversed B12. The instrument allows 13 units and 150,001 cents. A company undertaking allows 11 units and 170,000 cents. Six devices for 72,000 cents and another six for 78,000 cents each fit alone. Together they exceed the undertaking by one device with one cent left under the instrument. Both versions held the whole batch. Calling twice against an unchanged opening balance would still allow two individually eligible referrals. Neither makes the second read see the first request.
* B13 and B14. Seven plus three plus one units exactly use the tighter quantity. The three claims cost 150,002 cents, one cent above the tighter value. Lowering the last request by one cent moves the whole batch to human review. B17 shows the same one-cent risk after prior use. B11, B12, B13 and B17 account for all four disagreements with separate reviews after history. Two are permutations of one pressure point.
* B20–B24. Reserve eight units for 96,000 cents, then ship three and two at the same rate. Five shipped plus three open continue to consume eight. Cancel only the unshipped three with independent confirmation and usage becomes five. Returning two of the five cannot reinstate capacity. B28–B32 hold for incorrect sequencing, mismatched release amounts or movement reuse.
* B33–B36. A 3 June cancellation is unavailable on 6 June. On 7 June independent evidence releases the eight-unit reservation and a four-unit request fits. Substituting a copy retains the hold. A three-unit request would fit even without release, yet the copy still requires evidence. Counting a copied release as confirmed would erase the crucial distinction.
* B01, B46 and B47. An empty register and a register with an invisible omitted shipment have identical observed inputs. B01 counts once. Supply independent evidence of the missing four-unit shipment and the eight-unit batch must stop. Supply only a copy and the answer is a question. Checking arithmetic cannot establish source completeness.

The worksheet uses explicit prior totals and the same evidence and lifecycle judgments as the written key. Its tie shows that a simpler process can reproduce these decisions given that work. It does not establish how quickly a person could reconstruct a live file. The examples deliberately include small differences and paired cases. They give no independent statistical sample, time saving, financial impact or production race test.

## Preserved disagreement outside the score

X05 gives a shipment dated 31 March 2026, a line effective 1 April and a proposal on 29 June. The preliminary interpretation favored a hold. Version 1 counted the five units and 50,000 cents but referred the proposal for human review. The original contract specified action-date coverage and assumed the scope join had already been made. This left treatment of earlier history open. The question was never moved into the scored denominator.

The coordinator then explicitly required a stop for shipment history declared against this instrument outside its period. Version 2 holds X05 with shipment-outside-term.r2, suppresses supportedRemaining and preserves the reported amounts for reconciliation. This does not decide how a separately authorized opening balance or another grant should be treated. Outside policy labels and digests, the other 54 responses are unchanged. Both versions agreed with the tentative readings of X01–X04. These cover exact rational unit rates including a one-unit cross-product discrepancy masked by floating point, missing predecessor evidence and an excessive return.

## Reproduce locally

Run from this folder with Python 3.11 or newer and bytecode writes disabled. No dependency installation or network access is needed. The first command works from the preserved records alone. The second also requires a trusted local repository with both commits, the matching shared Python support and a built .lake/build/bin/wse-commerce. It loads only the named historical adapter from each commit via local git show into memory. It never switches the working tree. The original scorer uses a supplied source root and revision label. The replay wrapper checks the historical module digest and compares every result byte.

```sh
python3 -B verify.py
python3 -B verify.py --root /path/to/commerce
```

| Record | Identity |
|---|---|
| SHA-256 of [challenge manifest](SHA256SUMS) | `38a9e6229719dcf83ea14f9397c6eba857808f4e2388044451a374ca9bd78f5a` |
| Version 1 commit | `f5c2af1bd70ad123c1a89f581cfa9197c64da693` |
| Version 2 commit | `6eedd6f063d320b977cec13fc3d6ea1107f4757d` |
| Shared binary, SHA-256 | `e422abf63658d1db3dc19980d8ea2ba53e782b6e40375b15e0cf26018b01e321` |
| Version 1 result, SHA-256 | `6fcf102f603671e3a8a78c7c37673dc41f582205672d673d66fa6ee6bba4a558` |
| Version 2 result, SHA-256 | `5f9aba687de864b42e0a73df0f40f3a458c475bcbcef975663566a851b33d811` |

The [scorer](score.py) was fixed separately before the first call. Its SHA-256 is `3c259c3570561b84abd8bfdd351ef3f068c45cae68f1d3b5e6ee39ebad1bb113`. The [replay wrapper](replay.py) and secondary checks were added after the first measurement for reproducibility. Both versions reproduced byte for byte against the recorded build. A different local build is reported separately.

## 繁體中文摘要

兩版皆符合事前封存的 50 組批次判斷，其中 23 組須暫停、5 組須補證、22 組可交由人員審查。一般共用台帳在相同資料與人工核對條件下也答對 50 組。只逐案扣除先前用量會漏掉 4 組應暫停的批次，其中兩組僅交換順序。這能說明合併計算同期需求的必要，無法證明本工具優於維護良好的台帳。

例如數量上限取兩項約定中較低的 11 件，金額上限則為 150,001 美分。兩筆各 6 件的申請單獨都符合，合計金額尚餘 1 美分，數量卻多出 1 件，故整批暫停。影本不能解除既有保留，實體退貨也不會恢復額度。台帳若漏記一筆且無外部線索，運算無從辨認。

另有 5 項待釐清情境及 8 項格式錯誤，均未計入分母。X05 的出貨日早於本案文件生效日。第一版列入用量後仍轉人工審查。明定本文件期間限制後，第二版改為暫停並保留數量供查核。兩版均未授予操作權限或實際鎖定額度。結果只限於這組虛構條件。
