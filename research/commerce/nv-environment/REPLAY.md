# Reproduce the environmental evidence tests

[Interpretation](README.md) · [繁體中文摘要](zh-Hant.md) · [Primary sources](SOURCES.md) · [Receipts](sources.json)

This directory is an independent research calculation. Its inputs are published observations and explicitly constructed cases. No production eligibility, transfer, financial or legal decision uses its output. The document checks record the study’s own comparison with source files. Accounting, legal, scientific and site-specific conclusions still require competent independent review.

## Run without a network

From this directory, using Python 3.11 or later, run

```sh
python -B verify.py
python -B study.py | cmp - results.json
```

The second line uses the standard Unix comparison utility. The first command also checks the recalculated JSON as data. The local tests use only Python’s standard library. Neither command requests a network connection, sends data or writes to the case records. To regenerate the derived [results](results.json) and [source index](SOURCES.md) after changing inputs, use `python -B study.py --write` in a working copy. The [bilingual observations](ecosystem.json) are curated separately and checked against their source receipts.

The local verification checks the shape and consistency of the register, the 20 observations, the complete period matrix, the two repeated differences, the FY2023 change by component, matching percentages, site-case physical consistency, exclusion of unavailable inputs, parity with a conventional formula, the paired legal examples, the sensitivity and cost comparisons, and constructed allocation and counter tests. It does **not** open the publishers’ documents. A consistent local package could still contain a transcription or interpretation error.

## Check with original documents

The 48 selected records total 80,959,404 bytes, including 31 PDFs. They were retrieved over HTTPS on 17 December 2026 from 11:30:50 to 11:52:00 UTC. The register links the publishers’ records and records what was used. The documents themselves remain with their respective publishers. Under the applicable access conditions, save original HTTP response bodies under the `file` names in [sources.json](sources.json), outside this directory. Compare with the listed size and SHA-256. HTML, a company submissions index and redirected documents can change even when the visible facts appear identical.

The source checks were run on CPython 3.12.14 with PyMuPDF 1.26.6 using MuPDF 1.26.11. In an environment with that PDF reader available, replace the example directory below with the local location of the reference files.

```sh
python -B verify.py --annual-only /path/to/reports
python -B verify.py --documents /path/to/records
```

These are alternative runs. The first needs only the six NVIDIA annual reports named `NV-2021.pdf` through `NV-2026.pdf` totaling 27,693,592 bytes. It checks their hashes, lengths, PDF page counts and 240 table values. The second requires the entire set. It checks all native hashes and lengths, PDF page counts, the same annual values, selected questionnaire, reporting and method anchors, two product summaries, four U.S. EPA sector rows and seven SEC filing dates by accession and primary document name. It does not re-perform assurance, validate a supplier’s methodology or infer a signature’s authenticity. An exact byte match identifies the captured version under the trust placed in the receipts.

A source that changed should get its own dated receipt. Keep the old receipt and state which earlier analysis relied on it. If only the mutable SEC index has changed, the annual-only check remains available. A reader with a different document can still inspect the public version at the listed page, recording the difference rather than describing it as an exact replay.

### Recorded outcome on 17 December 2026

| Scope | Outcome |
| --- | --- |
| Local checks and byte comparison of regenerated results | Passed with 48 receipts, 20 bilingual observations, 15 period comparisons, two constructed cohorts, 16 sites, 32 paired legal cases per evidence condition, nine allocation tests and seven counter tests |
| Six annual PDFs | All six files matched and all 240 reported or aggregated cells agreed with the original column locations |
| Complete source run | All 48 bodies matched the captured lengths and SHA-256 values. All selected comparisons passed. |
| External practitioner review or access to actual operating records | No such conclusion or input is available here. |

## What is measured

### Publication chronology

- `issuerDate` gives the document’s printed as-of, response, signature, reporting, article or event date at the precision supported. The SEC annual and quarterly dates are period ends. The short H20 and voting reports use event dates. For a dated corporate report this field can refer to a statement in the report rather than publication. The question under review determines which clock matters.
- `publicBy` gives the conservative day admitted in this historical replay. The `publicBasis` explains why. It may be much later than actual first publication. A day-end public cutoff cannot establish what was known earlier that day. SEC dates follow the filing day, and TSMC annual filing dates follow its investor index. Product summary dates use the latest day in the year identified by NVIDIA and linked in its dated article. The available text of revised articles is used only from the stated update. Otherwise retrieval is the upper bound when first availability is unverified.
- `retrieved` is UTC. A server modification header is recorded where present, independently of public availability. `root` groups references with common subject data. Distinct labels cannot establish independent measurements. For example, a recast comparison column can inherit much of an earlier report even though its edition has a separate root. No count of files or references represents the weight of evidence.
- The index includes four NVIDIA climate questionnaires for 2020–23 and one water questionnaire for 2023. Later CDP response content was not established. The corpus is a bounded selection of inspectable primary records. Other channels, editions, jurisdictions and private reports could yield different evidence. An omitted answer cannot establish that no response exists.

### Annual data

[Inventory](inventory.csv) keeps every focal fiscal year 2021–26 and its available prior comparisons within the same six-year window. `edition` identifies the report and `period` the represented fiscal year. A diagonal value is the focal year in the retrieved edition. We have no archive proving the first uploaded bytes were identical.

Twelve emissions columns give Scope 1, market and location Scope 2, the displayed upstream Scope 3 total and categories 1 to 8, in metric tonnes CO₂e. The categories are purchased goods and services, capital goods, fuel- and energy-related activities, upstream transportation and distribution, operational waste, business travel, commuting and upstream leased assets. The four other quantities are non-renewable electricity, reported renewable electricity including generation, the printed matching percentage and total energy including non-electric sources. Energy quantities are MWh. The FY2026 assertion uses “clean” for the matched percentage. The annual indicators use “renewable.”

The PDF reader uses the horizontal center of each fiscal-year header and reads numeric cells in that column. It treats a superscript in FY2025 as a footnote and uses the aligned totals where rows are absent. FY2021 reports combined renewable electricity, with on-site solar separately identified. Later editions add purchased and generated renewable electricity for this column. The parser checks these derived cells against the transcribed values. An early alignment attempt counted a missing numeric chemicals entry for FY2021 and FY2022 in the FY2023 report. Anchoring to the final subtotal rows fixed the reader. The three pages implicated in the FY2021 discrepancy were inspected visually. The two early assurance statements are image-based and were also read visually.

All percentage changes use 100 × (new − old) ÷ old. Figures in [results.json](results.json) retain four decimal places for ratios and three for the sector spending examples. The paper rounds separately for display. Program calculations use integer quantities and Python decimal arithmetic. Whole percentage matching comparisons use the nearest integer. The difference between the two Scope 2 presentations is reported separately from any physical savings.

### Stress tests and counterexamples

- [Parameters](parameters.json) distinguishes attributed product, foundry and EPA data from analyst-selected stress ranges, labor assumptions, two toy cohorts and a toy power pool. The EPA coefficients are reported in their published columns even where rounding prevents equality. The board stress test varies the two footprints oppositely and also varies relative effective time. The implied energy-independent work calculation uses 1,000 grams per kg, 1,000 petaflops per exaflop and 365 days per year. Equivalent full-rate years supply no operational duration finding.
- [Sites](sites.csv) is deliberately balanced and constructed by the study author. It is neither a random sample nor an independent prediction benchmark. The checker uses `truth_active`, `actual_w`, `actual_aux` and `actual_other` only to define truth and check synthetic consistency. It checks the admitted meters against active count × actual watts × hours plus unrelated consumption less additional supply, using 1,000 Wh per kWh. Blank fields represent unknowns. The adverse control uses any visible grid figure, including a copied estimate and a mismatched period, and ignores the rest. A withheld value is never admitted to it.
- In B there are no operating records. C and D differ in the quality or completeness of the additional evidence in selected cases. Independent count checks are common to C and D. A is a same-input conventional comparator, implemented as an algebraically equivalent decimal formula. A literal spreadsheet can use `Q × h × W / 1000 + L > G + A + u` after checking admissibility and missing fields. In this formula A denotes the alternative energy supply bound. All required operating hours, loads and quality flags are assumptions. No historical availability or consent is implied.
- The legal examples pair each site with two different hypothetical legal decisions while holding physical evidence fixed. An energy-only rule produces the same decision in both worlds. One false result per pair is a mathematical consequence of that construction. No connection to the prevalence of restricted cases in any population is assumed.
- [Contractual instruments](instruments.csv) test permission, known competing allocation, total quantity, exclusive rate, retirement, period and market under the stated simplified contract. [GPU counters](counters.csv) take endpoints in millijoules, with a divisor of 3,600,000 mJ per Wh. No device access is performed. The scripts are specific to the declared examples and are unsuitable for accepting untrusted transaction packets.
- Labor and delay arithmetic covers only incremental checks beyond the independent count review. The one case-day assumption per incremental challenge does not imply that every transaction must be held or that parallel cases add calendar days. No private prices, setup costs, behavioral response, observed delays or loss probabilities were supplied.

For scientific use, preserve an independent adjudication of each new operating claim, a preregistered deadline, the permissions, the entire source population including refusals and the same evidence for each comparator. Reassess usefulness only after measuring changed actions, corrections, delays and full costs.
