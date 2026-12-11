# Coverage and current capability

World Standards Engine runs scoped research assessments in Lean. The explorer and CLI use the same evaluator, evidence mappings, and result records. Read the material omissions alongside each assessment.

| Unit | Observed coverage |
| --- | --- |
| Business domains | 17 registered. 5 have at least one scoped rule. |
| Source records | 6 recorded. 5 identify an acquired artifact by its SHA-256. |
| Versioned interpretations | 10 recorded. 10 identify a machine reviewer. |
| Executable rules | 9 rule declarations in the [active package](catalog/rule-packs.json). |
| Jurisdiction profiles | 3 selectable profiles. 3 contain at least one scoped statutory or regulatory rule. |
| Named scenarios | 4 user-facing questions with alternatives and typed evidence. |
| Checked declarations | Awaiting integrated verification in the current [verification manifest](runs/2026-12-11-mission/manifest.json). General properties apply to the modeled evaluator. |
| XBRL | Arelle-backed xBRL-JSON input and output using the WSE taxonomy and a documented OIM profile. |
| Native evidence | CycloneDX 1.6 input with revision, firmware digest and knowledge-date matching. |
| Practitioner review | 0 recorded. |

## Executable scope by domain

| Domain | Active rule IDs or capability |
| --- | --- |
| Corporate governance and major transactions | Source discovery |
| Financial accounting and corporate reporting | Scoped XBRL cost mapping |
| Sustainability and environmental management | Source discovery |
| Audit, assurance, and professional ethics | Source discovery |
| Tax and regulatory financial reporting | Source discovery |
| Payments and financial crime controls | Source discovery |
| Cybersecurity and operational technology | `contract.customer.release-evidence`, `eu.cra.article13.4.risk-assessment` |
| Privacy and data governance | `eu.gdpr.article28.3.processor-instrument`, `tw.pdpa.article8.collection-notice` |
| AI systems and automated decisions | Source discovery |
| Software, hardware, and supplier dependencies | `contract.customer.release-evidence`, `us.fcc.15.101.class-a-authorization` |
| Product safety, quality, and market access | `eu.cra.article13.4.risk-assessment`, `eu.gpsr.article19.manufacturer-contact`, `eu.gpsr.article19.product-identification`, `eu.gpsr.article19.responsible-person-contact`, `eu.gpsr.article19.warnings`, `us.fcc.15.101.class-a-authorization` |
| Materials, chemicals, and circularity | Source discovery |
| Labor, human rights, and workplace safety | Source discovery |
| Trade, customs, export controls, and sanctions | Source discovery |
| Contracts, intellectual property, and competition | `contract.customer.release-evidence`, `eu.gdpr.article28.3.processor-instrument`, `eu.gpsr.article19.manufacturer-contact`, `eu.gpsr.article19.product-identification`, `eu.gpsr.article19.responsible-person-contact`, `eu.gpsr.article19.warnings`, `tw.pdpa.article8.collection-notice` |
| Facilities and local operations | Source discovery |
| Continuity, insurance, and commercial viability | Source discovery |

## Verification and scope

Counts refer to records in this repository. A machine review supports research use. Practitioner review, management authorization, evidence authentication, and complete applicable-law coverage each require their own records.

See the [status index](STATUS.md), [benchmark](research/benchmark/README.md), [source packages](cases/investigations/README.md), [XBRL profile](adapters/xbrl/README.md), and [native profile](adapters/native/README.md).
