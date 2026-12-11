# What the successor inherits

Independent machine review on 12 December 2026 in Taiwan. The comparison point is [PR #1 at ca07e50](https://github.com/andydrewie/world-standards-engine/tree/ca07e50cc08ae5bdad0f674e2845e5b61b7ff027). The review used a clean checkout of that revision, separate from the successor. It rechecked selected source judgments and replayed the retained suites. Practitioner review is still pending.

## Decisions to preserve

| Decision | Independent check and disposition |
| --- | --- |
| Supplier approval and firmware identity | The [fictional schedule §§2.1–2.2](../../cases/investigations/customer-release-evidence/fictional-agreement.md) makes both records necessary. In [P-18 through P-22](../../research/benchmark/scoped-investigations-v1.json), keep a contradictory digest unresolved, a scoped mismatch unmet and a missing supplier approval unresolved. Neither record replaces a separate regulatory condition. In the [native mapping](../../adapters/native/README.md), an unrelated inventory supplies no scoped digest evidence. Matching a BOM claim alone cannot authenticate installed firmware. |
| Acquisition approval | Rechecked [FSC Articles 15, 31 and 35](https://law.fsc.gov.tw/LawContent.aspx?id=FL021987) against the pinned Chinese compilation. Inspected row 1XXX of the original FY2025 parent-only statements on TSMC p. 7 and UMC p. 6. At NT$1,000 per reported unit, 10% is NT$727,621,433,300 and NT$55,665,413,500 respectively. The NT$56 billion scenario reaches only UMC's shareholder gate under the assumed ordinary relationship. Group totals from Form 20-F answer a different question. Preserve the [time limits on the denominators](../../cases/investigations/corporate-governance-tw-related-party/ISSUER_EVIDENCE.md) and [deferral correction](../../research/benchmark/taiwan-acquisition-README.md). A later signature does not erase an earlier filing trigger. |
| New Taipei change of use | Checked [Building Act Article 73, national Articles 9 and 11, history, Central Regulation Standard Act Article 13 and local point 7 with Annex 1](../../cases/investigations/facilities-local-operations-tw-change-use/README.md) in Chinese. With the fixed commercial zone, floor, use and planning confirmation, the area exception is strictly below 500 m². Interim consent alone does not supply final approval. The blocked fixture separately establishes final approval is absent. The 13 May 2025 order takes effect on the third day, 15 May. Keep both earlier days unresolved under this package and retain the [two earlier false clearances](../../runs/2026-12-11-taiwan-enterprise/facility-commencement-incident.json). |
| Assurance evidence fit | Rechecked the [issuer-hosted opinions and umbrella reports](../../cases/investigations/assurance-ethics-tw-evidence-fit/README.md) against the archived source hashes. TSMC p. 236 excludes GHG verification. UMC's SGS statement p. 2 limits the relevant work to transcription. The TSMC October DNV opinion supports its listed FY2025 Scope 1 population at 2,196,516 tCO₂e. The UMC April DNV opinion reports 435,398 tCO₂e at reasonable assurance using GHG Protocol criteria. ISO 14064-3 describes the procedure. The ISO 14064-1 inventory request stays blocked. Population correspondence and intended reliance still require evidence. Preserve pre-issue and pre-observation uncertainty. |

No inherited expectation changed in this review. The [closure](../../runs/2026-12-11-taiwan-enterprise-closure/README.md) already records the sourced UMC correction. Comparison of the JSON cases confirmed 16 of the 17 former integrated cases and 23 of the 24 former standalone cases remained identical. The replacement in each suite concerns that opinion. Five additional integrated cases cover changed requests and cutoffs.

## Reproduction on the inherited revision

Use the [PR #1 setup](https://github.com/andydrewie/world-standards-engine/blob/ca07e50cc08ae5bdad0f674e2845e5b61b7ff027/docs/REPOSITORY_SETUP.md) and approved publisher caches. This run used Python 3.12.14, Lean 4.24.0, Arelle 2.48.1, Playwright 1.62.0 and Chromium 156.0.8078.79. The evaluator SHA-256 was `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e`. The [original-file mode](../../adapters/company_ixbrl/README.md#offline-revalidation) revalidated both complete issuer filings and compared the selected facts with the frozen extracts.

| Independent check | Observed results at ca07e50 |
| --- | --- |
| Unit and integration suites | 87/87 across native, XBRL, issued reporting, company filings, operations and integration |
| Lean audit | 12/12 accepted. Both changed-target and unfinished-dependency controls rejected. Statutory-cap examples 11/11. |
| Prior and Taiwan rule lock | 107/107. Japan installation 8/8 separately. |
| Reporting and company workflows | U.S. reporting 4/4, Taiwan core repairs 6/6, workflow 22/22, dates 6/6, currency roles 2/2 |
| Acquisition | Numeric controls 14/14, deferral 4/4 and interface 18/18. The 32 separate reference adjudications remain unscored. |
| Closure and facility | Integrated 22/22, commencement 3/3, facility 14/14, assurance 24/24 |
| Explorer | All six desktop and mobile programs passed, including English and Traditional Chinese company workflows. |
| Historical integrity | 10/10 input and 10/10 artifact digests matched the [closure manifest](../../runs/2026-12-11-taiwan-enterprise-closure/manifest.json) at ca07e50. The closure replay against [2e1dc25](https://github.com/andydrewie/world-standards-engine/tree/2e1dc25885d466223055b7eb8049c9e4cbb7f098) selected four affected records and four controls. All eight original and eight updated result hashes matched the published replay. |

The initial `scripts/verify` run completed every non-browser check. The local sandbox denied the first loopback socket. Running all six remaining explorer programs with authorized loopback access succeeded on the same checkout and build.

The test populations overlap. Passing these checks establishes agreement within their named scope. It does not confer operational permission, settle [T4](../../cases/taiwan/law/edition-verification-requirements.json), authenticate private records or grant [redistribution rights](../../docs/SOURCES.md#rights-and-unresolved-access).

## Reuse constraints

The [compiled evaluator](../../engine/Wse/Semantics.lean) considers visible rules and supplied coverage gaps. An empty visible set with no declared gap can yield readiness. Adapters must reject unsupported requests or surface material missing coverage. Use the [frozen properties](../../engine/README.md#proof-and-execution-checks) only for their declared predicates. They do not verify a legal reading, source availability, rule selection, evidence mapping, commercial model or browser rendering. Preserve estimates, unidentified costs and the original dates separately when reusing a decision.
