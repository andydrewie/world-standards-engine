# Taiwan-centered enterprise network

Taiwan is the issuer reporting center. The Japan workstream examines a local, hypothetical new installation at company-disclosed sites. Taiwan parent reporting scope, Japanese installation scope, and U.S. filing evidence each have their own actor, period, authority, and evidence question. The [network annex](network-v1.json) attaches roles and source locators to Taiwan, Japan, South Korea, China, Vietnam, Australia, Singapore, the United States, and the EU. The EU row includes Germany because TSMC discloses the Dresden ESMC project.

None of the issuer relationships establishes a permit, a listed entity's qualifying thresholds, or a company's tax-treaty eligibility. In particular, Australia and Vietnam appear in both issuers' tax discussion without establishing operating locations. Singapore's Fab 12i evidence concerns UMC's local manufacturing. South Korea's July 2026 final policy plan remains a source for comparison while operative enactment and scope are verified separately.

## Regulatory cross-references

The annex records precise editions, publisher digests, original-language locators, and source-rights decisions. Taiwan FSC endorsement is **adoption** only within the local operative route. The SEC route cites IFRS as issued by the IASB in the identified foreign-private-issuer filing context. That is an **explicit citation** and supplies separate evidence. The AASB 137 annex is an **official comparison** with IAS 37. The limited resemblance of Taiwan and China audited-financial-report subject matter is **analyst-inferred similarity**. German HGB § 289b and the original EU 2023 delegated regulation, 2022 directive, and 2026 amending directive are separate legal artifacts. National transposition, thresholds, and individual German entity scope remain open.

The reference edges carry neither activation predicates nor evidence of Taiwanese obligations. The GRI source-access and use terms dependency remains separate from public issuer and government evidence.

## Japan installation package

The [original Japanese sources](japan-sources.json), [interpretations](japan-interpretations.json), and [Lean rule declarations](japan-rules.json) cover Act 138, Articles 5(1) and 9. The Article 23 table can displace this scoped route. Article 28 can delegate the competent authority. Statutory specified-facility classification, public-water discharge, notice submission, formal acceptance, elapsed time, and any authority shortening each need scoped evidence. The Ministry of the Environment's historical English rendering explains the mechanism. The pinned e-Gov Japanese revision supplies the operative wording.

The announcement identifying JASM in Kumamoto and UMC's FY2025 filing identifying USJC in Mie support the links. The planned installation, equipment classification, discharge review, notice status, dates, and project costs in an operating decision are hypothetical. Article 8 orders, groundwater routes, locally applicable ordinances, and broader permits require separate review.

The [recorded comparison](japan-change-evidence.json) distinguishes changed source bytes across the July 2026 edition transition from unchanged selected statutory paragraphs. A changed selected paragraph identifies rules for reassessment review. An archive comparison preserves earlier conclusions and leaves decisions about applicability, source materiality, and releases with the reviewer.

## Reproduce

Save publisher responses outside the checkout. The acquire command checks the stored digest and retains changed responses for review. It exits unsuccessfully on a mismatch.

```sh
python -m cases.taiwan.network.acquire network.jp.wpca.prior /tmp/wpca-prior.json
python -m cases.taiwan.network.acquire network.jp.wpca /tmp/wpca-current.json
python -m cases.taiwan.network.fingerprint /tmp/wpca-prior.json /tmp/wpca-current.json
python tests/benchmark/run.py --lock cases/taiwan/network/japan-benchmark-lock-v1.json
```

The direct Lean benchmark covers eight prospective cases. Its outcomes concern only the selected rules. A supported sectoral exclusion leaves the substitute route open in a wider operating decision. Human practitioner review and actual site evidence remain pending.
