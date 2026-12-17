# Which name went to screening?

**Prospective independent test · private · 17 December 2026.** This test begins after the four-file review. Keep its keys, runs and results separate from every earlier trial. The cases are fictional. Do not use a finding about an issuer as an input. A difference in party role can be legitimate.

## Purpose

One ERP field feeds a customer check. A separate instruction identifies a physical recipient, sometimes only in a free-text address. A credit desk might hold a conflicting review. Can an institution identify omissions **inside its own authorized records** before requesting new data from a supplier? One prior for the question is BIS case E2972, which warrants separate study. No finding about that administrative record is an answer to the fictional test.

The existing `merchant/2` export file relies on an attested party screen. Preserve the exact evaluator. Add a separate, stricter application contract for institutions possessing a structured field register. This application may worsen the merchant handoff. It must never improve it. Preserve the underlying assessment for inspection. All permissions must be false. Distinguish a message that warrants inquiry from a verified contradiction. This is an internal referral standard. No live screening, assessment of legal violation, profiling, matching by name or company-specific integration.

## Wire fixed before implementation

Use the JSON subset in `wse/commerce/wire.py` and SHA-256 of its canonical JSON. Every dictionary is closed. Missing facts appear through omitted rows or specified nulls. Reject malformed requests. Identifier references are `wire.token` values. Times are inclusive ISO days. In the fictional cases the institution has already authenticated the accessible feeds, officer identifiers and document bindings, verified independent methods and established visibility. Unknown parties in unstructured addresses remain unresolved.

* Root keys `version` = `role-file/1`, `merchant` a full export packet, `fields` an array of zero to 100 projected observations and `reviews` an array of zero to 200 opinions. Use `merchant.asOf` for receipt and the review cutoff, `merchant.actionDate` for legal and operational effect. No retroactive knowledge. Exclude reviews and fields with `known` after the cutoff.
* Field keys `id`, `field`, `known`, `from`, `through`, `scope`, `origin`, `party`, `identity`, `site`. Unique IDs. Exact `scope` = digest of the entire `merchant.proposal`. A field always belongs to this submitted file. Wrong bindings remain queries even if another matching field exists. Multiple current fields per slot are possible. `origin` identifies the source family. `site` is an identifier of the documented node for this field. Sites may legitimately differ. It is not a country inference. A candidate `party` must reference a local organization and `identity` is the digest of its exact entity dictionary. Both are null for a free-text, inaccessible or unresolved slot. No raw name or address is required. No identifiable private values allowed.
* Review keys `id`, `target` (a field ID in this packet), `binding` (digest of that exact field including its dates and role), `known`, `from`, `through`, `origin`, `reviewer`, `result` = `clear`, `question` or `stop`. Unique review IDs. A failed or pending internal objection is not a finding of illegality. Each current accessible review must be bound to that field and not predate its receipt. The reviewer examines the party, site, role, documented permission and local conditions. Opinion provenance different from the field is necessary for positive corroboration. A shared issuer across unrelated checks is allowed. No requirement for independent origins between distinct fields. The caller must establish actual independence. An adverse current instruction with an exact binding requires a hold even if it comes from the same source. It does not require a matching positive grant.
* Dates satisfy `from ≤ through`. A field or opinion outside its effective period does not count for the intended action. In this **point-in-time** normalized extract only currently effective entries are active. An inactive row cannot displace an active row. Supersession, prior objections and withdrawals must be adjudicated in the source system, including carry-forward of unresolved issues as active entries. This tracker cannot establish whether the source has done so. Missing, unreported or omitted transactions are outside the evidence. No generic cancellation of one reviewer by another.
* A current review of an inactive or later field cannot establish the role. A current opinion on a field absent at this date raises an inquiry. Wrong binding or timing needs reconciliation. Party mismatch with an existing proposal role is a hold only when both identities are resolved for the correct scope. Invalid or missing identity, mismatched scope and unresolved roles require inquiry. Unusable review evidence cannot establish a stop, except that a bound stop on the relevant active field remains a stop regardless of other reviewers or an unresolved party.

### Required slots

This limited agreement requires one current, resolved party and one site per slot. Several independently documented rows referring to the **same** pair are admissible with review of each. Different resolved parties or sites for the same slot require a hold. A legitimate split delivery needs new scope outside this agreement. No link from a group company or similar name.

| Field | Scope test |
| --- | --- |
| sale.buyer | proposal.roles.buyer |
| invoice.billTo | separate billing party |
| cash.remitter | proposal.roles.payer |
| move.consignee | proposal.roles.consignee |
| move.deliverTo | separate physical recipient |
| work.processor | separate assembly or test provider |
| title.owner | proposal.roles.owner |
| site.operator | proposal.roles.operator |
| account.user | proposal.roles.endUser |
| benefit.recipient | separate economic beneficiary of compute |

Each of the four separate roles may have a different identity or site, even if a different proposal role names another organization. Different roles may belong to one organization. A clean buyer screen is not evidence that its other functions or sites were reviewed. A free-text party is represented by nulls and an origin, with no attempt to extract a person or address. `field` values outside this table are invalid. An institution using this pilot must enumerate source columns separately before relying on this schema.

### Required treatment

No active record, wrong scope or identity, an absent independent clear review, an unbound or mistimed review, or a current `question` requires `seek-evidence` unless a stop dominates. An exact current `stop`, a conflict inside the slot, or a resolved contradiction to the proposal requires `hold-proposal`. A slot with no such issue supports `human-review` only on independent, complete current documentation. No partial signal can cure an adverse decision. Combine the ten slot routes and the underlying merchant route, using hold before ask before review. If there is contradictory evidence, retain both records in the internal rationale. Every result must supply `handoff`, `permissions`, `slots` keyed by field, each with `handoff`, and `merchantHandoff` with the independent result. Invalid input raises `ValueError`. The entry point will be `wse.commerce.parties.assess(file)`.

## Challenge and controls

An independent machine reviewer freezes its own separate inputs, expected decisions and a baseline before the candidate sees the keys. Use `wse.commerce.library.case("export")` as a merchant example and treat all cases as synthetic. No edit to earlier studies. Compare a competent worksheet with identical information. Additional comparators may test information loss. An absent role does not establish a hidden recipient.

Count separately mandatory holds missed, unresolved evidence promoted, eligible controls delayed, false holds, wrong slot, invalid inputs accepted and permissions. Require zero of each on this acceptance set. Require a valid eligible control and a withheld-information contrast. Test the negative control of a secret change that leaves all admitted records identical. Do not give projected truth to either procedure. Measure the incremental value of existing field access, not claims about staff speed or hypothetical fines. Keep the first record even if a correction is justified.
