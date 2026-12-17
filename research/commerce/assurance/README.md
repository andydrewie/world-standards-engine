# Two advances, one balance sheet, one unseen fact

**What the arithmetic can settle, and what a reviewer still needs to know**

[繁體中文](zh-Hant.md) · [Agreed facility test](../record/facility.md) · [Timing design](../experiments/design.md) · [Frozen statements](CapitalTargets.lean) · [Replay receipt](replay.json)

**If two lines share 100 cents of net recovery, a warehouse draw of 60 leaves at most 40 for production.** In the example below, the two lines could each support 60 if the proceeds were independent. The difference comes from a premise about legal rights. The mathematics cannot establish that premise.

A different limit applies when the admitted records look the same in two possible worlds. If a user changed in only one world and no reviewer can see any difference, every binary judgment based on those records must be wrong in one world. Asking for evidence is still possible. It may delay a legitimate transaction.

This separate research exercise checks both claims. Eleven propositions were fixed before proof attempts. A fresh Lean kernel replay accepted all eleven and their thirteen private helpers with empty transitive axiom lists. An independent arithmetic calculation, the public Python function and two executions of the Lean model agreed across 91,627 constructed rows. The proof is about the [mathematical model](CapitalModel.lean). The larger application was compared on those finite inputs only.

## How much room remains?

Assume integer cents, two nonnegative line limits, and signed remaining cash and gross headroom. The two advances are discretionary and proposed together. Existing commitments, prior claims, haircuts and priority judgments must already be reflected in the reviewed inputs. The proceeds are confirmed separate or a single established pool with a nonnegative cap. The same value cannot be counted twice.

The maximum joint draw is the minimum of cash headroom, gross headroom, the sum of the two line ceilings and, if shared, the net proceeds cap. A negative headroom means no draw is feasible, including zero. A zero ceiling with nonnegative headrooms permits a zero draw. Preserve that difference.

Take line limits 65 and 75, with 120 of cash and 120 of gross room. All amounts in this example are synthetic cents.

| Proceeds | Warehouse requested | Production requested | Largest joint draw | Largest production draw with warehouse fixed | Proposed split |
| --- | ---: | ---: | ---: | ---: | --- |
| Separate | 60 | 60 | 120 | 60 | Fits |
| Shared cap 100 | 60 | 60 | 100 | 40 | Exceeds joint room by 20 |
| Shared cap 100 | 66 | 30 | 100 | Infeasible | Exceeds warehouse limit by 1 |
| Shared cap 100 | 25 | 55 | 100 | 75 | Fits |

For any total through 100 in the shared example, one witness fills the warehouse line up to 65 and puts the balance on production. At 100 this yields **65 and 35**. Retaining the original warehouse request of 60 gives **60 and 40** instead. Both are mathematical possibilities. Any change of terms still requires review.

In the public Python contract, an absent pool can also occur when the relation is unknown. In the Lean model the constructor with no pool is reserved **only** for confirmed independent proceeds. Unknowns, partial optimistic limits, evidence selection, institutional authority and transfer restrictions are outside this model. The [Python implementation](../../../wse/commerce/facility.py) applies its separate missing-input and known-breach logic. A mathematical maximum confers no permission to fund, resubmit or instruct a bank.

## Exactly what was proved

The [targets](CapitalTargets.lean) quantify over natural-number draws and line ceilings and integer headrooms. There is no upper size assumption in the arithmetic statements. The separate public Python input contract is bounded. Each [theorem](CapitalProofs.lean) has the frozen proposition itself as its type.

| Frozen result | Meaning |
| --- | --- |
| `deficitExactly`, `infeasibleExactly` | The joint maximum is absent precisely when either headroom is negative. Equivalently, there is then no feasible split. |
| `requestExactly` | A split fits precisely when a maximum exists, each draw respects its own line, and the total respects that maximum. |
| `constructiveMaximum` | For **every** total from zero through the maximum, the explicit split above fits and sums to that total. No feasible total is larger. |
| `sharedRecovery` | Changing confirmed independent proceeds to a common pool clips the independent maximum to the pool cap. Infeasibility remains infeasibility. All other inputs remain fixed. |
| `residualExactly`, `residualAbsent`, `residualMaximum` | With the first draw fixed, the possible second draws are either empty or exactly zero through the reported residual. The reported endpoint is attainable and largest. |
| `substitutionBound` | If both fixed-first cases admit a draw, increasing the first line by *d* cents reduces available second-line room by between zero and *d* cents. The second line’s own ceiling can absorb some or all of the change. |
| `pairedErrors` | For every finite list of paired worlds whose admitted histories are equal within a pair and whose adverse labels differ, every deterministic binary classifier makes exactly one error per pair. |
| `triageFloor` | On an indistinguishable legitimate and adverse pair, the stipulated total interruption and miss penalty is at least the lesser of the two stated costs, even when a request for evidence is an option. |

### Why the last two results matter

The classifier can inspect the entire sequence of permitted observations through the deadline. The world identifier and hidden label stay outside its input. A common history forces the same answer. Opposite labels then imply one correct and one incorrect answer. The finite statement sums those errors, even for repeated pairs. This accounts for the deliberate pairing. It gives **no estimate of real-world error frequency**.

For the separate three-way decision, suppose a hold or evidence request on a legitimate file costs three units, and referring an adverse file to a person costs 100,000 units. The pair incurs at least three units under this scoring rule. Holding or asking on both costs three. Referring both costs 100,000. Seeking evidence on an adverse file has zero assigned penalty here even if nothing is detected. This is a deliberately favorable assumption for deferral. A zero cost makes the lower bound zero. No actual delay, damage, compliance outcome, or effective remedy is inferred.

In the [timing experiment](../experiments/README.md), the `clean` and `unreported` worlds have identical journals and different stipulated truth. The check compares the complete admitted packet and its delivery information, actor, evidence condition and date byte for byte before assigning common integer identifiers. Every cumulative prefix matched across six roles, four access conditions and nine days from 2 through 10 June 2025. That gives **216 paired prefixes**, of which 168 end on or before 8 June. These overlapping views are dependent. The binary question for every prefix is whether the hidden condition holds **at the option deadline** under rules 3 and 4 of the [timing design](../experiments/design.md). The 48 later prefixes are a retrospective control. They are unavailable at the deadline. A visible change to a final record breaks the equality assumption. In that control, a classifier using the change marker made zero errors on the pair, while a rule using only history length still made one. The right response to this limit is to seek a **distinguishing** authorized record if its expected value warrants the cost.

## What was checked against running code?

[The test program](vectors.py) creates only complete inputs, sets each optimistic companion equal to its exact limit, and calls `wse.commerce.facility.allocate`. It compares status, requested total, raw joint ceiling, maximum and remaining production capacity. A [standalone Lean bridge](CapitalRuntime.lean) computes status from the proved fixed-first interval, reports the same monetary fields and returns the constructed split at the maximum. It runs both interpreted and compiled to a temporary executable. The bridge is used only for this study.

| Class | Rows | Supported | Blocked | How the reference was obtained |
| --- | ---: | ---: | ---: | --- |
| Small exact grid | 86,400 | 5,480 | 80,920 | Enumerate every feasible split and take the actual maxima. |
| Adjacent cents | 2,916 | 884 | 2,032 | Independently search the feasible interval around the two requests and each ceiling. |
| Public input extremes | 2,304 | 328 | 1,976 | Include zero, one cent, the upper limit, one cent below it and a negative headroom at the signed limit. |
| Worked examples | 7 | 3 | 4 | The original specification example, the four rows above and a deficit in each headroom. |
| **Total** | **91,627** | **6,695** | **84,932** | All three computations agreed with the independent reference. |

The first grid uses requests 0–4, each headroom −1 through 4, each line 0–3, and either independent proceeds or a pool of 0–4. For larger inputs the reference searches for the last attainable total. To test a candidate total, put as much as possible on the **second** line and check the remaining first draw against every inequality. An independent search fixes the warehouse draw and varies production. These procedures provide a check on the direct minimum formula. Before the final comparison the endpoint grid was extended because its first draft combined two near-maximum demands and therefore included only blocks. These examples were developed with the implementation visible.

Across the full grid, **27,682** rows had no feasible draw. In **42,861** more a joint maximum existed but the requested warehouse amount was infeasible. The other **21,084** had a well-defined second-line ceiling, including proposals above that ceiling. These are counts of designed test rows. No business incidence can be estimated from them.

Two binary rules were exercised over the identical histories, one using length parity and the other looking for an added marker. Each made 216 errors across the paired histories. Sixteen pairs of penalty inputs drawn from 0, 1, 3 and 100,000 were checked for all three actions. The finite tests illustrate the proof and the chosen scoring. The model leaves reliability of the projection and underlying evidence to other controls.

## Reproduce and inspect

Run at the repository root with Python 3.12 and Lean 4.24.0, including its matching `leanc`, on the path. The checker does not install tools, fetch records or change Lake configuration.

```sh
sha256sum -c research/commerce/assurance/frozen.sha256
python -B research/commerce/assurance/verify.py --check
```

Running the [checker](verify.py) without `--check` prints a fresh JSON report. The comparison checks all recorded results and source digests except the explicitly host-specific build hashes. A mismatch requires review of the changed version. The [record](replay.json) gives the source hashes, transitive dependencies, actual rejection messages, test counts and output digests.

- Commit `93a508e131a4c89ad2cfee6f034f979f73756ca4` fixed the [arithmetic contract](../record/facility.md). Commit `801aa4b176906522952d887d912da9cf562bf809` fixed this model, the eleven targets and the [manifest](frozen.sha256) before proofs. Its SHA-256 is `557d24d90e94046bf9d4faf9fb3bd26845320c40661d831e84a1bdf3e03aa07c`. The manifest also pins the root toolchain and timing design. The public arithmetic tested matches `b9a6c2b1cae772b17ee70ca78ae11fcaa2484625`. For `wse/commerce/facility.py`, only the bytes from `PAIR =` through the final line of `_allocate` are pinned. This covers the constants and both `allocate` and `_allocate`. It excludes later case handling. The receipt records the arithmetic separately from full-file hashes.
- The checker builds in new temporary directories with a clean Lean search path and trust level zero. [CapitalAudit.lean](CapitalAudit.lean) follows the repository’s [commerce checker](../../../engine/CommerceAudit.lean). It starts from Lean’s `Init`, reads module data and replays first the model, then the propositions, then the proof declarations. No proof module is imported by the audit. It checks exact types, imports, declaration kinds and transitive dependencies, including unused private theorems.
- **51 model declarations, 11 targets and 24 proof declarations replayed.** All named theorems and all thirteen private helpers have empty transitive axiom lists. The receipt separates named theorem dependencies, model symbols, targets and private helpers. For example, `substitutionBound` reaches `requestExactly`, `residualExactly` and `residualMaximum`. The strict theorem-only check initially rejected an extra private definition generated by pattern matching. Direct case elimination removed it without changing a frozen statement.
- Four substitutions failed the source checks. Eight separately compiled controls were rejected by the audit. They test a missing theorem, a different proposition, an assumed result, an unfinished helper, an added axiom, an unused helper relying on propositional extensionality and two counterfeit definitions. The last two passed elaboration under altered definitions and failed kernel replay against the genuine ones. Deliberate placeholders occur only in generated rejection tests.

This is an independent replay within Lean’s own trusted kernel. The operating system, compiler, input parser, evidence and implementation of the business process remain outside the proved statements. The checker handles curated local sources. Do not use it as an isolation mechanism for untrusted inputs. No actual transaction, external verification network or practitioner judgment is certified here.
