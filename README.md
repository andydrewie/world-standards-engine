# World Standards Engine

Building a business decision engine that connects standards, laws, and evidence across jurisdictions through XBRL, explicit rules, and Lean verification.

**Current stage: project foundation.** This repository contains the charter, architecture, domain map, and canonical execution mission. An executable decision engine, XBRL adapters, public application, and Lean proofs are not implemented in this repository yet.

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

This diagram describes the intended system. It is not a claim that the components have been implemented.

## What a result must make explicit

- The action, entity, configuration, jurisdictions, dates, and requirements assessed.
- The source editions, interpretations, facts, and evidence used.
- Applicability, satisfaction, missing evidence, conflicting evidence, and unsupported scope as distinct states.
- The exact calculation or formal proposition checked, including its assumptions.
- Statutory limits, actual penalties, forecasts, remediation costs, and business estimates as distinct outputs.
- The conditions and alternatives available to the decision maker.

The same frozen inputs, rules, interpretations, and decision policy must reproduce the same substantive assessment. A reproducible assessment can contain unresolved questions.

## Development

Start with [EXECUTION.md](EXECUTION.md) and [AGENTS.md](AGENTS.md). Installation and execution commands will be added when the corresponding software exists and has been run successfully.

The earlier [Lean IFRS Sustainability project](https://github.com/andydrewie/lean-ifrs-sustainability) is a source of prior work to inspect. Its implementation and review status must be checked before any reuse. Its Scope 3 case is one possible regression case within this broader project.

## Rights and source material

No project-wide code or documentation license has been selected in this foundation. Public repository access does not grant a license to third-party standards. Record source permissions and preserve attribution. See [source handling](docs/SOURCES.md).
