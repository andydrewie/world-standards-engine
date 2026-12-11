# World Standards Engine

![Taiwan enterprise research illustrated by a semiconductor wafer and a tracing-paper map of Taiwan](docs/media/taiwan-enterprise-banner.webp)

World Standards Engine helps boards, engineers, finance teams, and assurance reviewers evaluate a proposed business decision before committing to it. It shows which requirements apply, what evidence is missing, and which alternatives remain available. XBRL is central to the reporting and reuse of business assertions. Detailed evidence stays linked to its sources and native formats. [Project charter](CHARTER.md) · [Architecture](ARCHITECTURE.md)

**Research release.** The English and Traditional Chinese Taiwan workspace combines public evidence for TSMC and UMC with hypothetical decisions. The explorer and CLI run the same Lean evaluator. [Quickstart](#run-the-engine) · [Draft PR #1](https://github.com/andydrewie/world-standards-engine/pull/1) · [Release status and exact-build checks](STATUS.md) · [Executable coverage](COVERAGE.md)

## Taiwan related-party acquisition

Can a public issuer sign and pay for a hypothetical NT$56 billion related-party property purchase? For the modeled ordinary route, the same amount reaches UMC’s 10% shareholder-approval threshold and falls below TSMC’s. Both assessments require review for unresolved appraisal and ordinary approval evidence. The Taiwan FSC regulation uses total assets from the qualifying separate financial report. The transaction, counterparty relationship, and private approval records are scenario inputs. [FSC regulation, Articles 15 and 35](https://law.fsc.gov.tw/LawContent.aspx?id=FL021987) · [Interpretation and scope](cases/investigations/corporate-governance-tw-related-party/README.md) · [Issuer evidence](cases/investigations/corporate-governance-tw-related-party/ISSUER_EVIDENCE.md)

![For the same hypothetical NT$56 billion purchase, UMC's NT$55.665 billion shareholder threshold is reached and the purchase falls below TSMC's NT$727.621 billion threshold. Both proposals require review.](docs/media/taiwan-acquisition-result.webp)

Follow `tw.acq.art15.shareholders` from the versioned interpretation and rule in the investigation bundle to the finding in the exported brief. The brief identifies the public issuer denominators, hypothetical inputs, open evidence, alternatives, and evaluator input and binary hashes. The hashes identify the run. Lean proofs establish selected properties of the modeled evaluator within their stated assumptions. [Rule bundle](cases/investigations/corporate-governance-tw-related-party/bundle.json) · [Lean evaluator](engine/Wse/Wire.lean#L321) · [UMC brief](runs/2026-12-11-taiwan-acquisition/umc-acquisition-brief.md) · [TSMC brief · 繁體中文](runs/2026-12-11-taiwan-acquisition/tsmc-acquisition-brief-zh-Hant.md) · [Proof boundaries](engine/README.md)

The recorded deferral correction shows why alternatives also need reevaluation. An earlier build cleared two of four frozen alternatives that required a condition or review. The corrected build preserved the Article 31 filing and record duties for a known prior occurrence and surfaced review when the occurrence was unresolved. All four cases passed the unchanged benchmark. [Before correction](runs/2026-12-11-taiwan-acquisition/deferral-baseline-fc8c1de-score.json) · [After correction](runs/2026-12-11-taiwan-acquisition/deferral-score-v1.json) · [Frozen cases](research/benchmark/taiwan-acquisition-README.md)

## Taiwan enterprise research

Use either issuer configuration to see what changes as you switch the evidence scenario, action date, or knowledge date. Findings include sources, missing evidence, alternative plans, and costs or uncertainty where supported. Download the decision brief in either language. [Taiwan investigation index](cases/taiwan/README.md) · [Public company evidence](cases/taiwan/companies/README.md)

| Workflow | Scoped decision |
| --- | --- |
| Regulatory change | Which Taiwan reporting and sustainability obligations apply at the selected date? |
| Fact reuse | Can a reported financial or sustainability assertion support a different reporting purpose? |
| Cross-border operation | What approvals or evidence are still needed for a hypothetical installation at a disclosed Japanese site? |
| Related-party acquisition | What valuation, approval, filing, and record duties apply to the hypothetical asset purchase? |
| Facility change of use | Can a hypothetical 500 m² New Taipei warehouse floor be used as an office? [Local requirements and evidence](cases/investigations/facilities-local-operations-tw-change-use/README.md) |
| Assurance evidence fit | Does the opinion support the exact FY2025 Scope 1 assertion? The UMC opinion uses GHG Protocol inventory criteria, so the modeled ISO 14064-1:2018 request is blocked. [Engagement scope and evidence](cases/investigations/assurance-ethics-tw-evidence-fit/README.md) |

![Live Taiwan workspace evaluating UMC's hypothetical related-party acquisition](docs/media/taiwan-acquisition-explorer.png)

The desktop capture shows the UMC public-evidence preset. The recorded equipment variant shows the independent NT$300 million threshold. [Equipment threshold screenshot](runs/2026-12-11-taiwan-acquisition/taiwan-acquisition-thresholds-desktop.png)

<details>
<summary>Mobile filing and approval timing · 繁體中文</summary>

![Actual mobile Taiwan explorer in Traditional Chinese showing acquisition occurrence, disclosure, and approval timing](runs/2026-12-11-taiwan-acquisition/taiwan-acquisition-timing-mobile-zh-Hant.png)

</details>

## Run the engine

Use Python 3.12 and install Elan for the pinned Lean release. Run these commands from the reviewed checkout. [Elan installation](https://lean-lang.org/install/) · [Pinned Lean version](lean-toolchain) · [Find a reviewed checkout](docs/REPOSITORY_SETUP.md)

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
lake build Wse wse-eval
python -m wse --company umc --workflow related-party-acquisition --variant baseline \
  --brief /tmp/wse-umc-acquisition.md
python -m wse --company tsmc --workflow related-party-acquisition --variant baseline \
  --language zh-Hant --brief /tmp/wse-tsmc-acquisition.md
python -m wse --company umc --workflow fact-reuse
python -m apps.explorer.server --port 3000
```

Open [the local Taiwan workspace](http://127.0.0.1:3000/taiwan). These commands replay the selected issuer facts from frozen Arelle processor runs. Full offline validation of the original SEC Inline XBRL filings and taxonomy graphs is a separate supported operation with its own cache and rights requirements. The broader verification suite also provisions issued U.S. reporting taxonomies. [Company Inline XBRL profile](adapters/company_ixbrl/README.md) · [Runtime and verification setup](docs/RUNTIME.md) · [Repository setup](docs/REPOSITORY_SETUP.md)

## Annual reporting

The U.S. annual-reporting investigation joins financial statements, a scoped greenhouse-gas report, and CycloneDX configuration evidence for a fictional issuer. It uses the generic scenario explorer at `/` and requires provisioned U.S. issued taxonomies. [Annual-reporting package](cases/investigations/annual-reporting-approval/README.md) · [Issued taxonomy setup](adapters/issued_reporting/README.md)

## Rights and source material

Taiwan’s **T4 edition verification remains partial**. Completion requires an authorized, date-matched copy of the FSC-designated SFB inventory or written FSC designation with the relevant local editions, amendments, and applicable dates for FY2025 and FY2026 financial reporting and FY2026 first-cohort sustainability reporting. Issuer filings supply context. Private approvals and filing receipts require company evidence. External practitioner review is pending. [Exact T4 evidence requirements](cases/taiwan/law/edition-verification-requirements.json) · [Independent benchmark scope](research/benchmark/taiwan-acquisition-README.md)

Project-wide licensing is undecided. Source and third-party terms apply to the relevant materials. [Source rights and acquisition](docs/SOURCES.md)

[Investigations](cases/investigations/README.md) · [Implementation and contribution](docs/IMPLEMENTATION.md) · [Canonical mission](EXECUTION.md) · [Media provenance](docs/media/README.md)
