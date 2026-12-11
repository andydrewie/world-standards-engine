# Execution status

The reporting expansion is on `codex/world-standards-engine-mission` in [draft PR #1](https://github.com/andydrewie/world-standards-engine/pull/1). The reviewed implementation is [`86c39c9`](https://github.com/andydrewie/world-standards-engine/commit/86c39c991d87c33a53e194ba9997d963eede50b7). The original release at `330fdfe` remains in branch history. [Observed GitHub Actions run](https://github.com/andydrewie/world-standards-engine/actions/runs/48836573840)

## Reporting capability

Run `python -m wse formosa-us-annual-reporting --scoped-question` after the [issued taxonomy setup](adapters/issued_reporting/README.md). A fictional U.S. issuer's annual reporting decision joins two-year audited consolidated Form 10-K balance-sheet evidence, a scoped RY2025 stationary-combustion greenhouse-gas report, and an internal telemetry lineage control supported by CycloneDX. The approval question uses the 31 March 2026 source snapshot.

The modeled draft is conditional. Completing and auditing both statements makes that alternative eligible within assessed scope. An emissions interval across the applicability threshold requires review. Removing the issued report changes the financial finding. Removing the inventory changes the internal finding. The output identifies the unaffected findings and the wider reporting questions still open. [Joint package](cases/investigations/annual-reporting-approval/) · [Coverage](COVERAGE.md)

A later knowledge date can select an unresolved interpretation. The fictional internal hold applies on 2 April without changing the federal findings. The review correction also reproduces an earlier contract assessment and identifies one affected assessment and two unaffected assessments. [Before repair](runs/2026-12-11-reporting/interpretation-review-before.json) · [Review replay](runs/2026-12-11-reporting/interpretation-review-replay.json)

## Verification

The reviewed build passed 62 unit and integration tests, 12 retained Lean proof checks, and live desktop and mobile browser checks. All 91 frozen rule cases and four frozen application workflows passed. The 67 prior rule cases, original proof targets, and prior failures remain accessible. [Manifest](runs/2026-12-11-reporting/manifest.json) · [Rule score](runs/2026-12-11-reporting/critical-reporting-score.json) · [Workflow score](runs/2026-12-11-reporting/reporting-workflow-score.json)

[Desktop reporting](runs/2026-12-11-reporting/explorer-reporting-desktop.png) · [Mobile reporting](runs/2026-12-11-reporting/explorer-reporting-mobile.png) · [Facility evidence](runs/2026-12-11-reporting/explorer-reporting-facility.png) · [Unresolved review](runs/2026-12-11-reporting/explorer-reporting-review-hold.png)

## Open scope

The reporting release gates are recorded separately from the broader mission. All 17 domains have a concrete intake question or an explicit prerequisite. An Australian warranty provision investigation is available for independent review and runtime formalization. Practitioner review and authenticated evidence remain requirements for operational reliance. Issued GRI 102 and GRI 1 access and product-use rights remain a separate dependency. [Mission matrix](research/releases/reporting-v1-matrix.md) · [Gate results](research/releases/reporting-v1-results.json) · [Domain intake](research/domain-intake.json) · [Task queue](research/tasks.jsonl)
