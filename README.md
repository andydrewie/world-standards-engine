# World Standards Engine

Building a business decision engine that connects standards, laws, and evidence across jurisdictions through XBRL, explicit rules, and Lean verification.

**Current stage.** A reviewable research engine runs scoped EU, U.S., and Taiwan questions through a single Lean evaluator. The CLI and explorer use the same record, including evidence, sources, unresolved judgments, costs, and alternatives. [COVERAGE.md](COVERAGE.md) lists the exact implemented scope.

## The question this project aims to answer

> Given this organization, proposed action, evidence, markets, and date: what applies, what prevents the action, what must change, what could it cost, and which alternative best meets the stated objectives?

World Standards Engine is intended to connect financial reporting, sustainability, assurance, cybersecurity, product and supply-chain requirements, and other business domains. XBRL is a central foundation for structured business assertions and reporting. Native evidence formats retain their detail and connect through explicit mappings.

## Execute the mission

[EXECUTION.md](EXECUTION.md) is the complete Codex implementation mission. It combines the 1,000x ambition, executable architecture, source investigation, verification, failure recovery, event-driven parallel execution, and reusable public corpus requirements. Progress advances through dependencies and accepted outcomes.

[STATUS.md](STATUS.md) records the current handoff and, once implementation begins, the active branch and evidence of progress. [COVERAGE.md](COVERAGE.md) records actual capabilities.

## Read the project

| Document | Purpose |
| --- | --- |
| [Execution mission](EXECUTION.md) | Complete implementation instructions, operating doctrine, and acceptance gates. |
| [Status](STATUS.md) | Current handoff, active implementation location, and verification evidence. |
| [Charter](CHARTER.md) | Mission, full scope, users, and intended outcomes. |
| [Architecture](ARCHITECTURE.md) | Facts, evidence, rules, deterministic evaluation, formal verification, and decision outputs. |
| [Coverage](COVERAGE.md) | What exists, what is planned, and what has actually been checked. |
| [Implementation overview](docs/IMPLEMENTATION.md) | Concise index to the canonical execution mission. |
| [Source discovery](docs/SOURCES.md) | Primary-source starting points; each implementation must verify its sources and editions. |
| [Repository setup](docs/REPOSITORY_SETUP.md) | Concise GitHub description, topics, and the intended file structure. |
| [Agent instructions](AGENTS.md) | Instructions for implementation, verification, and truthful capability claims. |
| [Domain catalog](catalog/domains.json) | Machine-readable research scope across 17 business domains. |

## Intended decision flow

```mermaid
flowchart TB
    D["Proposed decision"] --> E["Evaluate explicit requirements"]
    R["Dated rules and interpretations"] --> E
    F["XBRL facts and linked evidence"] --> E
    F --> S["Cost and outcome scenarios"]
    E --> V["Validation and selected Lean proofs"]
    V --> A["Versioned decision assessment"]
    S --> A
    A --> B["Board view and structured outputs"]
    A --> C["Conditions and alternative plans"]
    C --> D
```

The CLI and application share the Python evidence bridge and the same compiled Lean evaluator. The XBRL report carries selected reportable assertions. The assessment JSON retains the richer decision and verification record.

## What a result must make explicit

- The action, entity, configuration, jurisdictions, dates, and requirements assessed.
- The source editions, interpretations, facts, and evidence used.
- Applicability, satisfaction, missing evidence, conflicting evidence, and unsupported scope as distinct states.
- The exact calculation or formal proposition checked, including its assumptions.
- Statutory limits, actual penalties, forecasts, remediation costs, and business estimates as distinct outputs.
- The conditions and alternatives available to the decision maker.

The same frozen inputs, rules, interpretations, and decision policy must reproduce the same substantive assessment. A reproducible assessment can contain unresolved questions.

## Run the engine

Use Python 3.12 and the Lean version in [lean-toolchain](lean-toolchain). Install [Elan](https://lean-lang.org/install/) so `lake` selects the pinned toolchain.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m adapters.issued_reporting provision
lake build
python -m wse --list
python -m wse formosa-inspection-release --scoped-question --xbrl-output /tmp/wse-report.json
python -m wse --validate-xbrl /tmp/wse-report.json
python -m apps.explorer.server --port 3000
```

Open `http://127.0.0.1:3000/`. Change the market, action date, knowledge date, configuration, or evidence availability. The explorer reruns the evaluator and explains what changed. The full proposed question includes material omissions. The narrower question evaluates the named requirements.

For a verification run, install Playwright with `python -m pip install playwright==1.62.0`, then run `python -m playwright install chromium` and `scripts/verify`. Set `WSE_CHROMIUM_BIN` to use an installed Chromium binary. The script checks the evaluator, proofs, frozen benchmark, adapters, corrections, and the working interface.

See the [investigation packages](cases/investigations/README.md), [XBRL profile](adapters/xbrl/README.md), [native evidence profile](adapters/native/README.md), [operations drill](operations/README.md), and [verification record](STATUS.md). The earlier [Lean IFRS Sustainability project](https://github.com/andydrewie/lean-ifrs-sustainability) remains a candidate for a separately reviewed regression.

## Annual reporting

Run `python -m wse formosa-us-annual-reporting --scoped-question` or choose **U.S. annual reporting** in the explorer. The case combines comparative financial statements, a stationary-combustion emissions report, and a reviewed CycloneDX configuration. Change the knowledge date to 2 April 2026 to see the fictional internal interpretation suspended while the SEC and EPA findings stay stable. Provisioning downloads the unmodified, digest-pinned issued taxonomy graphs to a local cache. Evaluation uses that cache offline. [Joint reporting package](cases/investigations/annual-reporting-approval/) · [Issued taxonomy and terms](adapters/issued_reporting/README.md)

## Taiwan enterprise research

Open `/taiwan` in the explorer or run the company workflow directly.

```sh
python -m wse --company umc --workflow fact-reuse --brief /tmp/umc-decision.md
python -m wse --company tsmc --workflow regulatory-change --variant next-cycle
python -m wse --company umc --workflow cross-border-operation --variant uncertain-exemption --language zh-Hant --brief /tmp/umc-japan.md
```

The workbench supports Traditional Chinese and English, action and knowledge dates, and downloadable decision briefs. Taiwan issuer filing, approval and sustainability requirements have their own legal scope. The Japanese installation case is hypothetical and uses a separately evidenced local company context. Other jurisdictions remain business or comparison references for this workbench.

The workflow uses pinned, selected public issuer facts from actual Arelle runs. It shows the verification mode and preserves source values, units and dates. Complete official filings and taxonomies stay out of Git. Review the documented rights and cache prerequisites for explicit local revalidation. [Issuer Inline XBRL adapter](adapters/company_ixbrl/README.md)

### Taiwan related-party acquisition

```sh
python -m wse --company umc --workflow related-party-acquisition --variant baseline --brief /tmp/umc-acquisition.md
python -m wse --company tsmc --workflow related-party-acquisition --variant baseline
```

Both commands assess a hypothetical NT$56 billion property purchase. The amount reaches UMC's 10% shareholder-approval threshold and falls below TSMC's. Each threshold uses the issuer's qualifying separate-report assets. Both proposals require review because their appraisal and ordinary approval evidence is unresolved. [Source and scope](cases/investigations/corporate-governance-tw-related-party/README.md)

## Rights and source material

No project-wide code or documentation license has been selected in this foundation. Public repository access does not grant a license to third-party standards. Record source permissions and preserve attribution. See [source handling](docs/SOURCES.md).
