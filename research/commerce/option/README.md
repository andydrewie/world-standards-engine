# Is three days of earlier access worth $80?

[繁體中文](zh-Hant.md) · [Calculator](../../../wse/commerce/option.py) · [Frozen design](design.md) · [Sensitivity table in cents](sensitivity.tsv)

**Only if something useful changes in those three days.** In the fictional receiving dispute, the bilateral file costs $150. The same observation is usable three days earlier through a network costing $230. If a competent desk needs one day to respond, both files support a request by the deadline. The network costs $80 extra. If the desk needs two days, only the network file arrives in time. The least net improvement covering that difference is **$80**. The first positive return needs **$80.01**. A refused request leaves the full $80 cost.

A decision-maker would need a defensible response timetable and a feasible commercial remedy before paying that premium. The $100,000 stress below is a hypothetical improvement after remedy costs, still before review costs. Every result compares the candidate with the baseline on **one invented lot**. No savings were observed.

## The same file, different clocks

The exporter can ask for an amendment through the close of 8 June 2025. The bilateral desk C receives the document on 4 June but has permission to use it only on 7 June. The network desk D can use it on 4 June. The local desk A first sees it on 9 June. Public-only B lacks the transaction record and a reviewed valuation. The [underlying journal](../../../wse/commerce/scenarios.py) is fictional. Common response times hold review capacity fixed.

| Response days for C and D | Can C ask in time? | Can D? | Incremental net if change succeeds at $100,000 | Net if it has no effect |
|---:|---|---|---:|---:|
| 0–1 | Yes | Yes | −$80 | −$80 |
| 2–4 | No | Yes | +$99,920 | −$80 |
| 5 | No | No | −$80 | −$80 |

With **one day for C and five for D**, only C is timely. Changing a process can lose an opportunity even when the observation arrives earlier. At that same hypothetical stake, D is worse by **$100,080**. The model gives both reviews zero response lag by default. The test grants no special processing speed to software.

At the 8 June cutoff, comparison A → D has one additional observation and **no measurable lead** on that observation. Only after A obtains the record can one measure its five-day difference. D costs $230 more than A. When the ordinary team already has identical records at the same time (`equal`), the access advantage disappears. The journal selects the free local route.

## Other outcomes worth testing

| File and cutoff | Comparison | Implication under the quoted stresses |
|---|---|---|
| Incorrect receiving record, 10 June 2025 | A → D | Both can now refer for human review. The withdrawn observation contributes no current signal. D already paid $230 and lost two elapsed days, giving **−$4,230** on a legitimate order. The file at 8 June was indistinguishable from the disputed one. |
| Missing independent inspection, 10 June 2025 | A → C | C paid $150 and was ready at the deadline. A still lacks support two days later. At $2,000 per day the legitimate-order difference is **+$3,850** so far. Break-even is $75 per day. The final wait is unknown. |
| Same missing inspection, 10 June 2025 | C → D | The inspection appears three days earlier in D but both were ready at the deadline. No opposing evidence emerged. D costs **$80** more. |
| Permission lapsed, 10 June 2025 | A → D | D's separate internal pause remains. It cannot recreate the disputed observation. The sunk lookup charge remains $230. An action taken before expiry is unobserved. |
| Changed user, 8 December 2026 | C → D | A serial check on 1 December leaves the user question unresolved by that check. An access record available on 4 December in D and 8 December in C matters for common response times of one through four days. |
| Instruction received, 11 April 2025 | A → D | Both desks knew on 9 April and must revisit permission and restrictions. The subsequent public filing cannot improve this comparison. Equal lags give **$0** difference. |
| Optimistic recovery forecast, 9 June 2025 | A → D | Neither has a reviewed recovery. Economic branches stay blank even though the commitment is known. |

A complete file and an unreported change are indistinguishable to the evaluator. Both can reach human review. The calculator cannot measure a loss from an event absent from both files. A timely signal also leaves actual correction, lawful performance, consent and enforcement unresolved.

## What the numbers mean

* The [trial contract](../record/nv-trial.md) supplies $4 million committed, including $800,000 released. $3.2 million remains unreleased. A separately reviewed fictional whole-lot recovery premise of $2.8 million would leave $1.2 million exposed. The stake ceiling is the least of unreleased cost and each desk's modeled whole-lot exposure. This limits the stress. It supplies no proof that a dollar is avoidable. The released amount remains at risk. No recovery is deducted twice.
* The [assumptions](assumptions.json) reuse the $100,000 stake and $2,000 daily cost from the [previous sensitivity](../experiments/README.md). There is no frequency, discount curve, realized price, cancellation clause or consent in this calculation. Use the same dollar basis and valuation date for all counterfactual inputs. A material change to recovery or timing would require a new appraisal.
* Let **G** be incremental value if an enforceable, lawful and feasible intervention succeeded, after lost recovery, displaced margin, replacement, amendment fees and financing costs. The modeled range starts at zero and ends at the smaller of the requested stake and stress ceiling. Zero covers refusals, no remaining alternative, and remedies available anyway. Harmful actions beyond the modeled fees and delay remain unpriced.
* Let **C** be the candidate's lookup charges less the baseline's plus one optional candidate surcharge. An observation is billed on first permitted selection, once per desk, even if later withdrawn. A zero fee on the ordinary file means no extra lookup fee is modeled. Staffing, integration, privacy, challenge and operating costs need separate evidence. Include them once if testing a surcharge.
* A live independent contradiction, independent adverse direction or applicable change reopening review can start a hypothetical response. The desk must still be entitled to use the record. General gaps and a desk's own pause cannot substitute. A desk is timely when its usable date plus its lag is no later than the inclusive deadline. A day is a calendar day. No intraday priority or actual request is inferred.
* Set **S** to candidate timeliness minus baseline timeliness, using 1 or 0. The effective-change branch is **S × G − C**. The no-effect branch is **−C**. A negative S makes the break-even amount an upper bound when the candidate is cheaper. Equal timing makes cost decisive. The legitimate-order stress is **−C − additional elapsed days × daily cost**. Never add these branches. Additional days run from the deadline to the first eligible human referral, excluding that day. Stop at the cutoff if still waiting. A censored difference need not bound the final net. The response lag affects the request alone.
* The maximum total surcharge covering costs in a given branch is its signed net plus the currently included surcharge, if nonnegative. A blank maximum means even a free add-on cannot break even, or the branch is unpriced. The daily bound rounds up for a minimum and down for a maximum in cents. A threshold can fall outside the tested range. Inspect `canBreakEvenWithinRange` and the strict `profitableStakeRangeMinor` separately.

### Data and authority

Every dated assessment invokes the [experiment](../../../wse/commerce/scenarios.py). The same permitted input must produce a matching [worksheet](../counterfactual-test/worksheet.py) and evaluator handoff. This agreement concerns the file review. The added economics are Python arithmetic evaluated separately. The calculator retains only daily charges and readiness flags for reusing prior assessments. These fixed journals never reopen a second access interval for the same observation and reader. No authorization to retain even those aggregates in real practice is implied.

The cutoff's shared records must have matching identities and content apart from channel and knowledge time. A positive lead means earlier use by the candidate. A single distinct nonzero shift is shown separately from unmatched records. Multiple different shifts remain disaggregated. No signal date survives removal from the current file. This conservative convention can discard an earlier possible request. It cannot reconstruct whether someone actually acted.

An exporter comparison is conditional only at or after the deadline with reviewed valuation premises on both sides. The desk can inspect evidence and charges earlier. Other actors have no modeled benefit. All permissions remain false. The trial accepts no customer ledger, authenticates no external input and establishes no commercial right. The [issuer-specific research](../nv-finance/economics.md) and [public chronology](../nvidia/timeline.json) remain separate. No historical company amount, counterparty receipt, contractual option or loss avoided enters this model.

## Reproduce

With the [local Lean executable](../formal/README.md) already built, run from the repository root. The optional JSON output carries all four handoffs and both lag sweeps. `sensitivity` varies the candidate lag while holding the baseline fixed. `matchedLagSensitivity` varies both together. Currency fields ending in `Minor` are integer USD cents. Use an explicit date to avoid the original trial's earlier focus date.

~~~sh
python3 -B -m wse.commerce.option receipt --as-of 2025-06-08 --baseline C --candidate D --baseline-days 2 --review-days 2
python3 -B -m wse.commerce.option clerical --as-of 2025-06-10 --zh
python3 -B research/commerce/option/check.py --check
python3 -B research/commerce/option/grid.py --check
python3 -B -m unittest tests.commerce.test_option -v
~~~

[16 new combinations](challenge.tsv) and their expected outputs were [pinned](lock.json) before implementing the calculator. The implementer already knew the journals and designed the questions. This tests new combinations on familiar data. It provides no independent audit, blind validation or estimate of commercial performance. The [first capture](first.json) matched **192 of 192 fields** across 16 rows. Its [source snapshot](first-source.py.xz) is compressed for inspection. The checker verifies its hash without executing it, then scores the current implementation against the same key. No first-run failures were observed.

After that capture, the current version added daily and surcharge limits, matched lags, reuse of aggregate daily totals and expanded bilingual display. The [tests](../../../tests/commerce/test_option.py) include exhaustive small-cent enumeration and negative controls. The [separate grid](grid.py) runs two comparisons on eleven histories at two cutoffs, then reverses the desks to check monetary signs. It gives 40 conditional rows and four unpriced rows. Each conditional row has six matched-lag alternatives. A dash means unavailable, and the delay flag is 1 when either wait remains open. Repeated cases and sensitivity alternatives must never be summed or treated as independent observations.
