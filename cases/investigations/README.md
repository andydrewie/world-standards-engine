# Reproduce an investigation

These packages describe selected source provisions and their translation into the shared Lean evaluator. Each package distinguishes its public evidence, hypothetical inputs and missing records. Review is at the research level, with practitioner review pending. Each package links the operative source and edition, interpretation, typed inputs, executable rule, separately adjudicated examples, and scope.

From the repository root, after installing the pinned dependencies and building the Lean executable, run the locked cases:

```sh
python tests/benchmark/run.py --lock research/benchmark/critical-lock-v1.json
python tests/benchmark/run.py --lock research/benchmark/critical-expansion-lock-v1.json
```

The expected outcomes and severity labels are in [the scoped benchmark](../../research/benchmark/scoped-investigations-v1.json). The battery compares known eligible, blocked and unresolved outcomes. Each package below identifies its corresponding cases. The example assessment commands additionally exercise the application bridge, source and interpretation provenance, and adapter mappings where supplied.

| Package | Decision scope |
| --- | --- |
| [Taiwan pilot change](../change/README.md) | ECO-17 combines supplier and workplace safety sheets, buyer practice, contract, lot release, controller evidence and continuity in one decision. |
| [EU technical documentation](eu-cra-risk-assessment/) | Whether the manufacturer's cybersecurity risk assessment is included for the first placement of a covered product and the applicable edition/date. |
| [U.S. Class A equipment authorization](us-fcc-class-a/) | Whether the evaluated configuration has a supporting authorization route before ordinary initiation of marketing. |
| [Fictional customer evidence](customer-release-evidence/) | Whether a scoped BOM assertion and XBRL approval indicator jointly satisfy a fictional shipping prerequisite. |
| [EU remote support processor](eu-gdpr-processor/) | Whether an in-scope processor engagement has a binding Article 28 instrument. |
| [Taiwan direct-collection notice](tw-pdpa-collection-notice/) | Whether the direct-collection flow has an applicable express notice or established waiver. |
| [EU online consumer offer](eu-gpsr-online-offer/) | Whether an EU-directed offer displays the scoped Article 19 manufacturer, responsible-person, product and safety-warning information. |
| [EU conditional statutory cap](eu-gdpr-cap/) | Exact Article 83(5) conditional ceiling for one qualifying undertaking under supplied premises. |
| [U.S. annual reporting approval](annual-reporting-approval/) | Approve financial statements and a plant emissions report using independent SEC, EPA and internal evidence requirements. |
| [SEC comparative balance sheets](financial-reporting-sec-form10k/) | Two consolidated audited years for a scoped domestic Form 10-K. |
| [EPA annual combustion report](sustainability-ghgrp-ry2025/) | Stationary-combustion-only facility thresholds and the extended RY2025 filing deadline. |
| [Taiwan related-party acquisition](corporate-governance-tw-related-party/) | Approval, appraisal, disclosure and retention for a hypothetical acquisition by a Taiwanese public issuer. |
| [Taiwan facility change of use](facilities-local-operations-tw-change-use/) | The New Taipei approval and exemption route for a fictional whole-floor change from warehouse to office. |
| [Taiwan assurance evidence fit](assurance-ethics-tw-evidence-fit/) | Whether selected public or simulated assurance evidence covers the exact FY2025 Scope 1 assertion requested. |
| [AASB 137 warranty recognition](financial-accounting-aasb137-warranty/) | Independently ready source investigation for Australian warranty provision recognition. Runtime integration and review remain pending. |
| [GRI 102 and IFRS S2](gri-102-ifrs-s2-directional-reuse/) | Research candidate. Acquire the operative editions under appropriate terms before encoding reuse. |

The package JSON files are portable indexes. Their references are paths from the repository root. Standalone source and interpretation records live in [the source registry](../../catalog/sources.json) and [the interpretation registry](../../catalog/interpretations.json). Taiwan packages registered in the [workbench inventory](../../catalog/workbench-packages.json) carry their corresponding records. The [interaction ledger](interactions.json) records reuse conditions and rejected hypotheses.
