# World Standards Engine

World Standards Engine evaluates business proposals against selected laws, standards, contracts and internal policies. Run it locally to trace each finding to its evidence. When a proposal changes, teams and agents can see which findings still hold, what needs review and who should act.

[Standards](docs/standards/README.md) · [Run locally](#run-the-engine) · [Agent interface](docs/decision-brief-v1.json) · [Sample output](runs/chain/brief.json) · [繁體中文](README.zh-Hant.md)

[▶ Watch in HD · 59.4 s](https://andydrewie.github.io/world-standards-engine/before/landscape.mp4) · [Phone edition](https://andydrewie.github.io/world-standards-engine/before/portrait-en.mp4) · [Captioned download](https://raw.githubusercontent.com/andydrewie/world-standards-engine/7adc9ea6cf35372f9f341c2193c3b9c82fa82bac/before/landscape-en.mp4) · [Film notes](media/sign/README.md)

<a href="https://andydrewie.github.io/world-standards-engine/before/landscape.mp4">
  <picture>
    <source media="(max-width: 560px) and (orientation: portrait) and (pointer: coarse) and (hover: none)" srcset="media/before/posters/portrait.jpg">
    <img width="100%" src="media/before/posters/landscape.jpg" alt="Play Before You Say Yes in English, landscape, 59.4 seconds.">
  </picture>
</a>

## What applies to this decision?

**A buyer accepts the site. Did it accept the new process?** In the [worked review](research/atlas/line-7.json), the revision approval is withdrawn. The site acceptance still holds. The financial reporting and privacy findings stay exactly where they were.

[**Browse all 17 domains**](docs/standards/README.md) · [Offline browser](docs/standards/WSE.html) · [Build a review](docs/standards/usage.md) · [Source records](catalog/atlas/) · [Research limits](research/atlas/README.md)

<!-- atlas-count -->
**833 entries** across standards, laws, buyer terms, guidance and 18 WSE templates. **188** have **356 evidence questions**. The other **645** are for source lookup. The [decision rule registry](COVERAGE.md) is counted separately.
<!-- /atlas-count -->

| Decision | Sources to examine |
| --- | --- |
| What belongs in this report? | [GRI](docs/standards/corporate-governance.md#wse-gri-2), [ISSB IFRS S1](docs/standards/sustainability-environment.md#wse-ifrs-s1) and [S2](docs/standards/sustainability-environment.md#wse-ifrs-s2), [CSRD and ESRS](docs/standards/sustainability-environment.md#wse-eu-csrd), [GHG Protocol](docs/standards/sustainability-environment.md) |
| Can we book the cost and defend it in an audit? | [IASB accounting standards, including IAS 16 and IFRS 15](docs/standards/financial-accounting.md), [ISA, PCAOB and IESBA](docs/standards/assurance-ethics.md), [tax and XBRL reporting](docs/standards/tax-regulatory-reporting.md) |
| What must a listed company disclose? | [US GAAP](docs/standards/financial-accounting.md#wse-us-asc-606), [SEC Regulation S-K](docs/standards/cybersecurity-ot.md#wse-sec-sk-106), [SOX §404](docs/standards/assurance-ethics.md#wse-sox-404), [TWSE](docs/standards/sustainability-environment.md#wse-market-twse) and [local adoption](COVERAGE.md#verification-and-open-boundaries) |
| Who can approve the investment? | [Governance, COSO and anti-bribery controls](docs/standards/corporate-governance.md), [Basel, FATF and payments](docs/standards/payments-financial-crime.md) |
| Can we send customer data to this provider? | [GDPR](docs/standards/privacy-data.md#wse-eu-gdpr), [NIS2, DORA and NIST](docs/standards/cybersecurity-ot.md), [EU AI Act and AI RMF](docs/standards/ai-systems.md) |
| Can this supplier or build change? | [Apple and materials restrictions](docs/standards/materials-circularity.md), [TSMC, software provenance and CRA](docs/standards/software-hardware-supply-chain.md), [ISO 9001 and automotive quality](docs/standards/product-safety-quality.md) |
| Can this line start and ship? | [SEMI and facility conditions](docs/standards/facilities-local-operations.md), [RBA and labor rights](docs/standards/labor-human-rights.md), [customs, export controls and CBAM](docs/standards/trade-export-sanctions.md) |
| What survives a change of plan? | [Contracts, IP and competition](docs/standards/contracts-ip-competition.md), [operational resilience](docs/standards/continuity-commercial-viability.md), [internal policies and business priorities](docs/standards/templates.md) |

Reviewers decide which editions and terms apply. WSE checks their dated records for scope, conflicts and withdrawals. A preference for a lower price cannot supply missing buyer consent. A reference-only entry leaves an open question.

<details>
<summary>See existing workflows with their own decision rules</summary>

Reviewers select the policy and confirm which edition, jurisdiction and terms apply. [Lean 4](engine/README.md) evaluates the modeled rules. [XBRL](adapters/company_ixbrl/README.md) keeps reported facts tied to the right entity, period and unit. [Coverage](COVERAGE.md) lists the checks and limits of each workflow.

| Source and edition | What WSE checks |
| --- | --- |
| NIST [SP 800-53 Rev. 5 and CSF 2.0](cases/decision/policy.json) | Match isolation tests and integrity evidence to the proposed equipment and software build. [Compare the source controls](wse/standards.py). |
| Apple [Regulated Substances Specification 069-0135-N](research/chain/product.md) | Check whether qualification and buyer consent cover the proposed material change under the [order policy](cases/chain/policy.json). |
| Apple [Supplier Code and Standards v5, GHG §6](research/decision/apple/requirements.md) | Compare eligible renewable electricity with global manufacturing demand for Apple products over the same period. [Buyer policy](cases/decision/buyer.json). |
| [ISO 14064-1:2018 and 14064-3:2019](docs/SCOPE.md#exactly-what-is-assessed) | Compare each verification opinion with the Scope 1 claim, including entity, period, sites, amount, inventory criteria and procedure. [Technical fit and reliance](research/scope/interface.md) are separate findings. |
| Taiwan FSC [asset acquisition rules, 24 July 2025](cases/investigations/corporate-governance-tw-related-party/README.md) | Identify appraisal, approval and disclosure prerequisites for selected related-party purchases of real estate or equipment by a Taiwanese public company. |

</details>

### When a source changes

NIST’s OSCAL releases [v1.5.0](research/decision/prior-catalog.json) and [v1.6.0](research/decision/catalog-check.json) contain identical wording for all three statements WSE tracks. The surrounding record for `ID.RA-09` changed. Compare `textSha256` and `controlSha256` in the two files.

Both catalog files changed, so WSE flags **isolation testing** and **build integrity** for [source review](docs/DECISION.md#has-the-equipment-standard-changed). Recovery testing comes from a separate WSE policy and stays outside this source review. A reviewer decides whether to revise the policy. Keep the original packet and matching source revision to reproduce an assessment.

## Run the engine

Install Git, Bash, Python 3.12 and [Elan](https://lean-lang.org/install/). The shallow clone skips earlier releases. The first run installs pinned dependencies in a virtual environment, builds the Lean executables and prints the interface as JSON.

~~~sh
git clone --depth 1 https://github.com/andydrewie/world-standards-engine.git
cd world-standards-engine
./scripts/review --brief --describe
~~~

**Review your own records** with `./scripts/review --decision`. Open [the local workspace](http://127.0.0.1:8765/reviews/) to enter a proposal, record dated findings with source references and compare revisions. Save before leaving. Files are unencrypted. The [public site](https://andydrewie.github.io/world-standards-engine/reviews/) serves prepared reviews only.

**Check the current NIST release** against the [pinned controls](research/decision/control-pins.json). This downloads public catalogs. Review packets stay local. A later release can yield a different result.

~~~sh
.venv/bin/python -m wse.standards --latest
~~~

The catalog command exits with code 1 when a changed or unavailable catalog requires review. Inspect `reviewChecks` in the JSON.

## CLI and JSON

Inspect the [JSON field guide](docs/decision-brief-v1.json) before installing. It mirrors `--brief --describe`. Replay the [supply order test fixture](runs/chain/change.json) or substitute a saved order.

~~~sh
./scripts/review --brief supply - < runs/chain/change.json > brief.json
~~~

In the [retained result](runs/chain/brief.json), `changes.revised` contains `consent`. The same question now has a different answer. An approval that covers only the original material calls for follow-up. A refusal changes `handoff` to `hold-proposal`. A system that tracks only the number of open tasks would miss that change.

The [integration contract](docs/EXECUTIVE.md#integration-contract) covers supply orders, buyer claims, equipment, design inputs and trial extensions. The default output is one bilingual `decision-brief/1` object. **Exit code 0 means the evaluation ran successfully.** Read `handoff` before routing work.

- `seek-evidence` identifies unresolved questions. `hold-proposal` indicates an adverse finding.
- `reassess` means the packet contains later records outside the cutoff. `human-review` means the proposal is ready for a person to review. The CLI takes no external action.
- `tasks` lists owners and evidence requests. `changes` distinguishes newly supported checks from those removed from scope. [Keep the native packet](docs/DECISION_HISTORY.md) for replay.

## Evaluation and verification

- **XBRL.** [Arelle](adapters/company_ixbrl/README.md) processes selected Form 20-F filings with entity, period, unit, dimensions and accuracy. The [Scope 1 import](adapters/scope_xbrl/README.md) accepts a separate WSE xBRL-JSON profile. [CycloneDX 1.6](adapters/native/README.md) and reviewed documents retain their native evidence references.
- **Lean 4.** The [evaluator](engine/Wse/Semantics.lean) runs modeled rules. In the [evidence resolver](engine/Wse/BoardEvidence.lean), a [checked theorem](engine/Wse/BoardProofs.lean#L106-L115) shows that adding records first recorded after the cutoff preserves the earlier assessment. Run `python3 engine/check_board.py` after setup to audit the proof targets.
- **Python and human review.** [Python adapters](ARCHITECTURE.md) bind inputs, calculate costs and prepare the brief. People judge applicability, evidence quality and authority to act. Proofs cover the stated properties of the model. They cannot authenticate a document or authorize a commitment.

[Setup and verification](docs/REPOSITORY_SETUP.md) · [Source rights](docs/SOURCES.md) · [Status](STATUS.md) · [Charter](CHARTER.md) · [Contribute](AGENTS.md) · [Lean U.S. Law reference](docs/media/landing/README.md#the-anchor-is-lean-us-law)

Research software. No project-wide license has been selected.
