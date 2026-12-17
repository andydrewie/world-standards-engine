# Findings and retests

17 December 2026 UTC · [Main study](README.md) · [Test suite](../../../tests/commerce/test_operations.py)

The [agreement](protocol.md) and [named labels](challenge.csv) were frozen locally before implementing the candidate. Their hashes appear in [results.json](results.json) and are checked by [study.py](study.py). The source hashes below record the state tested at discovery. Interim files were local development copies. The procedure preserves each wrong outcome and a way to test the corrected behavior. It does not reconstruct the deleted interim versions or establish independent preregistration.

## 1 · A hash over the wrong statement

First candidate, 10:44 UTC, SHA-256 `49ad7411acd45fb07a90afae3d182e132f4f093ea74353949fb24f95dfdc84e8`. All 31 original cases agreed. Three further examples **wrongly returned supported**. Each should stay open.

| Reproducer from `example` | Why the result failed |
| --- | --- |
| `copied` with declaration `id` changed to `DECL-09` | The original declaration ID ceased to be recognized as the source of the purportedly independent freight calculation. |
| `aligned` with `issuer` changed to `NEW-ISSUER` | The observations were accepted for the replacement claimant. |
| `aligned` with product `roots` set to `["OBS-ELECTRICITY"]` and the mock opinion reissued | A reference to the electricity observation appeared to supply independent product data. |

Treat all support from that development copy as unreliable. Every observation now links to a digest over the specific declaration and carries separately identified raw sources. The statement reviewed includes the link. Candidate `2fc640baf5abc42605bf7b221084cae9d0bece12406aad0c2c145eadee0870c9` returned **open for all three**, the original 31 still agreed and the fixture was regenerated. A party able to rewrite both the statement and review can still rewrite the digest. Verification of origin and authority remains external.

## 2 · The displayed precision matters

The first exact XML comparison failed on cell E153 in [the UK workbook](SOURCES.md#uk-freight-reproduction). The stored value `1.2659999999999999E-2` differs from the displayed `0.01266`. At full serialized precision, the single-tonne sea total minus road total is **−1.0172 × 10⁻¹⁴ kg**. Only the second collision, using UK factors, depends on their stated five-place representation. The 220 kg counterexample uses exact integers.

The repaired check pins the publisher file, checks the raw representations of all eight numbers and confirms their `0.00000` formats before comparing the rounded factors. The authorized workbook replay then passed. The default offline replay checks the retained five-place factors. A different workbook fingerprint fails the optional check and requires fresh reconciliation.

## 3 · Three adverse comparisons concealed by broad repeats

At 10:58 UTC, the `2fc640…` candidate returned **open instead of conflict** for three further cases. Make a copy of a row, give it observation and opinion IDs `OBS-2` and `OP-2`, replace its single interval as below, set `review.covers` to `statement_id(row)` and append it alongside the first record.

| Variant | Repeated reading | What remains impossible |
| --- | --- | --- |
| `tension` | Electricity [11,800,000, 12,001,000] Wh | Both readings together allow no more than 11,988,000 Wh. |
| `product-gap` | Product [7,500, 8,000] g CO₂e | The original lower limit of 7,651 still exceeds the claim's upper limit. |
| `yield-limit` | Accepted yield [7,900, 8,100] basis points | The original upper limit of 7,999 still caps output below 800. |

The old calculation used the full span of both observations for every decision. The repaired test checks the shared feasible region for impossibility and requires support to survive each observation's uncertainty. It never treats a repeat as an independent confidence gain. The same three cases now produce **conflict in both input orders**. Two overlaps near the boundary, `meter-error` and `near-touch` with narrower readings, remain open.

## 4 · Five source references with missing or dependent content

Also on `2fc640…`, changing the aligned meter's single root to each of `RAW-`, `RAW-UNKNOWN`, `RAW-NONE`, `RAW-ASSEMBLY-A` and `RAW-DECL-08` and refreshing the mock opinion gave **five erroneous supported results**. The raw prefix had hidden blanks, unresolved labels and matches to the declaration. The repair checks the suffix and compares raw and unprefixed identities. Tests also cover this path through a product report. This cannot resolve aliases or prove which record an identifier actually denotes.

The retest version of the evaluator, SHA-256 `8607e97a1c17c341ce30697a83db444da70b5c394dea2102d82fcca3e557365b`, restores open results on those five references. All 31 frozen labels, 648 full files, 16,848 comparisons and 11,016 fresh omission replays still match [the retained output](results.json). These supplementary examples were found during exploration. Do not add them to the original denominator.

## Deliberate failures outside the premise

The [meter experiment](meters.md) retains a false reassurance and a false challenge when the true error lies outside an asserted bound. Reissuing a mock opinion cannot fix that defect. Recheck or withhold the instrument and its dependents. A stronger reviewer or a testing laboratory would have to validate the physical premise. No real operation or customer file used an interim result.
