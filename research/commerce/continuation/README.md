# Service can outlast permission to start

[繁體中文](zh-Hant.md) · [Test agreement](../record/continuation-plan.md) · [Formal targets](PoolTargets.lean) · [Recompute](verify.py) · [Results](results.json) · [Terminal and browser](../../../docs/COMMERCE.md)

**One of the cleanest ways to get a downstream decision wrong is to verify the wrong event.** A service provider may stop a new launch, continue a previous allocation and owe its customer exclusive use. Those are three separate questions.

Consider a synthetic order for 800 additional devices worth $4 million. This is the total price, with no information here about an avoidable loss. Before referring the order, the institution wants evidence about 1–8 December at an existing site. The promise covers a particular reserved share. Any allocation of that share to another account counts as outside provision, even when idle. The proposed equipment has yet to ship. This is a contractual exercise. It establishes no statutory requirement or actual conduct.

## Try the three outcomes

In **Transaction → Service rights**, select **Does removing access end service?** Open the illustrative evidence or submit an edited file in the local evaluator. Permission to start is absent in all three cases.

| Earlier capacity | What reaches the reviewer | Handoff |
| --- | --- | --- |
| `withdrawn` | Outside launches disabled. No one has checked prior occupancy and admissions. | Ask for evidence |
| `continuing` | An outside allocation was present at the beginning and is still reported at the close. | Hold the proposed repeat order |
| `cleared` | Two eligible sources confirm no outside allocation at the start and no admission by any route. Rights also have support. | Refer to a person |

A fourth case, `attached`, starts and ends with no outside allocation. An already running instance joined the reservation between those observations. Merely adding a closing snapshot would miss this. The reverse case, `permission-only`, reports technical eligibility without any actual outside allocation. The modeled terms do not independently prohibit that eligibility. An institution with a stricter technical control must review that requirement separately.

~~~sh
for f in withdrawn continuing cleared attached permission-only last objection; do
  python -m wse.commerce continuation "$f" --brief en
done
python -m wse.commerce continuation-example cleared | python -m wse.commerce continuation-review -
~~~

Use a new path for your own copy. Starting with `cleared`, change one witness's `attachments` from `absent` to `unknown`. Its confirmation falls away, even if `closing` is absent. Set `attachments` to `present`. The same source is now adverse. No identity, serial number or job history is needed for this experiment.

## Ask for the smallest sufficient statement

1. **State the promise first.** The subject, group, site, share, period, operator and duty must fit the proposed action. Do not equate an agreement for a quantity of compute with exclusive title to a particular machine.
2. **Keep classifications with the provider when possible.** For the outside population, check the opening allocation, allocation by fresh launch, attachment of existing instances and all other admissions. Include transfers, resumptions, restarts or migration when applicable. A complete answer on the last category is a strong premise. If the register does not cover one route, report unknown.
3. **Use a separate source per opinion.** Do not add two incomplete sources together to manufacture a full second opinion. An operator cannot be its own independent witness. A current confirmation needs the right scope, provenance, dates and permissions. The rights question still requires separate evidence. An adverse observation can stop the review on its own.
4. **Reduce before exchange.** The [adapter](../../../wse/commerce/continuation.py) can reduce the six values to one answer for this service condition. An authorized holder can instead supply that scoped `service-file/1` attestation directly. Retain the binding, issuer, role, provenance, coverage, knowledge and expiry. Omit the six internal classifications. The test independently recomputes that smaller file and gets exactly the same nested review on all 13 examples. Do not send the full result or original input. They are internal records. There is no outbound sharing service here.
5. **Challenge exceptions.** Ask for an authorized correction with the original interval and source reference. No single current snapshot can tell whether an earlier objection was withheld. Revocation of access to a report is not resolution of what it reported.

`continuation-file/1` carries an ordinary service file plus up to 64 scoped observations, inside the 128-record total. The [fixed specification](../record/continuation-plan.md) defines every field. `continuation-review/1.1` carries the ultimate handoff, a strictly internal view of permitted source reductions, the combined service result and reproducibility references. `review.records` controls reliance. `observations` preserves the classifications on a visible but mismatched mandate for reconciliation, with zero evidentiary effect. An admission marked `mandate-mismatch` or `different-scope` cannot substantiate what happened on the requested file. The binding is a content comparison. It does not authenticate the person supplying it.

## A falsifiable claim about evidence

Imagine an interval represented by a starting state and changes. At every instant the state distinguishes zero outside allocation from at least one. The trace contains fresh launches, attachments, other admissions, final clearances and unchanged states. Actual provision includes the beginning and the end. An explicit report of provision at either endpoint or through an admission is adverse. If all four opening and admission answers are clean, a closing observation is unnecessary **unless it contradicts them**. Otherwise the outcome stays open.

We [froze](frozen.sha256) the [state definitions](PoolModel.lean) and [eight statements](PoolTargets.lean) before the [proofs](PoolProofs.lean). They range over arbitrary finite traces. In particular, every open answer admits two compatible histories. One has outside provision, the other does not. The proof constructs both. The only internally impossible pattern is a reported active close despite a clean opening and all three admissions denied. The permission value can vary three ways. An impossible report triggers challenge. It establishes no real allocation.

[Kernel replay](PoolAudit.lean) loads the modules as data, checks exact theorem targets and rejects new axioms. The two generated exclusions are an execution worker and an unused constructor equality. Six named results depend on Lean's propositional extensionality. The counterexample and the independence of technical permission use no axioms. A well-formed theorem of the wrong type must fail the independent check. These claims concern the formal trace. Neither the real system inventory, the trustworthiness of the sources, commercial terms, evidence permissions nor the entire application is proved.

### Independent reductions

Six three-way classifications give 729 codes. We generated the compatible complete observations by tracing sequences from both opening states. Three distinct types of admission and a final clearance suffice to realize each attainable complete pattern. The [checker](verify.py) evaluates every partial code against every compatible complete pattern. The Lean interpreter, native compiled Lean, product adapter and a conventional register agree on the three-way routing input.

| Compatible histories | Codes | Action on this statement |
| --- | ---: | --- |
| All clean | 6 | Supply a confirmation for the eligibility check |
| All show provision | 630 | Record an exception |
| Both clean and adverse | 90 | Request the missing evidence |
| Internally inconsistent | 3 | Preserve the exception and identify the contradiction |

Deleting launch permission changes **zero** of the 729 reductions. Deleting any one of the four opening and admission fields changes 54 each. Six confirmations become unknown and 48 exceptions become unknown. Removing the closing column could hide all three contradictions and turn 45 other exceptions into questions. A check can be unnecessary to establish a favorable fact and still matter for catching erroneous reports.

We also restricted the 62 complete patterns to 46 in which an outside launch never takes place without new-launch permission. Among four cases with that permission absent, no fresh launch and clean endpoints, three include an intervening attachment, another admission or both. The fourth is clean. These are selected logical possibilities. Frequencies, platform feasibility and the price of obtaining the records are unknown. Current facts do not justify giving this mechanism to a historical reviewer in April 2025.

### A negative result for selective disclosure

A single statement about whether any of eight days has an outside allocation is very small. Nevertheless, an answer indicating none is enough to reveal all eight daily states. We enumerated the 256 binary histories. For every disclosed answer sequence, a daily state is determined only if every compatible history agrees. Count these states across all 2,048 history-day positions.

| Permitted schedule | Distinct reply patterns | Entire histories identifiable | Daily states determined |
| --- | ---: | ---: | ---: |
| One full period | 2 | 1 | 8 |
| Repeat the identical period eight times | 2 | 1 | 8 |
| Two halves | 4 | 1 | 128 |
| Five overlapping four-day periods | 16 | 4 | 288 |
| Eight daily periods | 256 | 256 | 2,048 |

No identities, actual event times or real devices are involved. A minimum window by itself is inadequate. Agree on the claim and fixed period beforehand. Review the combined release history across permitted recipients, including changes in handoff and request timing. Consider a confidential qualified reviewer if the minimal statement itself exceeds the grant. This demonstration has no cross-institutional privacy accountant, independent timestamp, resistance to restoring old state or authenticated counterparty service.

## Reproduce and challenge

From the repository root with the pinned Lean toolchain and the commerce evaluator built, run the following.

~~~sh
python -B research/commerce/continuation/verify.py --check
python -B -m unittest tests.commerce.test_continuation
~~~

[First comparison](observed-8432eef.json) · [Repaired comparison](results.json). Each study keeps its own denominator. A separately designed [challenge](../continuation-test/README.md) retained the nine omitted visible observations in the first score and a disputed self-report. The repair preserves the visible information without counting it in the mismatched review. A known operator reporting an adverse finding under the reviewer role now triggers a role dispute and preserves the objection. A record learned after expiry is flagged separately. It cannot earn favorable credit on a current transaction, but it can still require investigation.

**Decision for product development.** Ask first whether the incumbent already has the relevant capacity register, matching agreement, reviewer and means to reach the action owner before commitment. If yes, the correct conventional procedure gets the same answer. Test a smaller outside statement only if it resolves a specific gap that matters before the deadline.
