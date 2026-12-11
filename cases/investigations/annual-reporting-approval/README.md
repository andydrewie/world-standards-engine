# Joint approval of U.S. annual reports

On 31 March 2026, decide whether the fictional Formosa U.S. issuer can approve the modeled pieces of its calendar 2025 financial and Plant A emissions reporting package. The full question identifies further evidence and review needs.

The [SEC package](../financial-reporting-sec-form10k/) supplies the two-year audited balance-sheet requirement. The [EPA package](../sustainability-ghgrp-ry2025/) supplies a separate facility applicability question and the RY2025 deadline. The issuer's reporting identifier `0000000000` is a synthetic test placeholder. Plant operation and ownership are scenario assertions. SEC filing timeliness, EPA acceptance, accounting other than the scoped comparative statements, and other GHGRP routes are outside this question.

**Fictional Annual Close Protocol, clause A.** Before approving the annual reporting bundle, the fictional Formosa U.S. Holdings board requires a reviewed plant-reporting evidence record tied to the version of the telemetry equipment represented by a validated inventory for the proposed configuration. A modeled 2 April 2026 internal review hold suspends reliance on clause A while a telemetry migration is considered. That date is a review knowledge date and leaves the approval date and federal requirements separately traceable.

## Evidence paths

- SEC DEI 2025 identifies the annual filing type, issuer, and exact full-year duration. FASB US GAAP 2025 facts corroborate the two consolidated year-end balance-sheet anchors in USD. A fictional review tied to the exact report digest identifies presentation and audit coverage. An accepted XBRL fragment can omit a comparative sheet or contain parent-company facts. External statement authentication remains a separate review. [Issued-taxonomy profile](../../../adapters/issued_reporting/README.md)
- The plant record identifies the operator, facility, reporting year, measurements, scope review, and proposed filing date. The default inventory has 75 MMBtu/h rated capacity and a reviewed 26,700–27,550 tCO2e interval. An interval spanning 25,000 leaves EPA applicability open. Evidence of actual submission remains outside the decision.
- The CycloneDX configuration and firmware digest support the fictional lineage condition. Withholding that inventory suspends the internal finding while the federal findings remain stable.

The draft has a reviewed missing comparative and incomplete audit coverage. The complete alternative is ready within assessed scope and recommended among eligible proposals. The remeasurement alternative has unresolved threshold evidence. Cost comparisons use a fictional USD preparation budget.

## Reproduce

After installing project requirements and Lean, provision the exact issued graphs and run the normal assessment.

```sh
python -m adapters.issued_reporting provision
lake build
python -m wse formosa-us-annual-reporting --scoped-question
python -m wse formosa-us-annual-reporting --scoped-question --without-report
python -m wse formosa-us-annual-reporting --scoped-question --without-bom
python -m wse formosa-us-annual-reporting --scoped-question --knowledge-date 2026-04-02
python -m tests.benchmark.reporting_workflow
```

Open the same scenario in the explorer, select the limited question, and inspect the findings and their supporting records. The issued input is validated offline after provisioning. The ordinary `--xbrl-output` option emits a separate WSE assessment report that can be validated using the WSE taxonomy.
