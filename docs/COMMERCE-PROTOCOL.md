# The commerce decision protocol

[繁體中文](COMMERCE-PROTOCOL.zh-Hant.md) · [Run the review](COMMERCE.md) · [Independent reader](../research/commerce/consumer/) · [Reproduction](../research/commerce/VERIFY.md)

**Internal advisory profile v1 · private research edition.** This is an implementable exchange format between a submitting team, an evaluator and a reviewer. It covers one action and an optional earlier version. The holder of an order, a bank and an export reviewer can have different information, duties and clocks. Each must review its own action. No message in this profile authorizes anything.

## One case, two reviews

The fictional seller will ship 800 AC-8 devices from the US to Singapore for USD 4 million. The reseller remains buyer, payer and consignee. The proposed end user changes. The operator stays the same. On 15 December 2026 two versions of the same order produce the following results.

| Internal records | Revision 1 | Revision 2 |
| --- | --- | --- |
| Read the request | [Original](../cases/commerce/export.json) | [Changed end user](../cases/commerce/evidence/changed-user.request.json) |
| Read the evaluation | [37 checks](../cases/commerce/evidence/export.result.json) | [37 checks](../cases/commerce/evidence/changed-user.result.json) |
| What is unresolved? | No selected check is open | 18 open, including identity, ownership, end use, screening and license fit |
| Next reviewer | Authorized human | Seek evidence for the revised user |
| Can the evaluator release the shipment? | No | No |

[Small machine summary](../cases/commerce/evidence/summary.json) · [Complete change report](../cases/commerce/evidence/change.json)

**19 findings need reconsideration, 18 are unchanged, 17 retain support.** One unchanged test, `ear.permission`, remained outside the branch. It contributes no positive support. The product classification and custody records can still be useful. An unchanged company name on a sales order cannot vouch for a new user. A favorable result is confined to the checks actually run.

After [setup](COMMERCE.md), verify the bytes, the two evaluated decisions and the separate reader from the repository root.

~~~sh
python -m research.commerce.record.walkthrough --check
d=cases/commerce/evidence
node research/commerce/consumer/check.mjs "$d/change.json" \
  --previous cases/commerce/export.json --request "$d/changed-user.request.json" \
  --expect 900f9c480d0c2c006b7d013034660907e52ca344df1519f92b7cc78787134679 \
  --challenge end-user
~~~

The code example fixes the expected digest for this edition. In service, a reviewer would need an authenticated pin supplied separately. An untrusted sender can recompute a hash. The [earlier conformance specimen](../research/commerce/consumer/export.report.json) belongs to an earlier evaluator build. Its digest is deliberately different.

## Submit a request

The normative shape is generated from [schema.py](../wse/commerce/schema.py) using JSON Schema 2020-12. Obtain the three actual schemas and the executable rule register locally.

~~~sh
sdir=$(mktemp -d)
for s in request result change; do
  python -m wse.commerce schema "$s" > "$sdir/$s.json"
done
python -m wse.commerce registry
~~~

1. Set `version` to `wse.commerce/1`. Pin `policyId` to `merchant/2`. This synthetic mandate illustrates limits, recovery time and review separation. It has no standing at an actual institution. The profile is closed. Reject unsupported versions, missing required fields and extraneous fields in closed objects. Use `null` only where the schema permits an unknown.
2. Specify `action` and `proposal`. Supported actions are `export`, `advance`, `reserve`, `factor`, `inventory`, `po`, `credit`, `guarantee` and `acquire`. Keep IDs stable. Pin the purpose, order, contract, item, lot, amount, quantity, route, account and other subjects. Amounts in `Minor` are integer US cents. `Bps` means parts per 10,000. A maximum under one constraint leaves every other test in force.
3. Set `actionDate` to the day under review and `asOf` to the last knowledge day. Use ISO calendar dates with four-digit year and two-digit month and day. The base profile has day resolution. A claim first recorded tomorrow cannot establish today's knowledge. For exact filing and wire times use the separate [filing](../research/commerce/edgar-clock/) and [settlement](../research/commerce/wire-test/) studies.
4. Declare `entities` and the ten `proposal.roles` separately. Buyer, seller, payer, beneficiary, consignee, owner, operator, end user, controller and financier can differ. Use the same entity identifier only when justified. A payee is not necessarily the ultimate economic beneficiary. Billing, organizational hierarchy, indirect parties, compute grants and economic rights need specific evidence. See [party checks](../research/commerce/roletrial/) and [the indirect purchaser test](../research/commerce/principal-test/assessment.md).
5. Bind `links` to the exact subjects required by the [action profile](../wse/commerce/profile.py). Attach both the original assertion and its independent check in `evidence`. Supply `terms` and `finance` plus applicable `regulatory`, `custody` and `operations` data. The evaluator consumes declarations about records. It cannot discover omitted facilities, inspect a physical item or contact a registry.

### How much weight can one record bear?

Each record binds an ID to a link, issuer, origin, source, role, kind, reviewer, method, scope, access, disclosure permission, knowledge and validity dates, withdrawals, corrections, value and limits. The seven kinds are `fact`, `declaration`, `assumption`, `estimate`, `forecast`, `interpretation` and `decision`. A label describes how a party presents the statement. File authenticity and real-world truth require separate investigation.

For a paired assertion, the claimant may supply a declaration or fact. The verifier must report a fact using the prescribed method. Check reviewer separation, provenance, inspectability, applicability, effective dates, withdrawal and the latest relevant event. Two attestations sharing a declared original or tracing back to one another cannot serve as independent corroboration. Two parties hiding a common origin can still fool the check. See the [rules](../wse/commerce/evidence.py) and [independent challenge](../research/commerce/challenge-current/).

Corrections name previous record IDs in `supersedes`. Keep the same issuer, role, link and scope. Record a strictly later day, retain the original, and submit both. A replacement must satisfy the applicable admission rules before it can displace an objection. An expired correction cannot revive its predecessor. A new subject requires new support. Never relabel original evidence to fit a proposed change.

## Consume the result

| Consumer needs | Read these fields |
| --- | --- |
| Proposed action, purpose and limits | `action`, `proposal`, `institutionalIntent`, `asOf`, `actionDate` |
| Who said what about whom | `entities`, `relationships`, `observations`, `model`. Start at a relationship, follow its record IDs and check its scope, limitations and dependent decision. |
| Why a condition matters | From `checks` read `id`, `question`, `state`, `reason`, `explanation`, `requirement`, `rule`, `owner`, `method` and `next`. Inspect `refs`, `inputs`, `sources`, `excluded` and both basis and scope digests. |
| Exposure and next action | Inspect `calculations`, applicable specialist outputs, `blocking`, `open`, `worklist`, `handoff`, `historical`, `limits` and `permissions`. Trace a proposed remedy back to the failed condition. |
| Can I reproduce it? | `requestSha256`, `reproducibility`, `policyId`, `engine` and `digest`. Preserve the original bytes and pin the exact source revision. |

Apply the following order to the base report.

1. Any `block` or `conflict` gives `hold-proposal`, including conflicting mandatory directions. Escalate to the identified owner. Gain has no power to negate a hold.
2. Otherwise a retrospective evaluation gives `reassess`. Its `historical` section reconstructs the then-visible portion of the submitted file on the same terms. Unversioned fields limit that reconstruction. To establish what an earlier reviewer actually saw, obtain the earlier file.
3. Otherwise any `open` gives `seek-evidence`. Missing support differs from a proven adverse fact.
4. Otherwise route to `human-review`. A `supported` condition is bounded by its evidence. An `outside` condition carries no finding on the excluded question. `approve`, `authorize`, `execute` and `publish` must all be false.

Malformed or unsupported requests give an error and no review. A successful process exit can contain a hold. If parsing, schema, digest, permissions, handoff consistency or replay fails, quarantine the result. Never interpret an error or absence of a report as clearance.

### Reconsideration and concurrency

`wse.commerce-change/1` carries both decisions, the outer handoff, unresolved history and five lists. Keep the same action and case ID. Knowledge cannot move backwards. Changed proposal or action date requires a higher revision. Re-evaluate both packets. Compare IDs, scope digests, basis digests, states and whether both reports are current. Record `added`, `removed`, `unchanged` and `reconsidered`. `retainedSupport` is a subset of the unchanged list. Respect the **outer handoff** even when the current file alone looks eligible. An omitted dispute, expired permission or payment in an earlier revision can change the result.

| Risk outside a pair | Companion interface | Independent input still required |
| --- | --- | --- |
| A fact disappears for two revisions | `sequence gap` and `reconcile` | Complete authenticated issue register |
| Two individually feasible orders compete | `batch shared` and `balance` | Holder's matching quantity and amount record |
| The same total conceals offsetting errors | `values offset` and `value-review` | Reviewed value basis by movement |
| Concurrent requests first see the same balance | `queue shared`, [local journal](../wse/commerce/pending.py) | External latest head and complete participation. Processing order can be costly. No live reservation. |
| The lender receives a late objection | `wire minute-after --at 12:01` | Actual timestamps, delivery, legal effect, terms and remaining ability to intervene |

The lender, exposure, custody, environment, case chronology and privacy studies have separate semantics. Run the appropriate companion. No baseline report embeds a complete bank, law or supply network assessment.

## Canonical encoding and trust boundary

Accept UTF-8 JSON, at most 2,000,000 bytes per decoded input. Reject duplicate members before constructing an object. No floats, exponent notation, NaN or infinity. Integers are exact between −(2⁵³−1) and 2⁵³−1. Require NFC. Reject Unicode categories Cc, Cf and Cs in decoded text, and keys `__proto__`, `constructor` and `prototype`. General limits are 24 nested levels from root depth zero, 512 members per object, 2,048 entries per list and 8,192 Unicode scalar values per string. The request tightens those limits to 128 entities, 64 links and 384 evidence records, among others.

Serialize with no spaces, no byte order mark and no trailing newline. Sort keys by Unicode scalar value, preserve array order and write ordinary decimal integers. Escape quotation mark and reverse solidus. Emit other permitted text as UTF-8. Hash those bytes with SHA-256 and use lowercase hex. Omit only the object's own `digest` for its digest. Include both nested digests in the outer hash. The request hash covers the entire request. A file's final newline is outside the canonical bytes. See [byte implementation](../wse/commerce/wire.py) and the [separate Node verifier](../research/commerce/consumer/wire.mjs).

Treat all reports and identifiers as untrusted private text. Default disclosure is `withhold`. The [signed receiver](../research/commerce/receiver/) covers a narrower purpose and recipient. A fresh signature can authenticate a false or incomplete assertion. A motivated recipient may combine many allowed outputs. Review the [disclosure experiment](../research/commerce/disclosure-test/) before designing any exchange. No automatic forwarding or on-chain publication exists here.
