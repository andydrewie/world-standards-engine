# World Standards Engine

**Before committing to a business decision, find out what applies, which options remain open, and what evidence could change the answer.** World Standards Engine connects laws, standards, contracts and internal policies across jurisdictions. It uses XBRL for business assertions, retains the native evidence and runs the decision rules in Lean.

[Run the explorer](#run-the-engine) · [Review the evidence](cases/change/README.md) · [Coverage](COVERAGE.md) · [Verification](STATUS.md) · [Draft PR #2](https://github.com/andydrewie/world-standards-engine/pull/2)

## Can we change a cleaning fluid before a fab trial?

A supplier offers a new formulation, **R2**, for a Taiwan pilot on 15 January 2027. Its estimated first-month cost is NT$60,000 below the current option. The supplier approval report matches the revision. The safety sheet on file covers an earlier mixture, and the customer has yet to consent.

**Keep R1 for now.** On 15 December, the correct safety sheet and written consent make R2 the preferred option. On 18 December, a controller mismatch rules it out and puts R1 back on top.

![Three hypothetical December 2026 assessments for the same trial. On the 12th keep R1 at NT$220,000. On the 15th the sheet and consent make R2 eligible at NT$160,000. On the 18th the changed firmware digest blocks R2, so keep R1.](runs/2026-12-12-change/timeline.svg)

This is a **fictional transaction**. TSMC and UMC supply two public reference profiles. Their reports describe different supplier and substance checks. The scenario supplies the trial, composition, private terms, equipment, approvals and prices. The comparison covers estimated remediation and a possible premium. Downtime, lost yield and real company savings remain unknown. [Why this decision](docs/research/decision-landscape.md) · [Three snapshots for each profile](runs/2026-12-12-change/replay.json)

![Live English decision explorer showing R2 under review, R1 as the lowest-cost eligible option and reserve B1 as the fastest option.](runs/2026-12-12-change/change-overview-desktop.png)

**Try it.** Select **15 December**, then reduce **Stock days** to **3**. Only the reserve lot arrives in time. Reset and compare the two profiles with an undisclosed short-chain PFAS declaration. Select **Whole site readiness** to see why a pilot check cannot authorize production.

<details>
<summary>繁體中文 · 查看手機版的方案比較與證據</summary>

本案例以公開資料作為參照，採購、廠區與報價均為假設。調整證據日期或庫存天數，重新比較合格方案。點選查核項目即可查看原始條文、判讀與證據。

<img width="350" alt="Traditional Chinese comparison of estimated first-month costs on a phone" src="runs/2026-12-12-change/change-options-mobile-zh-Hant.png">
<img width="350" alt="Traditional Chinese mobile safety sheet trace with statutory evidence" src="runs/2026-12-12-change/change-source-mobile-zh-Hant.png">

[下載案例摘要](runs/2026-12-12-change/tsmc-controller-zh-Hant.md)

</details>

## Follow one finding

1. **Read the source.** Taiwan’s [hazard communication rules, Articles 12–14 and 17](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=N0060054) distinguish supplier provision from the employer’s duty to make safety data available to workers.
2. **Check the exception.** Under [Article 14](docs/research/chemical-safety.md), certain mixtures at different concentrations may share a sheet. A reviewer needs evidence of the same chemical type, hazardous constituents, use and hazards, with the different names listed. An older revision alone leaves the question open.
3. **Inspect the result.** Find `tw.change.sheet` in the [rule file](cases/change/rules.json) and [intake brief](runs/2026-12-12-change/umc-intake.md). The [compiled evaluator](engine/Wse/Wire.lean) receives scoped evidence. A later controller mismatch affects a separate internal requirement even after the sheet fits.
4. **Challenge it.** Compare the [independently fixed cases](research/enterprise/critical-v1.json), [observed scores](runs/2026-12-12-change/score.json) and [proof boundaries](engine/README.md#which-changes-can-enter-the-cost-comparison). Lean checks eligibility properties. It cannot authenticate evidence or approve an interpretation.

## Run the engine

Use Python 3.12 and [Elan](https://lean-lang.org/install/) for [Lean 4.24.0](lean-toolchain). For a fresh checkout, run the following. If you already have this branch, start at the virtual environment step in the repository root.

```sh
git clone --branch codex/enterprise-change https://github.com/andydrewie/world-standards-engine.git
cd world-standards-engine
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
lake build Wse wse-eval
python -m apps.explorer.server --port 3000
```

Open [the change review](http://127.0.0.1:3000/change). The first run needs no private filings, external service or API key. Use **Export** for the decision brief, full JSON record or Arelle-validated xBRL-JSON and its local taxonomy.

For the same evaluation from a second terminal in the activated environment, run

```sh
python -m wse.change --request '{"company":"umc","knowledge":"2026-12-15"}' \
  --brief /tmp/eco17-umc.md --xbrl /tmp/eco17/report.json > /tmp/eco17-result.json
python -m tests.benchmark.change
python -m operations.change_replay
```

[Full verification and dependencies](docs/REPOSITORY_SETUP.md#processor-and-test-modes) · [Native and XBRL mappings](cases/change/evidence/README.md) · [Migration](docs/MIGRATION.md) · [Run records](runs/2026-12-12-change/README.md)

## A connected enterprise

Taiwan is the first market. [The nine-jurisdiction network](cases/taiwan/network/README.md) keeps Japan, South Korea, China, Vietnam, Australia, Singapore, the United States and the European Union in view. Some routes run rules, others provide evidence or research context. The [17-domain map](catalog/domains.json) and [generated coverage](COVERAGE.md) identify the differences.

| Open locally | Questions you can investigate |
| --- | --- |
| [Change review](http://127.0.0.1:3000/change) | Can a supplier, formulation and controller combination meet the selected pilot checks? |
| [Company workspace](http://127.0.0.1:3000/taiwan) | Which issuer obligations, financial and sustainability facts, assurance opinions, acquisition approvals, building permissions or Japan installation conditions apply? |
| [Other decisions](http://127.0.0.1:3000/) | How do product changes, customer terms, data processing, market rules and U.S. annual reporting interact? The reporting case needs [issued taxonomies](adapters/issued_reporting/README.md). |

## Rights and source material

**Research use.** No practitioner has approved these results for operational reliance. Taiwan reporting gate T4 remains partial. It needs [official date-matched edition designations](cases/taiwan/law/edition-verification-requirements.json). The earlier [UMC assurance finding](runs/2026-12-11-taiwan-enterprise-closure/README.md) remains blocked for the selected ISO 14064-1:2018 request because the opinion names GHG Protocol inventory criteria.

The project-wide license is undecided. Publisher, taxonomy and third-party terms apply separately. [Source rights](docs/SOURCES.md) · [Prior closure dependencies](research/releases/taiwan-enterprise-closure-dependencies.json) · [Charter](CHARTER.md) · [Architecture](ARCHITECTURE.md) · [Contribution guide](docs/IMPLEMENTATION.md)
