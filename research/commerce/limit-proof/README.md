# One balance, two requests

**Two individually eligible requests can exhaust the same remaining balance.** A line permits 5 devices and 11 USD cents. One device and 3 cents are already charged. The following example uses intentionally small integer amounts to expose both boundaries.

| Read or hypothetical update | Added units | Added cents | Arithmetic outcome |
|---|---:|---:|---|
| A alone | 4 | 8 | Exactly at both ceilings |
| B alone | 1 | 2 | Fits |
| A and B submitted together | 5 | 10 | One unit and two cents too much |
| B after actually reserving A | 1 | 2 | Fails against zero room |
| A after actually reserving B | 4 | 8 | Fails against 3 units and 6 cents of room |

The [frozen witness](LineTargets.lean) establishes the conflict with concrete, distinct movements. The general theorem covers any two requests that each fit when viewed alone but jointly breach any applicable ceiling. A guarded insertion against the updated book prevents the second insertion in either order. **The merchant review does not reserve anything.** Real protection needs a single authoritative register and an indivisible check and update or an equivalent concurrency control. Two successful reads, two receipt digests and two copies of the same spreadsheet cannot provide that guarantee. No theorem picks the winner or establishes operational authority.

[繁體中文](zh-Hant.md) · [Background and internal policy](../record/balance.md) · [Verified model](LineModel.lean) · [Statements](LineTargets.lean) · [Proofs](LineProofs.lean) · [Observed results](replay.json)

## What the arithmetic means

Assume one identified instrument line, reviewed whole-unit and USD-cent amounts, independently established movement identities and a trustworthy sequence of the admitted events. Every listed ceiling applies to the same totals. One limit can bind quantity and another value. Use the minimum of each dimension separately. A negative opening balance in either dimension precludes even a zero request. A known zero balance differs from a deficit. Allocated values can differ from invoice amounts.

A reservation of 6 devices for 9 cents can become 2 shipped for 3 cents plus 4 reserved for 6 cents. The charge stays at 6 and 9. Canceling all 4 unshipped devices removes 4 and 6. Returning the shipped 2 removes **nothing** from the charge. One device at an alleged rounded value of 1 or 2 cents fails the opening rate of 9/6 cents per device. This is a stipulated same-movement valuation rule. Separate movements may have different rates. Actual terms, amendments and possible reinstatement require independent review.

## Twelve statements checked in Lean 4.24.0

The file [frozen.sha256](frozen.sha256) covers the model and statements. Its digest `bca27d1923fb95b2905502a86ba4c651b38c65cd5fad6932d5488359c5c382d3` was communicated to the coordinating reviewer before proof attempts. The original mathematical scope was retained. A hash by itself cannot establish the date or authorship of this agreement.

| Names | What follows in the model |
|---|---|
| `jointBound` | The two-coordinate test on prior and proposed lists is equivalent to checking every ceiling individually against their combined totals. |
| `residualExact`, `edge` | The feasible increments are exactly the rectangle under the opening room, if it exists. Its upper corner fits. One more unit or one more cent fails even if the other increment is zero. |
| `replace` | A positive in-rate shipment within the reservation moves that amount from reserved to sent, preserving the charge. |
| `release` | Cancellation succeeds exactly for the full positive unused balance at the stipulated rate. It releases precisely that amount and preserves sent goods. |
| `noRestoration` | A positive in-rate return succeeds exactly when total returns stay within total sent. It records the physical return without reducing utilization. |
| `conservation`, `closed` | After any accepted sequence, reserved plus sent plus released equals the opening amount and returns do not exceed sent. No second reserve on this identifier or shipment from zero reservation is accepted. |
| `batchExactly`, `once` | A serial batch succeeds exactly when the new keys are mutually distinct, absent from the prior book and the joint load fits all ceilings. Its final charge is the old load plus the new batch once. Old and new identifiers cannot be reinserted, including those retained with zero charge. |
| `staleSnapshots`, `actualFork` | The counterexample above and the general two-order rejection property under serialized check and insertion. |

The model uses natural numbers without machine-size bounds. A nonempty list of ceilings and a single normalized opening entry per movement are assumptions on the supplied data. The theorem on new identifiers does not establish that two submitted IDs denote different physical shipments. Prior overuse produces no room. The production receipt preserves signed deficits separately. The abstract serial function returns an optional new book, with no mutation, priority, persistence, crash recovery, coordination or anti-replay service.

## Comparison to running code

[The checker](verify.py) compares interpreted and compiled [Lean](LineRuntime.lean), an independently structured [rational-price calculation](vectors.py) and the actual [balance check](../../../wse/commerce/balance.py) through the [production adapter](comparison.py). The independent calculation derives all values from the exact opening fraction and counts cumulative deliveries, returns and releases. It tests each ceiling directly. Both Lean runs agree byte for byte.

| Designed schedules | Rows | Within and fresh | Over at least one limit | Fits but ID reused | Invalid transition |
|---|---:|---:|---:|---:|---:|
| Small two-cap grid | 588 | 218 | 370 | 0 | 0 |
| Movement order and partial amounts | 380 | 25 | 0 | 0 | 355 |
| Around quantity and value boundaries | 36 | 16 | 20 | 0 | 0 |
| Fractional unit prices | 96 | 4 | 0 | 0 | 92 |
| Prior ID, including cancellation | 4 | 0 | 0 | 4 | 0 |
| Input-size extremes | 21 | 3 | 18 | 0 | 0 |
| Same-day order | 2 | 1 | 0 | 0 | 1 |
| Information cutoffs | 6 | 2 | 4 | 0 | 0 |
| Shared snapshot example | 5 | 2 | 3 | 0 | 0 |
| Mixed, seed 640106 | 360 | 126 | 222 | 12 | 0 |
| **Total** | **1,498** | **397** | **637** | **16** | **448** |

All comparisons agreed. Invalid histories compare rejection only. Production can still detail the individual error and conditional amounts, while the model returns no completed movement. On accepted histories the comparison covers utilization, total demand, binding numeric ceilings, available capacity, individual and joint arithmetic, guarded final load, and reserved, sent, returned and released quantities and values. The Python adapter separately checks signed shortfalls, binding ties, error attribution, permissions and the conditions for showing supported remaining room.

The 1,498 distinct production schedules normalize to 1,497 model rows. Two different knowledge dates expose exactly the same admitted shipment. On the 1,050 valid histories, 358 joint breaches occurred despite every candidate fitting on its own, 696 had different binding instruments for quantity and value, 181 had at least one tie and 68 had a prior deficit. These counts overlap. Of 37 ID reuses, 21 also breached a ceiling and are counted in that column. No business frequency, avoided losses, software verification or statistical coverage follows from these constructed tests.

### Limits of the bridge

* **Chronology matters.** The standalone Python check filters entries to those known at the cutoff. A fully submitted export batch instead requires a cutoff-only snapshot. For one movement on one day the input sequence breaks ties. Reserve 2 for 4, ship 1 for 2, cancel the last 1 for 2 leaves room for a new 1 for 2. Cancel that same 1 before shipment and the attempted partial cancellation fails. Require a trusted sequence when the date cannot distinguish the order. Neither an earlier effective date nor an arbitrary sort establishes that sequence.
* **Proof and scope remain external.** The normalized bridge supplies positive, ordered movements and already reviewed ceilings. The formal proof begins after grouping, evidence, valuation, term eligibility, identity and permission decisions. A false complete register, two names for one movement or copied evidence are outside its guarantee. Only new postings are checked for freshness. An invalid stream never earns a positive result by losing the offending row.
* **The arithmetic is one condition.** Nineteen production-only checks cover stale, copied, incomplete, malformed and dated cases. Fifteen [export examples](../../../wse/commerce/allocations.py) compare the arithmetic with the complete order review. Overlapping serials, changed user or denied license still stop a batch even when the balance fits. A restricted file or unverified valuation still needs evidence. Two receipt probes reject a changed register and a future entry in a purported cutoff snapshot. These tests are outside the Lean theorems.

## Reproduce

Use the repository's Python environment, its already built merchant kernel for production tests, Lean 4.24.0 and matching `leanc`. No installation, network call or change to the main Lean build is required by this supplement. From the repository root run

```sh
(cd research/commerce/limit-proof && sha256sum -c frozen.sha256)
python3 -B research/commerce/limit-proof/verify.py --check
```

Use `--lean /absolute/path/to/lean` if necessary. `--proof-only` skips the production comparison. `--root` supplies an alternate checkout and `--temp` an existing temporary parent. A full fresh replay took about 17 seconds on the development machine. Without `--check`, the script prints a new JSON report to standard output. The recorded Python source digests are provenance. A later source change is reported separately from any change in tested behavior.

The [audit](LineAudit.lean) initializes a fresh environment from `Init` and replays 140 model declarations, 12 exact propositions and 55 proof-module declarations. It checks transitive axioms for every replayed declaration, including private helpers. All lists are empty. Six compiler-generated recursive workers and five generated `mk.injEq` shortcuts are excluded by explicit name **before** kernel replay. A proof relying on one cannot replay there. Compiled execution is measured separately. The checker rejects a deliberately true theorem of the wrong type in a disposable proof copy.

Development notes. A first witness proof used numeric equality elimination that pulled in propositional extensionality. A constructive strict inequality discharged the same fixed target. A first audit encountered automatically generated recursive workers, equality shortcuts and equation lemmas. The final audit excludes only the eleven named compiler artifacts and rechecks the generated proof equations and splitters. These stages did not alter the frozen propositions. The finite comparison was developed with the implementation visible and is independent in method, without practitioner validation.
