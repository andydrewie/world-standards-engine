# What would a counterparty actually send?

[繁體中文](zh-Hant.md) · [Legal analysis and dates](law.md) · [Public sources](sources.json) · [Cases and costs](results.json) · [Calculation](matrix.py)

**Keep each institution’s working file local.** Test one bilateral delivery receipt only if both parties already have a reason and authority to exchange it. Decline a general network of operator identities, subscriber communications, factory records and bank alerts. There is no demonstrated demand for such a network and no demonstrated financial saving. A competent shared docket reached the same decisions in the [earlier test](../notice/README.md).

This is a synthetic decision exercise for 15 December 2026, researched 17 December. All firms and permissions below are hypothetical. No affiliation, customer identification, advice, authorization or live disclosure. Legal analysis and translations await independent professional review. The exercise tests what additional evidence might buy **today**. It cannot supply an earlier decision-maker with future tools, laws or evidence.

## One shipment, five different requests

A US exporter proposes a distributor sale of fictional AC-8 units to Singapore. A Singapore cloud operator may host the units. A Taiwan contractor holds its own manufacturing and quality records. A bank and a US public storage service hold other records. These are separate proposed enquiries. No relationship or right carries across by following an arrow. Only the first row uses the [existing delivery fixture](../../../wse/commerce/notice.py). The additional institutions are hypothetical extensions.

| Request and decision | Minimum defensible evidence | Boundary and alternative |
|---|---|---|
| US maker → Singapore reseller. Did the stop reach its inbox? | Trusted request, order revision and role match, purpose, recorded arrival, distinct permission to examine and disclose, joint release history, current grant and fresh receiver challenge. | Keep delivery separate from reading, action and closure. Without permission the distributor checks its own authorized docket. A separately valid internal pause can continue. |
| Singapore operator → US export counsel. Was this tenant entitled during the reviewed period? | Local independent review of the service contract, delegation, tenant entity, site and interval, access allocation and material exceptions. For an eligible summary, use a short-lived case alias, scope, interval, reviewed result and expiry. | No login events, prompts or staff list. Verify an independent legal basis and overseas safeguards even for a linkable answer. When required diligence remains unsatisfied, reopen or stop the affected proposal. Do not treat noncooperation as proof of diversion. |
| Taiwan quality team → US reviewer. Did the lot match the tested revision? | Authorized engineer reconciles controlled drawings, test version, lot count and exception log locally. Return only a separately cleared result for that revision, quantity scope and date. | No recipes, debug access or named shifts. A non-identifying result may still expose protected technical detail. Obtain owner and trade review first. A local check alone cannot establish later custody or tenant use. |
| US public storage provider → US manufacturer. Can it confirm a customer’s workload? | First establish service type, content versus non-content, requesting capacity and lawful route. | Keep covered communications out. Request a properly authorized statement from the customer about its own service rights. Establish its reliability independently. An account record cannot prove use. |
| US bank → exporter. Can a flag confirm a suspicious activity report? | **Reject the question before querying a bank.** No case-specific reply or network field. | Request an ordinary commercial invoice from its issuer. Even independent bank records need their own authority. The bank must handle any actual request under its protected process. |

A counterparty might supply a bounded answer in exchange for a contractually defined review, cost reimbursement, a short purpose window and correction rights. A cloud operator can lack visibility into delegated use. A contractor can lack authority even when it knows the answer. Commercial incentives, negotiation time, willingness and truthfulness are unmeasured. Treat the cost of refusal as real and access as unproven.

**Hardware cannot answer the missing legal question.** The [dated Fleet review](../nv-controls/README.md) distinguishes agent support, hardware attestation and claimed deployment. Neither participation nor a device integrity result identifies the authorized tenant or proves the history of a specific unit. No agent installation, telemetry collection or inference from silence is proposed.

## What the offline comparison establishes

[26 fixed examples](matrix.py) yielded **11 withheld, nine pending, five candidates for review and one rejected question**. Both pending and withheld stop external disclosure. Candidates permit no operation. The Singapore and Taiwan candidates assume that the reviewers already supplied every required determination. No contract, classification or foreign permission was verified. The conservative policy requires all listed premises even where another statutory route might exist.

In three candidates the [local receiver](../../../wse/commerce/receiver.py) admitted exactly one envelope using fictional roles. Duplicate and revoked attempts failed within their respective test databases. A restored copy can defeat one-use protection. An unseen correction and a copied disclosure cannot be recalled by a signature. The remaining receipt cases include absent authority, an expired grant and unresolved identification or release history. Field sizes below exclude the envelope.

| Admitted local business extract | Canonical bytes | Separate agreement outcome |
|---|---:|---|
| Delivery of a stop | 178 | Hold the proposal |
| Earlier delivery, later opinion withdrawn | 181 | Seek evidence |
| Delivered correction with completed review | 200 | Refer to a human |

The eight fields are request alias, issuer alias, recipient alias, purpose, action, notice type, corrected request and date received. Even this extract reveals a commercial relationship and potentially a stop. Suppress internal reports, raw identifiers, secret-dependent refusals and hashes of low-entropy customer records. Evaluate the receiver's background knowledge and cumulative disclosures, including corrections, as in the [earlier privacy study](../privacy/README.md). The underlying stop and any statutory change-of-use notice require separate records.

**Challenge route.** Give the affected party an authorized human contact and a safe description of the disputed premise where lawful. Freeze reliance, secure original evidence, record any independent stop and check the correction with a reviewer outside the originating sales chain. Reissue only under a fresh scope and authority. Address prior recipients, contractual deadlines, competing legal holds and appeal routes. Restrict notifications where law requires. Never make disclosure of a protected report the price of a hearing.

## Does the answer justify its cost?

A shared docket and a register agreed on 630 of 630 desk-day outcomes under the same access in the [notice study](../notice/README.md). That result excludes neither errors common to both nor hidden facts. Public information alone cannot provide a private receipt. An authorized bilateral file may. A wider network needs a measured advantage in obtaining, checking or responding to evidence before the last reversible step. These 26 cases establish no lead time, prevented diversion, avoided provision or reduction in false alerts.

Assume USD 120 per staff hour, 40 minutes on the docket and 24 on a shared receipt, USD 8 incremental cost per eligible receipt, USD 5 per unsuccessful attempt and USD 12,000 incremental annual fixed cost. Both methods pay for the same underlying diligence. Saving 16 minutes yields USD 24 after the variable cost. Four minutes yields zero. These are illustrative assumptions, with no empirical time study or inference from the case mix.

| Eligible share assumed | Incremental annual net at 1,000 attempts, 16 minutes saved | First break-even volume preserving the exact mix |
|---|---:|---:|
| 100% | +12,000 | 500 |
| 60% | +400 | 970 |
| 25% | −9,750 | 5,336 |

At 60%, a further **USD 400 per year** in legal review, access disputes, incident risk or integration consumes the entire modeled advantage. An extra 30-minute local inquiry per eligible receipt at the same hourly cost would exceed the assumed USD 24 gain. Cost new evidence separately. For example, a three-hour local tenant reconciliation at USD 120 per hour needs over USD 360 of incremental expected decision value before any transfer, delay or privacy cost. If the legal hold is invariant and no other decision changes, there is no demonstrated loss-reduction benefit to offset that cost. A mandatory investigation has a separate justification. A prohibited disclosure has no price at which the policy admits it.

## Reproduce without a network

From the repository root use the project environment, the built commerce kernel and receiver dependencies. The existing receipt demo uses local test keys and temporary databases. The exercise accepts no external file or customer data.

```sh
python3 -B research/commerce/permission/references.py
python3 -B -m research.commerce.permission.matrix --check
```

The second command repeats the case comparison, 228 omissions or negative/unknown judgments across six reviewable routes, a separate content-independent bank-question refusal, type and grant checks, receipt admissions and nine cost scenarios. It compares the full summary to [results.json](results.json). These are constructed controls. The tests detect missing judgments and changed behavior. They cannot detect a dishonest attestation or establish current law.

For a separately retrieved unmodified public response, pipe the decoded response body into `python3 -B research/commerce/permission/references.py ear-keep` or substitute the source ID. The [source file](sources.json) gives exact URLs, dates, authority, scope and hashes. The verifier rejects altered bytes except on the two specified dynamic legal sites, where it distinguishes a matched normalized provision from identical bytes. Recheck publication, applicability and rights with the issuing body before use.
