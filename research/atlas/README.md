# Standards review · source and verification record

**14 December 2026** · [Directory](../../docs/standards/README.md) · [Offline browser](../../docs/standards/WSE.html) · [Run locally](../../docs/standards/usage.md) · [Pre-implementation criteria](acceptance.md)

The register answers “what should we investigate?” A source record represents a version, chapter, guidance document, technical profile, buyer term or internal example. Some records share an official index. Some track earlier or announced editions. A source count does not measure legal coverage. No organization is presumed subject to the entire register.

## Source boundaries

The [machine-readable files](../../catalog/atlas/) carry publisher names, identifiers, authority types, editions, review questions, source locators and limits. The linked receipts distinguish public observations, navigation pages, retained local records and unavailable content. Hashes identify retrieved bytes at observation time. Dynamic pages can change. These hashes do not authenticate an issuer or establish completeness.

| Records and receipts | What to verify before operational use |
| --- | --- |
| [IASB and ISSB](ifrs-receipts.json) | Check adoption orders, effective periods and permitted early use. Separate IFRS Accounting Standards from IFRS Sustainability Disclosure Standards. Forthcoming editions remain distinct. |
| [US reporting](usa-receipts.json) | SEC rules, forms, SOX and selected ASC topics. Public updates offer historical anchors. Consult the current Codification and applicable filing rules. |
| [GRI and related frameworks](gri-receipts.json) | Independent questions and bibliographic references only. GRI site terms restrict automation and reuse. Public HTTP reads preceded identification of those restrictions and stopped upon discovery. Do not scrape, redistribute licensed material or describe these questions as GRI software. Check [GRI rights](https://www.globalreporting.org/copyright/) before further use. |
| [Local markets](markets-receipts.json) | Taiwan, Japan, South Korea, China, Vietnam, Australia and Singapore. Korea’s roadmap requires implementing rules. Vietnam’s exchange notice identifies amendments. Confirm the operative consolidated text and annexes. [Taiwan T4](../../cases/taiwan/law/edition-verification-requirements.json) remains open. |
| [European Union](eu-receipts.json) | Dated Publications Office texts and identifiers. Verify subsequent amendments, national transposition, scope and exceptions. GDPR review assumes role classification. The 14 prompts do not exhaust processor terms. Directive 2016/943 Article 2(1) prompts concern the definition alone. |
| [UK legislation](uk-receipts.json) | Section and article versions span 17 instruments. Recheck extent, commencement and transition, including UK GDPR Art. 44A. A bidding obligation and a subcontract term need separate evidence. |
| [Certificate and assurance evidence](certification-receipts.json) | Check the holder, service, sites, issuer accreditation and dated status separately. For SOC 2, inspect the actual examination period, exceptions, subservice organizations and customer controls. Public scheme pages establish no supplier status. |
| [Supply-chain integrity](integrity-receipts.json) | Check the particular product, operator, lot, shipment and applicable date. Product declarations, mineral traceability and verified container mass serve different purposes. Related EU changes also use the EU receipts above. |
| [Financial exposure](exposure-receipts.json) | Public procurement and bank guidance can inform private review. Verify contract law and governing jurisdiction before using guarantees or replacement remedies. |
| [Conduct and identity resolution](integrity-risk-receipts.json) | Political exposure, allegations and possible matches require appropriate investigation. They do not alone establish wrongdoing. |
| [Critical providers](partners-receipts.json) | Public banking, data, incident and recruitment materials. Keep operator, jurisdiction, service and contractual duties distinct. |
| [Acquisition](acquisition-receipts.json) and [high yield](high-yield-receipts.json) | Illustrative policies for evidence requests. The [two executable screens](../../docs/DILIGENCE.md) are evaluated separately. |
| [Illustrative advance](advance-receipts.json) | Independent WSE buyer policy. Binding, expiry and arithmetic run with the optional transaction profile. Never treat the profile as an official screening service. |
| [Counterparty and payee](counterparty-receipts.json) | Distinguish legal identity, accounting parents, ultimate owners, formation authority and confirmation of new payment instructions. FATF recommendations and fraud guidance need a separate applicability judgment. |
| [Payment providers](payments-receipts.json) | UK and EU scope, permissions and registers. Confirm provider type, activity and current national law. A registry record cannot authorize a transfer. |
| [US ownership and transmission](borders-receipts.json) | Confirm a US connection and the operative program. Check the ownership chain, legal activity and applicable federal and state requirements separately. |
| [Hardware and ICT diligence](hardware-receipts.json) | NIST SP 1326, SP 1800-34 and SP 800-193, TCG Platform Certificate Profile 2.1 and IETF RFC 9334. A review of records cannot authenticate a physical component or observe installed firmware. |
| [Supplier relationships](sourcing-receipts.json) | ISO/IEC 27036 parts 3 and 4 use public EVS abstracts. NIST SP 800-161, ISA/IEC 62443 and GS1 EPCIS include fresh scope observations. IPC-1782 retains the earlier publisher receipt after a timeout. |
| [Purpose and oversight](purpose-receipts.json) | ISO 37000 uses the public governance page. ISO 31000, 37301, 22301 and ISO/IEC 42001 use public EVS records. ISO journal references remain for discovery. Protected editions require authorized access. |
| [Industry decisions](sector-receipts.json) | Codex HACCP, ISO 22000, maritime safety and cyber risk, aviation, process changes and telecom equipment. The telecom entry uses the ETSI publication of 3GPP TR 33.916 for the relationship to GSMA NESAS. Check Basel guidance separately in the [institutional records](institutional-receipts.json). |
| [Industry and buyers](industry-receipts.json) | Distinguish customer-specific terms from general standards. Verify the actual contract and order revision. EVS metadata helps identify ISO editions where ISO access failed. AEC HTTPS failed and the HTTP observations are excluded from the review inventory. |
| [Digital and privacy](digital-receipts.json) | Some ISO discovery records use a committee publication. Check authorized editions. Confirm national texts and authoritative translations, especially the PIPL translation redirect and older privacy snapshots. |
| [Audit, institutions and trade](institutional-receipts.json) | Check local adoption, regulated entity, regulator and effective period. Institutional frameworks, guidelines and statutes have different force. |
| [WSE examples](enterprise-receipts.json) | Ten [policy templates and eight considerations](../../docs/standards/templates.md). Actual adoption, buyer expectations, trust and any financial effect require separate evidence. |

## What runs

1. [Python](../../wse/atlas.py) validates the source directory, pins each entry, joins records to explicit review questions and constructs separate streams for applicability and evidence. The [CSV adapter](../../wse/atlas_sheet.py) binds the worksheet to the packet, including any earlier events. A sheet is for collecting new assertions. Keep the original and use a fresh worksheet after each import.
2. [Lean evidence resolution](../../engine/Wse/BoardEvidence.lean) checks entity, site, period and scope, inclusive cutoff, conflicts and withdrawals. The scope key includes the proposal, action date, edition fingerprint, question and stream. The bridge selects visible records before replay to preserve input hashes. The resolver independently applies its date check.
3. The [existing evaluator](../../engine/Wse/Semantics.lean) runs one condition per selected question. A reviewed scope assertion controls applicability. A separate assertion supplies evidence. This is a review of dated human judgments. It cannot independently confirm source truth, interpret all clauses, convert a preference into an obligation or authorize a transaction. No new Lean theorem covers Python, CSV, the UI, the catalog or legal interpretation. [Registered rules](../../COVERAGE.md) retain separate applications, interpretations and proof boundaries.
4. [The Line 7 fixture](line-7.json) is synthetic. Its consent withdrawal changes only one finding. The IAS 16, IFRS S1 and S2, GRI 2 and GDPR judgments stay separate. Executing every question against empty records yields no supported conclusions. The [offline browser](../../wse/atlas_browser.py) searches and selects only. It makes no decisions.
5. The [supplier exercise](../../docs/standards/supplier.md) preserves the dated certificate status when a site supplement is withdrawn. The software builder still needs separate evidence. This uses the same resolver. No live registry connection, site inspection or binary verification is implied.
6. [Intent](../../docs/standards/intent.md) is optional. The [brief](../../wse/atlas_intent.py) groups identical resource IDs within a declared kind across distinct supplier IDs. This Python summary never supplies a scope or evidence assertion. A question about whether a dependency was checked can be satisfied even when a shared dependency exists.

Keep [the prior catalog](https://github.com/andydrewie/world-standards-engine/tree/43ad08aaff62b05436c45309ff3f6a84b4077f91/catalog/atlas) with its original packets. The earlier [20-task edition](https://github.com/andydrewie/world-standards-engine/tree/4e0f7fc7f5116b0b45dda2fb2411e75e0f3b8646) changed 16 existing source pins. This edition adds 16 external sources and one WSE policy, preserving those earlier pins. Do not rewrite historical source digests.
7. [Invoice 42](invoice-42.json) tests the withdrawal of a payment confirmation in a [simulated cross-border purchase](../../docs/standards/cross-border.md). The other five findings keep their earlier evidence. No sanction list, company record or account is queried by this review.
8. [Supplier advance](../../docs/standards/advance.md) adds a dated buyer policy, gross limit test and sensitivity to changes of beneficiary. [Replay tests](../../tests/atlas/test_advance.py) exercise missing, stale, conflicting and misbound inputs. The [exposure helper](../../wse/atlas_exposure.py) uses declared integer minor units, with no currency conversion or credit for guarantees.

## Reproduction and remaining work

After [setup](../../README.md#run-the-engine), activate the project virtual environment. Run the following at the repository root.

~~~sh
python -m wse.atlas_docs --check
python -m wse.coverage --check
python -m unittest discover -s tests/atlas -v
python media/sign/check_readmes.py
~~~

For a revised source, record its public authority and edition or permission, rights boundary, observation and applicability assumptions. Update the relevant JSON and receipt together. Reassess changed questions, retain old packets with their old software revision and regenerate with `python -m wse.atlas_docs`. CI checks the generated directory, packaged browser and README totals. It uses local receipts without contacting publishers.

Machine review found duplicate event acceptance, placeholder identities, historical input drift and mutable report aliases. The [regression suite](../../tests/atlas/test_adverse.py) retains those cases. No human practitioner, company trial or assurance opinion is claimed.

| Open dependency | Needed from | Consequence |
| --- | --- | --- |
| Current normative editions and incorporation rights | Rights holders and authorized standards librarians | Keep restricted entries at the cited public scope. |
| Applicable local edition, order, contract or decision authority | Local counsel, regulator or authorized policy owner | Withhold applicability until a dated basis exists. |
| Evidence validity and operational review | Accountable preparer and independent reviewer | No automated clearance or customer outcome. |

This is a dated research snapshot. A company-specific inventory also needs the entity’s actual product footprint, contracts, occupations, facilities, licenses, jurisdictions and internal delegations. Future updates require new source review.
