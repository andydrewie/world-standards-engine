# Who received the stop, and did anyone resolve it?

[繁體中文](zh-Hant.md) · [Question](../record/receipt.md) · [Design fixed before implementation](design.md) · [Decision paths](results.json) · [Run the comparison](#reproduce)

**An exporter sends a stop on 2 December. The distributor has no delivery record.** The exporter must hold the order. The distributor can ask its authorized inbox to confirm delivery. It has no basis to identify the restriction or accuse anyone. Both desks need an answer before the scheduled commitment on 15 December.

A competent shared docket and the new register agreed on **all 630 synthetic desk-day decisions**. At the deadline, both referred eight files for human review. A checklist that credited sending alone referred 28. Four of the eight common referrals still concealed a problem in the fictional world. **A second platform added no information to a competent docket with the same access.** The useful intervention here is to obtain the missing record, verify the response and preserve the opportunity to act.

The [public research](../nv-controls/README.md) raised the question of who received a restriction in time. It cannot supply the private history of this order. All parties, records, dates and outcomes below are synthetic. This is a voluntary agreement on a fictional AC-8 export. It represents no actual company practice, legal obligation or professional judgment.

## Two desks, one commitment

The existing [merchant case](../../../wse/commerce/library.py) proposes moving 800 AC-8 units on PO-800 and MOVE-18. Both internal desks have separate assumed authority to inspect the same synthetic merchant file. The exporter uses alias `maker`, the distributor `reseller`. A dated index tells both desks that a communication is due. The index carries no indication of its contents.

| Date in December 2026 | New record | Remaining question |
| --- | --- | --- |
| 2 | Exporter dispatches a stop. The recipient has a purpose-specific grant. | Did it reach the authorized inbox? |
| 3 | Dated delivery is recorded. The distributor can now see the stop and must hold. | Has a responsible person acknowledged this exact notice? |
| 4 | The distributor acknowledges it. | Is the alert correct? |
| 10 | In the false-alarm case the issuer sends a correction naming the earlier request. | Will the correction complete its own checks before commitment? |
| 11 and 12 | The correction reaches the inbox, then receives a separate acknowledgement. | Is there fresh corroboration? |
| 13 and 14 | A field examiner verifies the correction. A distributor officer records a disposition. | Has a separate reviewer checked the complete chain? |
| 15 | A separate reviewer confirms closure on the inclusive deadline. | Does the merchant file still support referral? |

In the routine file the first human referral is possible on **7 December**. The corrected false alarm costs **eight eligible referral days**, 7 through 14 December, for each desk. If the last check arrives on the 16th, both desks remain on hold through the 15th. That loses at least nine eligible days within the observation window. The two desks concern one event. Adding their delays would double count the order. Neither a missed shipment nor a monetary loss follows from these counts.

The [implementation](../../../wse/commerce/notice.py) recomputes the merchant assessment at the selected cutoff. A separate end-use contradiction still stops the order even after successful communication. Changing the proposed user reopens the review. No record grants power to approve, authorize, execute or publish. A human referral is only a request for a separate decision.

## Does a shared register outperform ordinary review?

Each method receives the same dated facts, including the same merchant result. The deliberately weak sent checklist credits the index and can release a known pause as soon as it sees a matching correction. It preserves merchant holds. The competent docket checks the records backwards from closure. The register checks the steps forwards and returns the unresolved task. The two stronger methods share the access filter and merchant evaluation. This is a developer comparison with a separately written comparator. Shared omissions can affect both.

| Method | Hold | Ask for evidence | Refer to a person | Changes between consecutive days |
| --- | ---: | ---: | ---: | ---: |
| Sent checklist, all 630 views | 230 | 68 | 332 | 54 |
| Competent docket, all 630 | 272 | 276 | 82 | 38 |
| Register, all 630 | 272 | 276 | 82 | 38 |
| Sent checklist, 42 deadline views | 12 | 2 | 28 | — |
| Competent docket, 42 deadline views | 18 | 16 | 8 | — |
| Register, 42 deadline views | 18 | 16 | 8 | — |

The denominator is 21 constructed histories × two desks × 15 dates, with 42 separate paths and 588 adjacent-day comparisons. At the deadline, six of the checklist's referrals became holds and fourteen became evidence requests. Across all days the corresponding counts were 42 and 208. These are differences in treatment. No avoided loss, occurrence rate or gain in accuracy on real orders is estimated.

**Information actually available.** Across both desks, the index added 56 task references. There were 48 newly visible dispatch records, 50 grants, 46 deliveries, 42 acknowledgements, 28 verification records, 28 dispositions and 24 closure records. These counts track first appearance by request and desk, including repeated controls and records that later fail a date check. They do not count independent sources. For example, a valid delivery is still missing an acknowledgement. Losing permission removes the confidential material. An internal pause can persist under a separate assumed retention right.

**The limit of an empty inbox.** An indexed dispatch whose body is missing reopens the task on the 10th. In two other controls the same date brings an unreported concern or unreported withdrawal. The visible records are identical to the routine file throughout, including the digests of the internal results. All three methods refer both controls at both desks on the 15th. Thus only four of the eight stronger-method referrals are the routine and legitimately corrected cases. No reader can recover the hidden fact from a register that never received it.

## Inspect or challenge one result

Call `notice.demo("sent", actor="distributor")` to see the unresolved delivery. Its `challenge` identifies the request, responsible inbox, task and English and Traditional Chinese instructions. The challenge is a proposed question. Nothing is sent. Use `agreementSteps` to inspect the rest, `stops` to identify outstanding pauses and `earlier` for previous unmatched tasks. The replay accepts daily dates from 1 through 15 December. Choose `corrected`, `late`, `other-stop` or `merchant-hold` to see why four apparently similar responses produce different results.

The full report includes the actual `merchant` assessment, its `merchantDigest`, internal terms and findings. **Keep that report local.** The separate `receipt` is either absent or a small extract containing a request alias, issuer and recipient aliases, purpose, action, notice type, any corrected request and recorded delivery date. The routine example uses 181 bytes of canonical JSON. The correction uses 200. It omits prices, evidence, users, order identifiers, internal hashes and disposition. A receipt may remain current after a verification is withdrawn because it establishes only the delivery recorded in the test file.

The register checks identity and scope against separately pinned local fixtures. The grant must cover the intended recipient and purpose at delivery. A favorable review also requires authority through the commitment date. A withdrawal is effective on the recorded day. Each next step must actually occur after its predecessor became known. An opinion issued before the correction cannot be made fresh by delivering it later. Same-day timestamps do not imply that one action followed another. The corrected alert must have been delivered and acknowledged before correction. Clearing it leaves any other applicable stop intact.

**What the first candidate got wrong.** At `568502e`, the [same receipt](first-candidate.json) matched revision 1 and revision 2 because the request name `R08-1` was reused. The checker accepted the earlier receipt under the later revision's expected request. The separate merchant hold still applied. Treat that receipt check as invalid for cross-revision use. The repair at `ab28b26` assigns a different opaque label to each registered agreement scope and a separate ordinal to each request. These labels were chosen independently of the payload, business identifiers and private hashes. The [regression test](../../../tests/commerce/test_notice.py) tries both expected identifiers, a spent challenge, a different audience and purpose, unavailable notices and a changed user. After repair all 630 triples of decisions were unchanged. The original report is preserved in `568502e:research/commerce/notice/results.json`.

`check_receipt` compares a proposed extract with the separately expected request, recipient, purpose and current permitted record. Supply the trusted exercise name, current cutoff and spent-request list independently. This read-only check does not record a spend or authenticate a remote presenter. The labels can be copied and linked. Real use would require independent identity and authority checks, protected custody, reliable clocks, a current completeness record, durable one-use controls and a basis for inspection, retention and challenge. The synthetic register cannot establish those conditions or a person's actions.

## Reproduce

Use the repository's Python environment and the built local commerce kernel. The notice exercise needs no cryptography package, network or signatures. From the repository root run

```sh
sha256sum -c research/commerce/notice/design.sha256
python -B -m unittest tests.commerce.test_notice
python -B -m research.commerce.notice.study --check
```

The [study](study.py) checks the [design](design.md) fixed at `5654aca`, the [trusted fixture hashes](pins.json), the handoffs and the [result paths](results.json). Running without `--check` prints the detailed record. Daily symbols run from the 1st through the 15th. H means hold, Q requests evidence and R refers to a person. The paired counts read checklist first and register second. To avoid repeating identical work, the study evaluates each of the 45 distinct merchant packets once. Its comparison digest includes the dated request digest, merchant handoff, blocking and open findings, and admitted notice facts. A full live merchant digest also includes implementation hashes, so unrelated code changes can alter it. No raw merchant report or notice original is saved in the comparison.
