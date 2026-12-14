# World Standards Engine

World Standards Engine evaluates business proposals against selected laws, standards, contracts and internal policies. Run it locally to trace each finding to its evidence. When a proposal changes, teams and agents can see which findings still hold, what needs review and who should act.

[Coverage](COVERAGE.md) · [Run locally](#run-the-engine) · [Agent interface](docs/decision-brief-v1.json) · [Sample output](runs/chain/brief.json) · [繁體中文](README.zh-Hant.md)

<a href="https://andydrewie.github.io/world-standards-engine/before/">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="media/before/posters/landscape.jpg">
    <source media="(max-width: 560px) and (orientation: portrait) and (pointer: coarse) and (hover: none)" srcset="media/sign/previews/portrait-en.webp">
    <img width="100%" src="media/sign/previews/landscape-en.webp" alt="Before You Say Yes. A director pauses over a budget when the buyer’s approval covers a different revision. Play the film with sound.">
  </picture>
</a>

[Before You Say Yes · 59.4 s](media/sign/README.md) · [Published film with sound](https://andydrewie.github.io/world-standards-engine/before/) · [國語版](https://andydrewie.github.io/world-standards-engine/before/?lang=zh-Hant&audio=cmn)

## Sources and implemented checks

Reviewers select the policy and confirm which edition, jurisdiction and terms apply. [Lean 4](engine/README.md) evaluates the modeled rules. [XBRL](adapters/company_ixbrl/README.md) keeps reported facts tied to the right entity, period and unit. [Coverage](COVERAGE.md) lists the checks and limits of each workflow.

| Source and edition | What WSE checks |
| --- | --- |
| NIST [SP 800-53 Rev. 5 and CSF 2.0](cases/decision/policy.json) | Match isolation tests and integrity evidence to the proposed equipment and software build. [Compare the source controls](wse/standards.py). |
| Apple [Regulated Substances Specification 069-0135-N](research/chain/product.md) | Check whether qualification and buyer consent cover the proposed material change under the [order policy](cases/chain/policy.json). |
| Apple [Supplier Code and Standards v5, GHG §6](research/decision/apple/requirements.md) | Compare eligible renewable electricity with global manufacturing demand for Apple products over the same period. [Buyer policy](cases/decision/buyer.json). |
| [ISO 14064-1:2018 and 14064-3:2019](docs/SCOPE.md#exactly-what-is-assessed) | Compare each verification opinion with the Scope 1 claim, including entity, period, sites, amount, inventory criteria and procedure. [Technical fit and reliance](research/scope/interface.md) are separate findings. |
| Taiwan FSC [asset acquisition rules, 24 July 2025](cases/investigations/corporate-governance-tw-related-party/README.md) | Identify appraisal, approval and disclosure prerequisites for selected related-party purchases of real estate or equipment by a Taiwanese public company. |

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
