# What was knowable on a given day?

[繁體中文](zh-Hant.md) · [Case study](../NVIDIA.md) · [Run locally](../../../docs/COMMERCE.md) · [Check the clock](../replay-audit/README.md)

**Try 9 April 2025.** A later public filing describes a notice that mattered to the exporter that day. Who could see it? Move to 15 April. What became public? Which questions still require a particular order?

~~~sh
python -m wse.commerce history --date 2025-04-09 --actor exporter --mode A --brief en
python -m wse.commerce history --date 2025-04-09 --actor exporter --mode B --brief en
python -m wse.commerce history --date 2025-04-15 --since 2025-04-09 --actor observer --mode B --brief en
python -m wse.commerce matrix --date 2025-04-09 > desks.json
python -m wse.commerce map --date 2025-04-15 --lane upstream --brief en
~~~

The [filing](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000082/nvda-20250409.htm) describes the 9 April licensing notice and a 14 April communication about duration. The receiving desk can reconsider covered acts then. The public record shows that estimate of the charge only on 15 April US time. Giving the exporter the filing's estimate six days early would introduce hindsight.

## Four conditions, six roles

The [view](../../../wse/commerce/history.py) pairs each information condition with an exporter, supplier, distributor, financier, issuing authority or outside observer. The role determines the question and limits of the reconstruction. No desk receives another party's private books.

| Condition | Historical reconstruction | Separate synthetic test |
| --- | --- | --- |
| A · Conventional | Public record, plus a documented direct instruction for its sender or recipient. A competent team can record the same facts. | Conventional file and explicit rules. A [second worksheet](../counterfactual-test/) can read *each* condition. |
| B · Public only | Public material even for the exporter's view. | May identify a question but lacks the private file. |
| C · Authorized | Retains applicable direct knowledge. Shows what the responsible holder should ask for. A request for a contract does not supply one. | Adds specified bilateral observations at their usable dates. |
| D · Network hypothesis | No assumed early sharing, surveillance, knowledge of an unidentified customer or fictional right to cancel. | Adds selected earlier or additional receipts under the modeled grants. It can still miss a hidden change. |

The only early direct items in [the mapping](../../../wse/commerce/desk.py) are the instructions dated 26 August 2022, 23 October 2023 and 9 and 14 April 2025. We reconstruct them from the issuer's reports. The actual notices are absent. Receipt within the company, effective date, business unit knowledge and public disclosure remain distinct. In the synthetic trial additional observations are design choices. Compare the same facts before attributing any information advantage to software.

## What is in a replay?

* The [chronology](../nvidia/README.md) has 78 events. Each early instruction is a limited statement. The code separately constructs public items, calculations, tables, hearing exchanges, [clock conversions](../replay-audit/clocks.tsv), [translated briefs](briefs.tsv), actions and missing evidence. Suggested questions are editorial interpretations. The earliest selected prompt cannot tell us when management learned something.
* The [graph](../../../wse/commerce/ecosystem.py) contains 382 observations. There are 105 [upstream](../nv-upstream/), 108 [downstream](../nv-downstream/), 61 [finance](../nv-finance/), 39 [controls](../nv-controls/), 20 [environmental](../nv-environment/), 23 [objections and comparisons](../nv-critique/) and 26 [supplemental entries](../nv-findings/ecosystem.json). These sets overlap the chronology. A named capability can be documented while its application to a given order remains unknown.
* The 231 URL strings and 232 distinct byte digests yield 179 **overlap groups**. The grouping joins shared URLs, source roots, hashes and explicit [aliases](overlap.json) only among visible observations. It can recognize translations with a common source. One group can contain several claims. Separate groups may share a hidden input. Neither count measures independence. Use observation IDs for stable references.
* Examine eight different roles on the same lot. A billing address does not establish the contractual buyer, controlling owner, actual consignee, equipment owner, operator, authorized compute user or economic beneficiary. See [the role review](../roletrial/) for what someone with more documents can test.
* Date filters are for research. A person with the offline edition can inspect later rows, run a retrospective matrix and view external sources. Real systems must gate source files, derivatives, logs, comparisons and disclosures. See the [recipient study](../disclosure-test/).

## When a later account changes the interpretation

Move from **27 August 2025** to **13 January 2026**. A sales disclosure about one customer is now comparable with what NVIDIA told SEC staff about the market for H20. The reply predates the sales disclosure. The [daily dissemination index](../edgar-clock/) puts the reply in the public record 166 days after the company submitted it. The number of sales and the repeatability of that demand remain unknown.

Move to **12 May 2026**. A proxy statement now documents that management had a product-specific contingency in March 2025. The committee could reset stretch targets. The [outcome calculation](../option-falsification/) holds performance fixed. The same payout caps apply under both sets of targets. No right to cancel a purchase follows from a compensation plan. Compare [edition 6](explicit-receipt-6.json) and its [source list](explicit-receipt-6.lock) to reproduce the earlier coverage.

## What an existing team could already check

At the April 2025 cutoff, compare the [publisher accounts](../desk-counterevidence/findings.md) of an allocation record (FD-021) and optional support reporting (FD-022). The information belongs to different parties. A cooperative operator might reconcile them already. Ask for a narrow answer about the asset and period under review. A system serial, workload identifier and account each mean something different. Fleet Intelligence enters on its own clock.

This edition uses the publisher revision or the timestamp on a later distributed copy. It adds a conservative receipt bound, which can be **later than actual availability**. For example the 2025 support terms enter this edition on 14 December 2026. The sensitivity analysis in the source note also credits the stated earlier edition. Compare [edition 7](explicit-receipt-7.json) with its [source list](explicit-receipt-7.lock) for the previous file.

## Reproduce or challenge

~~~sh
python -m research.commerce.replay.check --check
python -m research.commerce.replay.words
python -m unittest tests.commerce.test_history
(cd research/commerce/replay-audit && python3 -I -B check.py --integrated)
~~~

[Edition 8](current.json) covers 319 graph boundary days, including dates before the review interval, and **314 × 6 × 4 = 7,536** dated desk views. The interval runs 1 January 2022 to 17 December 2026. There are 174 public-change dates in the audit. The computed boundary set, independent clock probes and saved browser's 184 selected dates have different denominators. No particular H20 order or avoided dollar amount was identified.

**Failure retained.** The [first structural test](date-only.json) suggested date leakage was zero. Reading the prose uncovered 34 candidate strings containing future judgments. We removed later comparisons from earlier views and checked the words as well as the dates. See the [corrected structural run](results.json), [old receipts](explicit-receipt-5.lock), [v5 wording](explicit-receipt-5.tsv), [current input hashes](lock.json) and [calendar challenge](../replay-audit/). A finite phrase check cannot guarantee the absence of hindsight.

The April filing at 17:22:59 New York was already 16 April at 05:22:59 in Taipei and Singapore. In 23 of 26 checked NVIDIA accessions an Asian desk's local acceptance date differed by a day. A theoretical day of notice can be a few waking hours or no business time. No simulation should book a saving without a usable right, timely exercise and a defensible net alternative.
