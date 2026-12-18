# Could these records describe one batch of 800 boards?

**Hold this fictional purchase if the seller dates completion after the depot received all 800 boards.** An internally consistent custody chain can still contradict the production file. Ask the maker and depot to reconcile the completion log, full serial range, dispatch and receipt. Separately, an apparent shortage of one stack survives a second copy of its count. Ask for the underlying stocktake and a distinct allocation line before treating a renamed lot as additional material.

This is a local AC-8 research convention dated 17 December 2026. All goods, dates, entities and errors are synthetic. No inference of misconduct, compliance, authenticity, title, real semiconductor specifications or manufacturing origin follows. Practitioner review is pending.

## What changed

The original [component evaluator](../../../wse/commerce/components.py) at `5d3f133c8b0068fc89bdd2b3d20300d249ae4736` had SHA-256 `80a16af540af73eb9a3b4fc2ea5ac4b89cdcb0938d82ab44892a4cabf511b620`. The [reproduction tests](../../../tests/commerce/test_joint_production.py) include the second tester's constructions and further variants. The table records observed failures and current responses. Earlier support on the affected facts should be discarded.

| Change to the fixture | Earlier result | Current response |
| --- | --- | --- |
| Production on 14 November, journal and count recorded on 15 November | Human review, despite receipt on 13 November | Both component findings conflict. The chain retains its separate supported state. |
| Copy the short STACK lot, rename the lot and observations and update both lot scopes | 3,198 counted, human review | 1,599 counted once. One short. Hold. |
| Use the output identifier `LOT-08` for the consumed stack lot | Human review | Circular lot conflict even on an advance with no custody records. |
| A current, scoped negative site qualification accompanies the short lot | Hold, with no computed shortage | Hold for conflict and retain the one-unit shortage. |
| The certificate cites the physical count as its source | Component supported | Ask for independent certification. The quantity remains visible. |

### Two clocks and one production claim

The [custody exercise](../trace/README.md) uses the same staged goods. This exercise treats commissioning as an observation of **finished** boards. Preassigned serial labels, work in progress, partial deliveries and rework would require a different convention. The application compares only review-visible observations known by the cutoff and dated no later than both their recording and the action. It matches product, lot, quantity and the entire serial range, 30101–30900 here. Commissioning also requires the production site and the same source and recipient.

The reported completion on 31 October can precede commissioning on 10 November, dispatch on 11 November and receipt on 13 November. A strictly later completion contradicts any earlier matching event. Same-day records leave the sequence unresolved. The chronology uses event dates even when documents arrive later. The separate custody check owns transfer gaps, holder, seals and observation defects.

A matched [plant declaration](record.md) claims October production. A completion on 1 November could still precede every custody event. The two submitted production accounts nevertheless need reconciliation, even if readings are missing. This opens a question. It cannot override a shortage. The operating profile bounds starts and accepted output. The component bill applies per **finished assembly**. Whether a rejected start consumes the same parts or permits recovery is unspecified. Inferring a second bill for rejected starts would require engineering evidence.

### Counting units once

The bill requires one die and two stacks per accepted board. For each submitted lot, match the independently issued declaration and physical count to input lot, part, source site, output lot and order. Both records must cover the production day, be recorded on or after it, and be available by review. Compare gross receipts, rejects and prior allocations individually. The short case gives **1,716 − 16 − 101 = 1,599 stacks** against 1,600 required. A separate site certificate must match part and source site and cover production. A wrong site cannot disqualify this site. Neither a missing certificate nor an adverse one changes the subtraction.

Count sources must identify **individual stocktake entries**. For each part, identical count source and identical gross, rejected and previously committed quantities identify one measurement. Another declaration, certificate, observation or input lot label cannot partition it. If a document has several equal lines, obtain distinct stable entry references and their allocation history. This policy can undercount genuine stock when a document identifier is too coarse.

For each part, connect matched allocations that share a quantity record, source or upstream reference, including indirect links. Common issuers or site certificates alone do not merge different counts. Within each connected group, retain the largest net count for `independentlyCounted` and sum distinct measurements for `possibleMaximum`. Add the bounds across groups. Use `balances` for totals. Multiple graph claims can remain visible with the same `overlapGroup` for investigation.

This interval is conditional. Suppose each net count describes an actual set of usable units, all possible overlaps are declared and the duplicate convention is valid. A union contains its largest member and has size at most the sum. Disconnected groups are then disjoint. The lower bound may be loose when one record links otherwise separate lines. With two possibly overlapping counts of 800 and 799, the interval is [800, 1,599]. The exact shortage is unknown, yet even the maximum leaves `shortageAtLeast` equal to one. Two genuinely separate entries of 800 each can reach 1,600. An incomplete quantity ledger leaves `possibleMaximum` and both shortage fields null. The review remains open unless another issue warrants a hold.

### Independent evidence and common reports

The [engine](../../../wse/commerce/engine.py) supplies its internal operations result for the same cutoff and action. Only admitted observations and opinions can connect component records. The check follows named parents through current scoped records, recognizes observation, instrument and opinion identifiers and compares raw references with and without one `RAW-` prefix. Cycles or common upstream sources cannot supply independent quantity confirmation. Certification is checked against both sides. Visible disagreements remain conflicts even if the accounts are linked.

If the count cites `OBS-MATERIALS` and the declaration cites that observation's `RAW-MATERIALS`, there is one underlying source. By contrast, separate stocktake and journal entries can both feed a downstream report. A common later compilation alone cannot make those underlying entries depend on each other. `sharedOperations` lists overlaps for the reviewer. This method follows declared identifiers. It cannot discover undeclared common ownership, misleading aliases, invented roots or collusion. Different names alone cannot establish real independence.

### Scope and revision limits

The optional `board-sourcing/1` input stays optional. An absent annex gives no component conclusion. An explicitly empty one leaves both findings open. A fresh packet alone cannot reveal what disappeared. With both revisions available, `compare` lists the removed checks and preserves a previously unresolved stop.

The revision tests exposed two more ways an adverse result could disappear. One replacement changed the disqualifying certificate and short count under the same observation IDs. Another moved completion back to 31 October while keeping the November custody evidence. The repaired comparison retains both stops. It also retains a date conflict for the same order and lot if the custody events are rewritten to 16, 17 and 19 November instead. Read the comparison's handoff and `unresolvedHistory` alongside the current findings.

These paired checks cannot establish a complete correction history across every extension. They require a trusted earlier packet. Keep the original records, their independently retained fingerprints and evidence of any correction, withdrawal or substitution. Recomputing a digest over a rewritten file cannot authenticate the earlier account.

The method `joint-production/1` changes the assessment basis without changing the wire version. The local Lean kernel evaluates date eligibility and final routing. The Python code implements the cross-record comparisons, source graph and numerical bounds. These are regression-tested engineering judgments. No formal proof or external validation of these premises is claimed.

## Replay

Run from the repository root with the existing commerce environment, Python 3.12 and the built `wse-commerce` executable.

~~~sh
python -m unittest discover -s tests/commerce -p test_joint_production.py -v
python -m unittest discover -s tests/commerce -p test_engine.py
python -m unittest discover -s tests/commerce -p test_operations.py
~~~

The three runs passed 16, 9 and 14 tests respectively. One control checks all 8³ = 512 assignments of three abstract units to three claims with an exact copy added in each case. Each actual union size lay within the reported bounds under complete overlap disclosure. This is a finite synthetic check. It gives no field error rate.

## 繁體中文摘要

同一批 800 塊板若在 11 月 13 日已全數入庫，卻填報 11 月 14 日才完工，應暫緩提案並核對完工、序號及交接紀錄。本例假設啟用序號時成品已存在。若只是預先編號，須另查實際完工時間。

每塊板需兩個堆疊零件。1,716 個扣除 16 個不合格品及已分配的 101 個，只剩 1,599 個，仍差一個。同一盤點紀錄更換批號後不能再加一次。兩筆紀錄若可能重疊，先分別計算保守數量和可能上限。上限仍不足就保留缺口。缺少盤點資料時，缺口應列為未知。核對廠址資格及保管鏈是另外兩件事。請保存舊版和更正依據，單看新檔無從得知先前刪除了哪些不利紀錄。以上均為虛構案例。
