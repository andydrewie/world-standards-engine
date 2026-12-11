# Coverage and current capability

Taiwan is the center of the current enterprise workbench. TSMC and UMC use the same four research workflows and authoritative Lean evaluator. Review omissions alongside each assessment.

## Taiwan enterprise release

| Scope | Executable coverage and evidence |
| --- | --- |
| Taiwan | Selected domestic financial filing, audit committee and board approval, comparative presentation, sustainability report and assurance, and phased annual report chapter rules. |
| Taiwan related-party acquisition | Hypothetical direct real-property and operating-equipment purchases. Uses separate issuer financial-report assets and selected approval, appraisal, cost review and disclosure routes under the 24 July 2025 FSC edition. |
| Japan | Selected hypothetical Water Pollution Control Act Articles 5 and 9 installation cases for evidenced group locations. |
| South Korea, China, Vietnam, Australia, Singapore, United States, European Union | Company presence, legal relationship or documentary context as evidenced. The Taiwan workbench introduces no requirements for these comparison jurisdictions. |
| Actual public reports | Both FY2025 SEC Form 20-F filings validated with Arelle in scoped research. The workbench replays pinned selected facts. Taiwan domestic requirements have separate evidence. |
| Open boundaries | Practitioner review, matching internal authorizations and receipts, exact designated Chinese ISSB edition download, GRI and broader taxonomy use rights, and national or local requirements outside assessed scope. |

See the [Taiwan contract](research/releases/taiwan-v1.json), [company sources](cases/taiwan/companies/README.md), [operative Taiwan sources](cases/taiwan/law/README.md) and [network](cases/taiwan/network/network-v1.json).

[Acquisition scope, sources and reproduction](cases/investigations/corporate-governance-tw-related-party/README.md) · [Frozen WSE-024 contract](research/releases/taiwan-wse-024-v1.json) · [Partial T4 evidence requirements](cases/taiwan/law/edition-verification-requirements.json)

## Existing scoped profiles

| Unit | Observed coverage |
| --- | --- |
| Business domains | 17 registered. 11 have at least one scoped rule. |
| Source records | 11 recorded. 9 identify an acquired artifact by its SHA-256. |
| Versioned interpretations | 13 recorded. 12 identify a machine reviewer. |
| Executable rules | 12 rule declarations in the [active package](catalog/rule-packs.json). |
| Jurisdiction profiles | 3 selectable profiles. 3 contain at least one scoped statutory or regulatory rule. |
| Named scenarios | 5 user-facing questions with alternatives and typed evidence. |
| Checked declarations | 12 in the current [verification manifest](runs/2026-12-11-reporting/manifest.json). General properties apply to the modeled evaluator. |
| XBRL | WSE xBRL-JSON input and output, plus SEC DEI 2025 and FASB US GAAP 2025 issued-taxonomy inputs validated offline after provisioning. |
| Native evidence | CycloneDX 1.6 input with revision, firmware digest and knowledge-date matching. |
| Practitioner review | 0 recorded. |

## Executable scope by domain

| Domain | Active rule IDs or capability |
| --- | --- |
| Corporate governance and major transactions | `internal.formosa.annual-reporting.facility-lineage` |
| Financial accounting and corporate reporting | `us.sec.regsx.3-01.audited-balance-sheets` |
| Sustainability and environmental management | `internal.formosa.annual-reporting.facility-lineage`, `us.epa.ghgrp.ry2025.stationary-combustion-report` |
| Audit, assurance, and professional ethics | `us.sec.regsx.3-01.audited-balance-sheets` |
| Tax and regulatory financial reporting | `us.epa.ghgrp.ry2025.stationary-combustion-report` |
| Payments and financial crime controls | Source discovery |
| Cybersecurity and operational technology | `contract.customer.release-evidence`, `eu.cra.article13.4.risk-assessment` |
| Privacy and data governance | `eu.gdpr.article28.3.processor-instrument`, `tw.pdpa.article8.collection-notice` |
| AI systems and automated decisions | Source discovery |
| Software, hardware, and supplier dependencies | `contract.customer.release-evidence`, `internal.formosa.annual-reporting.facility-lineage`, `us.fcc.15.101.class-a-authorization` |
| Product safety, quality, and market access | `eu.cra.article13.4.risk-assessment`, `eu.gpsr.article19.manufacturer-contact`, `eu.gpsr.article19.product-identification`, `eu.gpsr.article19.responsible-person-contact`, `eu.gpsr.article19.warnings`, `us.fcc.15.101.class-a-authorization` |
| Materials, chemicals, and circularity | Source discovery |
| Labor, human rights, and workplace safety | Source discovery |
| Trade, customs, export controls, and sanctions | Source discovery |
| Contracts, intellectual property, and competition | `contract.customer.release-evidence`, `eu.gdpr.article28.3.processor-instrument`, `eu.gpsr.article19.manufacturer-contact`, `eu.gpsr.article19.product-identification`, `eu.gpsr.article19.responsible-person-contact`, `eu.gpsr.article19.warnings`, `tw.pdpa.article8.collection-notice` |
| Facilities and local operations | `us.epa.ghgrp.ry2025.stationary-combustion-report` |
| Continuity, insurance, and commercial viability | Source discovery |

## Verification and scope

Counts refer to records in this repository. A machine review supports research use. Practitioner review, management authorization, evidence authentication, and complete applicable-law coverage each require their own records.

See the [status index](STATUS.md), [benchmark](research/benchmark/README.md), [source packages](cases/investigations/README.md), [XBRL profile](adapters/xbrl/README.md), and [native profile](adapters/native/README.md).
