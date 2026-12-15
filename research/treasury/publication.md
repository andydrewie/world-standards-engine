# Reconstructing a changed payment · 重建收款人變更審查

15 December 2026 · [Try ten cases](https://andydrewie.github.io/world-standards-engine/treasury/) · [中文版](https://andydrewie.github.io/world-standards-engine/treasury/zh-Hant.html) · [Visual Atlas](../../docs/atlas/README.md) · [Study index](README.md)

**What must the next reviewer know?** A supplier names a different payee. Five of twelve earlier checks still have support. The buyer then raises the advance to USD 50,000 against USD 60,000 already outstanding. The USD 100,000 gross limit blocks payment even while fourteen other questions are open. Changing the transfer to USD 40,000 clears that excess. The new recipient still needs verification.

## Reading the record

| Question | Evidence a reader can inspect |
| --- | --- |
| What runs today? | [The local application](../../docs/TREASURY.md) checks supplied assertions against an invented buyer policy. The [published examples](examples/) let readers inspect the same frozen records without sending data. A separate [receiver](receiver/) compares a saved file with a dated register. |
| Which rules were fixed first? | [Acceptance](acceptance.md), [decision log](decisions.md), [scope inventory](inventory.json), [hardening](hardening.md) and [four Lean properties](../../engine/check_treasury.py). The proofs concern modeled routing. They cannot authenticate a supplier, account or assertion. |
| What failed? | [Original and corrected runs](replication/) preserve misrouted reviews, rewritten histories and malformed transfers. The [development log](queue.md) records a language switch that could revive the wrong referral. |
| Does institutional intent change the answer? | In [six pairs](mandates/), tighter limits added reasons to hold in all six and changed the next step in four. Inspect 12 paired observations and 288 further variations. [See the comparison](../../docs/atlas/README.md#mandates). |
| Could the measurements themselves be wrong? | [Scorer and observations](field/) reproduce five failed probes out of 40 initially and none out of 56 after revision. The public scorer evaluates saved observations. It does not run the original spreadsheets. |
| What is still conjecture? | [The four ambitions](../../docs/JUDGMENT.md) and [institutional memory](../../docs/atlas/README.md#memory) describe a research direction. These experiments cannot establish adoption, time saved, profitable use or reduced losses. |

**Keep the disagreement.** The first 79 cases matched all next steps but only 73 complete judgments on each interface. The later interpretation explains six differences. It leaves the first score intact. In a separate replacement test, nine of thirteen ineligible histories reached referral before correction. Existing records and their later corrections belong together. The studies overlap. Do not add their denominators.

### Verification

Run from the repository root with Python 3.12. The first group checks committed evidence without a compiled evaluator. See the [setup](../../docs/REPOSITORY_SETUP.md) for live replay and browser checks.

~~~sh
sha256sum -c research/treasury/acceptance.sha256
python -m research.treasury.examples.check
python -m research.treasury.replication.verify
python -I research/treasury/mandates/verify.py
python research/treasury/field/score.py
python -m apps.atlas.build --check
~~~

~~~sh
lake build Wse wse-eval wse-evidence wse-treasury
python -m research.treasury.replication.verify --live
python -m unittest research.treasury.mandates.test_mandates
python -m research.treasury.field.training
python -m tests.treasury.check_public
python -m tests.atlas.check_visual
~~~

Historical replay of earlier revisions needs the Git history described in [replication](replication/). A different build can change binary digests. Keep the archived hashes and consult each method before comparing results. The website shows the fictional files together for practice. A real receiver would need an independently controlled register.

### Preservation boundary

The original [assessment](validation.md) and acceptance terms describe the local evaluation at the time. The subsequent public release preserves that history. It adds the synthetic fixtures, comparison logic, failure evidence, bilingual reading views and reproducible checks. Private working directories, machine logs, earlier staff forms, workbook internals and redundant delivery archives stay outside the release. [Practice cards](field/cards.md) can be inspected without them. No human trial or payment took place. The website never accepts customer files.

## 繁體中文

**接手者要知道什麼？** 供應商改指定收款人後，原有十二項查核中仍有五項具備佐證。若已有六萬美元未結清，再預付五萬，總額即超過十萬美元上限一萬美元。其餘十四項即使尚待查證，也必須先暫緩。降為四萬可排除超限問題，仍須核實新收款人的資料。

- [十個公開範例](examples/)可檢視固定輸入、結果及交接紀錄。[本機工具](../../docs/TREASURY.md#繁體中文)才會重新計算。送交人工審查不代表核准，更不會付款。
- [首次比對](replication/)的 79 個案例中，下一步皆相符，完整判斷僅 73 個相符。另一次測試有 13 份不合格紀錄，其中 9 份誤送人工審查。保留首次失敗與修正結果，才能查明差異。
- [董事會限額實驗](mandates/#繁體中文)的六組案例均新增暫緩理由，其中四組改變下一步。[評分方法](field/)可用公開觀測值重算，原試算表與工作底稿另行保留。
- [圖解導覽](../../docs/atlas/README.zh-Hant.md)區分已實作、實驗模型與研究假說。所有付款資料均屬模擬，未使用客戶機密資料，也沒有真人試行或節省工時的實證。
