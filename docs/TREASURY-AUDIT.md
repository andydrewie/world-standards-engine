# What could a second reviewer establish before this release?

**Hold the USD 50,000 proposal under the fictional buyer’s gross limit.** The existing engine already showed the USD 10,000 excess and nine open questions. The next reviewer still needed to establish who owned each question, whether the record was current and whether the answers covered the new instruction. The original checklist accepted reviewer judgments about these facts.

This audit covers the local baseline `98be79b59c8b01b26c2035f36bee7b513a4f538c`. [New work](#what-this-release-adds) is separate. The [acceptance record](../research/treasury/acceptance.md) fixes the scope. All transaction probes use fictional records. Suggested owners identify who could investigate. Only the organization can appoint them or authorize action.

[Reproduce the audit](#reproduce-the-audit) · [Payment evidence](#which-records-survive) · [Eight workflows](#eight-existing-workflows) · [Ten families](#ten-decision-families) · [Seventeen domains](#seventeen-directory-domains)

## Which records survive?

The [full request](../cases/route/advance.json) schedules payment for 18 December 2026. Each row uses the same packet. Read the outer `handoff` before using the dated `status`. Later snapshots can change current work even when all reviewer assertions arrived on the first day.

| Knowledge cutoff | Dated finding under buyer policy 1 | Current work with the full history |
|---|---|---|
| 14 Dec | `human-review` · All 12 supported. USD 60,000 outstanding plus USD 25,000 requested. | `reassess` · Two later versions exist. |
| 15 Dec | `investigate` · New beneficiary, account and instruction. A01, A02, A05, A06 and A07 keep support. | `reassess` · A later amount exists. With history ending here, seek evidence. |
| 16 Dec | `hold` · A05 and A07 also reopen. Gross is USD 110,000 against USD 100,000. | `hold-proposal` · Resolve the excess and the nine open checks before reconsideration. |

The claimed USD 50,000 guarantee receives **zero credit**. `gross-limit` comes from [Python arithmetic](../wse/atlas_exposure.py), separate from A07’s ledger judgment and the 12 [Lean findings](../runs/route/advance.json). The comparison uses integer minor units. With unknown outstanding exposure, a proposal alone above the limit proves a minimum excess. A proposal at or below that limit still needs the balance. A past payment date requires reassessment. The program cannot detect an unsupplied revision.

### Ten layers of the original advance review

**Evidence** means a reviewer supplied the substantive answer. The software checks its scope, date, state and effect. **Calculation** means the engine derives an additional result from specified inputs. **Optional** and **gap** identify what the ordinary example leaves out. The layers overlap. They do not add ten conditions to the twelve.

| Layer | Baseline test and evidence | Who must still establish what |
|---|---|---|
| Identity | Evidence · A01 registration and signing authority, A02 ownership. A payee change alone preserves both seller records. | Vendor onboarding must verify the registry, beneficial owners and actual signer. |
| Jurisdiction | Evidence · A03 restrictions and A09 provider. Changing `marketsRef` reopens all twelve. | Trade and payments counsel must establish the applicable regimes, parties, permissions and current screening. |
| Payment | Evidence · A09 provider and A10 account. An account token alone reopens A03, A09–A12. | Treasury operations must verify account ownership and the exact instruction with a trusted contact independent of the request. |
| Contract | Evidence · A08 recourse and A11 discharge. Both reopen on a new beneficiary. | Contract counsel must verify assignment, power to collect, second-demand protection and enforceability. |
| Finance | Calculation and evidence · A05 capacity, A07 ledger and `gross-limit`. See the three amounts above. | Credit and treasury must reconcile the group perimeter, ledger, currency, units, authorized limit and actual cash available. |
| Operations | Evidence · A06 continuity. A new operations reference also affects A03–A05 and A12. | Operations must verify subcontractors, exit rights, restoration time and backup capacity. |
| Governance | Evidence · A04 conduct and A12 authority. Both reopen for the affiliate. | The board secretary must verify conflicts, delegation and independent review. No signatory is authenticated. |
| Strategy | Gap · No ranking of advance, renegotiation or deferral in this packet. [Capacity](CAPACITY.md) compares options in another policy. | The sponsor must supply feasible alternatives, horizon, downside and priorities. |
| Evidence | Calculation · [Resolver](../engine/Wse/BoardEvidence.lean) compares the latest visible batch with entity, site, period and scope. [Atlas](../wse/atlas.py) checks expiry through the later of cutoff and payment. | The custodian must verify originals, custody, receipt, completeness and a trusted copy of each revision. |
| Intent | Optional · A [mandate](standards/intent.md) binds assertions to its version and groups identical declared upstream IDs. The advance fixture has no mandate. | The mandate owner must establish purpose, authority and any conflicting priorities. A shared identifier cannot prove independence. |

**Inspect one finding.** In the [saved result](../runs/route/advance.json), find `native.findings` → `wse-advance.account` → A10. Its reading is `atlas.v1.wse-advance.account`, marked research. The [catalog record](../catalog/atlas/advance.json) identifies WSE’s illustrative [buyer policy](standards/advance-policy.md), edition 1 of 14 December 2026. The packet pins the catalog entry. A separate [receipt](../research/atlas/advance-receipts.json) pins the policy document. Both `scopeReview.latest` and `evidenceReview.latest` retain their original references, reviewer and date. The positive account evidence remains unexpired but both lanes now show `wrong-scope`. A valid date cannot fix the changed instruction.

**Recheck cost.** The [dependency map](../research/treasury/inventory.json) lists all ten snapshot fields under `reopenOn`. Tests replace each field alone and check both lanes of all twelve findings against the original records. The [baseline implementation](../wse/atlas_advance.py) binds the entire exposure object. Changing only the guarantee reference reopens eight checks even with gross unchanged at USD 85,000. These are evidence requests. No excess follows from that edit. Measure repeat work before narrowing or expanding this policy. Reverting values cannot restore the pre-change scope digest.

## Eight existing workflows

Every row runs through the same [local router](../wse/route.py) and [contract](decision-route-v1.json). Use the linked input and indicated cutoff. Only the advance file includes the outer request. The [audit command](#reproduce-the-audit) wraps the other native files. The last column names the decisive record and the returned follow-up role. All examples deny approval, execution and publication.

| Workflow and packet | Cutoff | Dated status → current handoff | Basis, evidence and follow-up |
|---|---|---|---|
| [advance](../cases/route/advance.json) · source review v3 | 2026-12-16 | hold → hold-proposal | [Buyer policy 1](standards/advance-policy.md) · Treasury reviewer resolves `gross-limit` before referral. |
| [sources](../research/atlas/supplier.json) · source review v1 | 2026-12-14 | investigate → reassess | [Certificate guide](standards/supplier.md) · North plant evidence misses the South plant. Decision owner must consider two later records. |
| [supply](../runs/chain/change.json) · supply review v1 | 2027-01-13 | hold → hold-proposal | [Order policy](../cases/chain/policy.json) · Account lead sees the buyer’s refusal of A2 under `consent`. |
| [decision](../runs/decision/offer-v2.json) · history v2 | 2026-12-08 | investigate → seek-evidence | [Buyer policy](../cases/decision/buyer.json) · Energy procurement must resolve withdrawn `power` evidence before the bid. |
| [acquisition](../cases/diligence/acquisition.json) · diligence v1 | 2026-12-18 | investigate → seek-evidence | [Buyer screen](../wse/diligence_acquisition.py) · Deal team reopens `continuity` after withdrawal of the customer waiver. |
| [bond](../cases/diligence/bond.json) · diligence v1 | 2026-12-18 | investigate → seek-evidence | [Investor screen](../wse/diligence_credit.py) · Credit team reopens `funding` after withdrawal of drawability evidence. |
| [capacity](../cases/capacity/reservation.json) · capacity v1 | 2026-12-14 | hold → hold-proposal | [Family board policy 1](CAPACITY.md) · Board and finance see a TWD 4 million reserve shortfall. The minimum order remains open. |
| [match](../cases/match/purpose.json) · scope match v1 | 2026-12-18 | human-review → human-review | [Scope policy 1](MATCH.md) · Privacy lead sees consent for model training on this dataset and destination. No access is granted. |

The `sources` route also accepts v2 with intent. `decision` covers four [profiles](DECISION.md). Lot, data purpose and cash are three subjects under `match`. A common handoff does not make these scopes interchangeable. The [late correction](RECEIPT.md), [community grant](COMMUNITY.md), [Scope 1](SCOPE.md) and [Taiwan workbench](../cases/taiwan/README.md) run separately. The public readers show prepared examples.

## Ten decision families

A family describes a business question. Several can use one route. **Scoped** identifies a direct executable screen for a limited question. **Partial** identifies a related calculation or subset. **Evidence** identifies a record check where the requested decision remains with a person. These labels carry no professional assurance.

| Family | What runs at baseline | Decision left to people |
|---|---|---|
| Supplier advances | Scoped · [Advance replay](standards/advance.md) above. | Treasury must confirm the payee and obtain separate release authority. |
| Capital expenditure | Partial · [Deposit and pilot](CAPACITY.md), [production prerequisites](PREPARE.md) and [related-party asset purchase](../cases/investigations/corporate-governance-tw-related-party/README.md) have separate scopes. | Investment committee must assess whole-project economics, permits and operating release. |
| Supplier qualification | Partial · [Certificate and build](standards/supplier.md), [lot](../cases/match/lot.json) and [change consent](CHAIN.md). | Supplier quality must authenticate evidence and qualify actual sites, lots and changes. |
| Acquisition | Scoped · [Customer retention](DILIGENCE.md) tests 40% sales concentration against a fictional 25% waiver threshold. | Deal committee owns [wider diligence](ACQUISITION-DILIGENCE.md), valuation, bid and closing. |
| Corporate credit | Scoped · [Bond funding](DILIGENCE.md) compares supported sources with 12 months of uses. | Credit committee must examine [daily liquidity](HIGH-YIELD.md), ranking, recovery and default risk. |
| AI agent permission | Evidence · [Purpose and environment](standards/templates.md#agent-access) questions belong to privacy. The model-training example checks a provider’s permission. | Data controller must identify the agent, grant minimum rights and enforce revocation. |
| Reporting | Scoped · [Reporting](RUNTIME.md) and [opinion fit](SCOPE.md) have separate evaluators and profiles. The source route alone checks judgments. | Controller and assurance practitioner must establish applicable editions, complete reporting and reliance rights. |
| Strategy | Partial · [Reservation sensitivity](CAPACITY.md) compares eligible options. At 60% the two paid alternatives tie in the revised file. | Board owns weights, scenarios, long-term effects and investment choice. |
| Continuity | Partial · [ECO-17](../cases/change/README.md) compares stock and lead time. [Shared foundry](standards/intent.md) groups declared IDs. | Operations must test an independent fallback, actual capacity and correlated outages. |
| Family succession | Evidence · [Changing the succession reference](../tests/atlas/test_capacity.py) invalidates paid-option mandate and restriction evidence. | Trustees and counsel determine title, successor powers, reserved matters and required decisions. |

## Seventeen directory domains

The [directory](standards/README.md) has **957 entries**, including 21 WSE templates. Of those 957, **344** carry **744** evidence questions. The remaining **613** support lookup. The [retained registry](../COVERAGE.md#retained-research-capabilities) separately contains **59 unique declarations**, **48 source versions** and **58 interpretation versions**. Zero of these 58 name a practitioner reviewer. Cross-domain reuse gives 113 rule memberships over 14 domains. The other three have no registered rule IDs. Separate applications and prompts can still address parts of those questions.

The first three numbers give directory entries, entries with questions and individual questions. The fourth counts registry memberships. Each linked domain page lists the underlying records. The probe column names one actual registry declaration per represented domain or one **prompt** for a domain without a declaration.

| Domain | Entries / with questions / questions | Rules | Probe and boundary |
|---|---:|---:|---|
| [Corporate governance](standards/corporate-governance.md) | 58 / 30 / 70 | 17 | `tw.sea.article14-5.annual-financial-approval` · Board package approval under specified assumptions. The secretary verifies minutes and authority. |
| [Financial accounting](standards/financial-accounting.md) | 142 / 30 / 56 | 10 | `tw.fsc.financial-reports.ordinary-comparatives` · Two-period presentation. The controller determines recognition and local scope. |
| [Sustainability](standards/sustainability-environment.md) | 107 / 39 / 89 | 21 | `tw.twse.sustainability.scope12-disclosure` · Consolidated inventory condition. Reporting staff must establish tier and exemption. |
| [Assurance and ethics](standards/assurance-ethics.md) | 104 / 22 / 37 | 13 | `tw.assurance.criteria` · WSE inventory criteria fit. Practitioners determine reliance and engagement terms. |
| [Tax and regulatory reporting](standards/tax-regulatory-reporting.md) | 46 / 18 / 29 | 5 | `tw.fsc.financial-reports.electronic-filing` · Filing format condition. Tax liability remains with tax advisers. |
| [Payments](standards/payments-financial-crime.md) | 57 / 23 / 52 | 0 | Prompt `wse-advance.account` · A separate buyer application compares gross exposure. Treasury verifies account and instruction. |
| [Cybersecurity and OT](standards/cybersecurity-ot.md) | 50 / 29 / 71 | 4 | `internal.change.controller` · Fictional configuration and digest gate. Security staff verify the installed build. |
| [Privacy](standards/privacy-data.md) | 52 / 19 / 44 | 2 | `eu.gdpr.article28.3.processor-instrument` · Scoped processor instrument. Counsel determines role, reach and sufficiency. |
| [AI systems](standards/ai-systems.md) | 9 / 3 / 11 | 0 | Prompt `digital-nist-ai-rmf.intended-use` · The system owner must assess the deployed use and applicable requirements. |
| [Supplier dependencies](standards/software-hardware-supply-chain.md) | 35 / 20 / 49 | 7 | `contract.customer.release-evidence` · Fictional digest and supplier-approval requirement. Engineering verifies provenance. |
| [Product safety and quality](standards/product-safety-quality.md) | 84 / 27 / 45 | 10 | `internal.change.quality` · Pilot approval and lot release. Quality still determines market fitness. |
| [Materials](standards/materials-circularity.md) | 50 / 15 / 33 | 6 | `tw.change.sheet` · Sheet for a stipulated covered mixture. The supplier must substantiate composition and coverage. |
| [Labor and safety](standards/labor-human-rights.md) | 39 / 16 / 46 | 3 | `tw.change.access` · Worker language and access. The safety lead verifies site conditions. |
| [Trade and sanctions](standards/trade-export-sanctions.md) | 22 / 12 / 26 | 0 | Prompt `us-ear-732.end-use` · Trade counsel must determine jurisdiction, classification and authorizations. No list search runs. |
| [Contracts and IP](standards/contracts-ip-competition.md) | 33 / 16 / 29 | 8 | `contract.change.consent` · Fictional consent condition for a pilot change. Counsel establishes contract scope. |
| [Facilities](standards/facilities-local-operations.md) | 46 / 13 / 22 | 6 | `jp.wpca.art5.new-installation-notice` · Installation notice on the stipulated Japanese route. The site lead verifies permits and actual receipt. |
| [Continuity](standards/continuity-commercial-viability.md) | 23 / 12 / 35 | 1 | `internal.change.continuity` · Fictional stock cover condition. Operations verifies lead time and availability. |

The legal screens represent [research interpretations](SOURCES.md) of selected provisions. Verify adoption, amendments, effective dates, exceptions and rights before any reliance. Taiwan’s [exact domestic editions](../cases/taiwan/law/edition-verification-requirements.json) remain partly unresolved. A directory prompt records the reviewer’s answer. An entry alone never activates a requirement.

## Reproduce the audit

Use the [local setup](REPOSITORY_SETUP.md#structure) for a trusted checkout of this candidate with both retained Lean binaries. From the repository root, run the following read-only checks.

~~~sh
python -m unittest tests.atlas.test_treasury_inventory -v
python -m research.treasury.inventory
python -m research.treasury.inventory --rule tw.change.sheet
python -m research.treasury.inventory --route advance
python -m research.treasury.inventory --route sources
python -m wse.coverage --check
~~~

- [Expected probes and boundaries](../research/treasury/inventory.json) are separate from [observations](../research/treasury/inventory.py). The command measures the current checkout using the baseline inputs. The baseline itself predates this audit utility. For a historical comparison retain the baseline revision and copy the two inventory files and [test](../tests/atlas/test_treasury_inventory.py) into a disposable copy.
- The [tests](../tests/atlas/test_treasury_inventory.py) checked source and interpretation links for 59/59 declarations. For 14/14 domains with registered rules, the tool submitted one selected declaration to the compiled evaluator for 15 January 2027 with knowledge through 14 December 2026. The same fixed premises and one supported, absent or adverse fact yielded 42/42 expected findings. Missing evidence stayed unresolved in all 14 probes. These are synthetic evaluator inputs. They bypass adapter validation and cannot establish actual legal applicability. The separate [native evidence](../adapters/native/README.md) and [XBRL](RUNTIME.md#reporting-evidence) checks have their own scope.
- `--rule` shows `applies`, `requires`, the rule digest, the versioned interpretation, issuing authority and source references. Use `--route` with any workflow above for the full native record. Eight of eight selected route examples matched their expected status, handoff and owner. Ten of ten isolated transaction edits reopened the expected records. All seven audit tests passed locally. These checks measure reproducibility on specified examples. They cannot establish coverage of unseen cases or professional agreement.

**Comparison with the original revision.** A temporary archive of the required `98be79b` files used the same two compiled binaries as this branch. The first archive omitted the [supplier guide](standards/supplier.md). Its source-path check failed. Restoring that file from the same revision resolved the failure without changing the expectations. All seven tests and the coverage check passed there. Both checkouts then returned identical audit JSON. This comparison holds the binaries fixed. It does not test independent recompilation.

## What this release adds

The [local treasury review](../wse/treasury.py) wraps an advance under `line-7-treasury/1`. Keep these additions separate from the eight routes and the original twelve conditions.

- [Counterparty controls](../wse/treasury_party.py) under [`buyer-party/1`, P1–P5](TREASURY-PARTY.md) compare structured ownership, market restrictions, account confirmation, debt discharge and provider evidence with the supplied transaction.
- [Capital controls](../wse/treasury_capital.py) under [`buyer-capital/1`, C1–C7](TREASURY-CAPITAL.md) examine the stated mandate, liquidity, stress, delegation, independent review, concentration and recovery. Both policies are fictional buyer constraints for 14–31 December 2026.
- The [new routing guard](../research/treasury/guard.md) selects an instruction from flags for history, blocking and incomplete review. Its proof assumes the caller supplied the correct flags. It cannot authenticate the register, evidence, policy choice, calculations or underlying rights.

For integration, preserve the original packet and findings, dossier revisions, applicable policy versions, register comparison and **current** instruction. A changed policy or disputed record needs its own basis and dated review. Preserve prior conclusions and route each open matter to an accountable person. An unsigned digest can detect a changed file only against a trusted copy. The [earlier effort study](../research/scope/effort/README.md) established no efficiency advantage. Practitioner reliance, real-world error rates, staff effort and voluntary reuse remain unknown.
