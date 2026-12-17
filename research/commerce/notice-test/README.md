# What does a downstream receipt establish?

**Independent machine review · fictional AC-8 order · 17 December 2026**

[繁體中文摘要](#繁體中文摘要) · [Agreement](../record/receipt.md) · [Locked expectations](expectations.md) · [Original findings](first.json) · [After repair](repaired.json) · [Receipt exchanges](exchange.json)

**A careful shared docket reached the same decision as the register in all 630 daily views.** The review did uncover a narrower problem. A distributor could present an unchanged receipt from revision 1 against revision 2. The first checker accepted it. The repair distinguishes the two. The local merchant hold on revision 2 survived throughout.

This is a test of record handling under an assumed voluntary agreement. There are no real orders or signatures. Both fictional desks have separate permission to see the same merchant assessment. A referral sends the file to a person. No output authorizes action.

## What the predeclared tests found

The [plan](expectations.md) and [digest](plan.sha256) were recorded before candidate inspection. The [runner](trial.py) was written afterward. It uses the developer’s [dated exercise](../notice/design.md) to interpret scenario names and identify observable milestones. Each of eight traces covers both desks on each day from 1 through 15 December. The 240 observations overlap in time and evidence. They are not 240 transactions.

| Trace | What changed | Human referrals out of 15 days per desk |
| --- | --- | ---: |
| R01 sent | Exporter holds from 2 December. Distributor lacks delivery and seeks evidence throughout. | 0 |
| R02 delivered | Distributor also holds from 3 December. Delivery supplies no acknowledgement. | 0 |
| R03 acknowledged | Receipt acknowledged. Independent review and closure are still absent. | 0 |
| R04 complete | Both desks can refer from the 7th, after the final check. | 9 |
| R05 corrected | A scoped correction begins on the 10th. The last required check arrives on the inclusive deadline, the 15th. | 1 |
| R06 late | Moving the final check to the 16th leaves the original stop in place. | 0 |
| R07 hidden | An unreported concern changes no visible evidence. Both desks still refer from the 7th. | 9 |
| R08 merchant hold | The local end-use conflict controls even with a complete exchange. | 0 |

Neither candidate showed a discrepancy on these eight traces. Each yielded **150 holds, 52 requests for evidence and 38 human referrals**. On the deadline alone the 16 views yielded 9, 1 and 6 respectively. Replaying the first day after the last reproduced all 16 first-day results exactly. The runner separately recomputed 30 distinct dated merchant assessments and compared them against all 240 embedded results. The hidden and complete reports had identical digests in every one of the 30 corresponding views.

**Six isolated changes tested a different boundary.** The public function accepts a preidentified register but has no argument for a modified order. Three altered registers failed the integrity check. The three order changes were **unavailable through that interface**. Only the eight dated traces exercised the full public review path through a final decision. To see which substantive checks would operate, the runner separately fed each hypothetical case into the internal projection and assessment functions. This diagnostic confers no standing on the altered input. No trust record was changed.

| Test | Public result | Separate internal observation, both versions |
| --- | --- | --- |
| R09 unrelated party acknowledges | Register rejected | Acknowledgement remains open. |
| R10 quantity rises from 800 to 801 | Unavailable | Request no longer matches. Merchant also holds. |
| R11 intended user replaced by operator | Unavailable | Both request and merchant need evidence. |
| R12 only the proposal revision advances | Unavailable | Merchant is ready. The agreement still needs evidence. |
| R13 independent correction check removed | Register rejected | The original stop remains. |
| R14 correction no longer names the stop | Register rejected | The original stop remains. |

## Additional test after inspection · a receipt can fit the wrong revision

In the original program, `complete` uses revision 1 and `merchant-hold` uses revision 2. Their agreement digests differ. Both receipts named the same request, sender, recipient, purpose, action, message type and delivery day. The original comparison accepted the exact receipt in either direction. This is separate from R12, which tests whether the whole reviewed packet matches.

The [exchange test](exchange.py) uses the destination’s independently expected request. On 1 and 2 December neither side has an extract. For each of the remaining 13 days it presents each revision’s receipt to both checks. The repair gives each scope a distinct request identifier.

| Receipt accepted | Original checker | Repaired checker |
| --- | ---: | ---: |
| Own revision, same program version | 26 of 26 | 26 of 26 |
| Other revision, same program version | **26 of 26** | **0 of 26** |
| Original receipt presented to repaired checker, either destination | — | 0 of 52 |

A separate final-day sweep took each available receipt and tested it against every scenario in the other scope, across all 21 exercises. Ten of 32 presentations were accepted originally and none after repair. These comparisons overlap the daily tests. [The recorded pairs](exchange.json) preserve the original failures.

The change requires a migration decision. Even the 26 original receipts previously matched to their own revisions no longer match. A custodian would need a trusted mapping or a new review. No migration time or fee was measured. Both versions reject a spent request and wrong purpose when informed. Both still accept an exact reconstruction of the expected public fields, and a second comparison with an empty spent list. The checker cannot identify a presenter, prove that a person read the notice or spend a request. Those properties need separate controls.

## Could a good docket do as well?

The [independent docket](comparison.py) starts from the authored events and the same merchant inputs. It applies its own tests of audience, permission, arrival, task order, named correction, open stops and prior obligations. It does not call the register’s projection or disposition functions to calculate the comparison answer. This second implementation was written after inspecting the candidate and developer study. Both rely on the same synthetic source records, assumed roles, clocks and merchant engine. The result compares procedures on the supplied examples. It gives no estimate of reviewer labor or unseen mistakes.

| Population per revision | Hold | Seek evidence | Human review | Disagreements |
| --- | ---: | ---: | ---: | ---: |
| 21 exercises × 2 desks × 15 days | 272 | 276 | 82 | 0 |
| Deadline only | 18 | 16 | 8 | 0 |

The [first](docket.json) and [repaired](docket-repaired.json) daily decisions agree throughout. This larger set includes the eight predeclared traces. Four of the eight deadline referrals concern the two deliberately invisible scenarios, an undisclosed concern and an undisclosed withdrawal at both desks. Both procedures miss both facts.

A separate timing check compares the current answer against a report one or two days old in the eight original traces, using the first day at the left boundary. A one-day lag changes 15 of 240 views. Nine current holds still look like evidence requests, four current referrals still look incomplete and two still show a hold. At two days, 28 views differ. In both comparisons the only differences at commitment are two desks working on **one corrected file**. Either procedure could receive the information first. Actual delivery speed remains unmeasured.

A buyer would need evidence that the register delivers a necessary, trusted fact sooner or at lower total cost than the shared docket. Measure actual receipt, time to review, outstanding stops, reversals and work to migrate older records. The same information on the same day supplies no demonstrated decision advantage here.

## Reproduce

| Artifact | Git commit |
| --- | --- |
| Independent plan | `8106b9fff0de038fc3d9b58b404404e3249a7e87` |
| First candidate | `568502e49b9fcd309229352c80106e9091b6f427` |
| Repair | `ab28b266e1ac9a08bee7b8fa5c4e33e8e6d9d881` |

From this directory run the local result check, or add `--full` for the five fresh comparisons.

```sh
python3 -I -B check.py
python3 -I -B check.py --full
```

The first command checks [edition digests](pins.json), counts and original discrepancies. Full reproduction uses Python 3.12 with the repository dependencies, local Git history and the previously built `.lake/build/bin/wse-commerce` executable matching the recorded SHA-256. It extracts only the necessary historical files into temporary directories. The [repair runner](repeat.py) leaves the original experiment intact. Detailed local merchant data stays in memory. No external service is used.

## 繁體中文摘要

八組事先登記的情境涵蓋出口商與經銷商在 12 月 1 日至 15 日的 240 次判斷。已寄出、已送達及確認收悉各有不同意義。兩方收到停止通知後，仍須等候明確更正、獨立查核及結案覆核。若最後一步由 15 日延至 16 日，承諾日就仍須暫停。另有六個變動測試，其中三份變造紀錄在入口被拒，另三項訂單變動無法透過公開介面送入。內部診斷分開記錄。

原版會把第一版訂單的收件紀錄誤認為第二版的紀錄，反向亦然。兩版互換的 26 次測試原本都被接受，修正後均遭拒絕。同一版本正確配對的 26 次仍全數通過。不過，舊收件紀錄無法直接移用，需安排覆核或建立可信的對照。比對欄位也無法證明出示者身分或有人實際採取行動。

獨立建立的共用案件簿從相同原始事件出發，兩版各 630 次判斷均與登錄系統一致。未通報的新問題或撤回，雙方都無法察覺。沒有證據顯示新增平台能在資料相同時作出更佳判斷，也未實測人力、成本或時間效益。所有結果僅供假設情境研究，無權執行交易。
