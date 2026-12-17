# What did an earlier record buy?

[繁體中文](zh-Hant.md) · [Design locked before scoring](design.md) · [Daily decisions](observations.json) · [Removal tests](effects.json) · [Separate blinded assessment](../counterfactual-test/README.md)

The disputed record reached the desk on 4 June. The exporter could use it under a bilateral agreement on 7 June. An amendment could still be **requested** on 8 June. The ordinary local file arrived on 9 June. In this invented case the third day gained by the network moved the inquiry earlier, but a bilateral reviewer with at most one response day could also ask in time. [A slower response changes the comparison.](../option/README.md) Reproducing the same information arrival locally removed the entire timing difference.

## A test of information, timing and cost

The desk considers a fictional $4 million order. It has already released $800,000. A separately reviewed $2.8 million recovery premise would leave $1.2 million exposed against a $1.5 million limit. A forecast does not meet that evidence requirement. Public readers in the experiment receive the same hypothetical terms and no independent valuation. A real outsider might lack even the proposal.

| Condition | Information the reviewer may use | Adverse histories stopped out of five | Legitimate histories stopped / unresolved / referred out of four | Unready date checks on legitimate orders, starting on the deadline |
| --- | --- | ---: | ---: | ---: |
| A | Ordinary local file and public record | 1 | 0 / 2 / 2 | ≥6 |
| B | Public only | 0 | 0 / 4 / 0 | ≥12 |
| C | A plus bilateral grants | 3 | 1 / 0 / 3 | 2 |
| D | C plus a hypothetical permissioned network | 4 | 1 / 0 / 3 | 2 |

Each column compares information access. **The [independently authored worksheet](../counterfactual-test/worksheet.py) and the kernel made the same recommendation on all 4,152 matched views.** Both depend on the same admission filter. The filter was separately checked for actor, cutoff, channel, purpose and permissions. There were 78,061 excluded record instances (many repetitions across dates). Neither procedure can authenticate a custodian, compel reporting or execute a transaction.

The table scores the exporter at each commercial deadline. All five adverse B files requested evidence without identifying the hidden problem. The remaining adverse A, C and D files went to human review. The result against **unobserved truth** differs from accuracy on **submitted mandatory evidence**. The comparison has 11 invented histories, 173 history-days, six roles and four conditions. It is a developer-designed stress test. The 81 independent groups remain separate. These numbers are unsuitable as estimates of incidence or average waiting time. A lower bound includes unresolved cases through the last observed date. A and B include both June 8 and 10, giving at least six and twelve unready date checks. Only two full days have elapsed per unresolved case at the final reading. The [elapsed-time convention](../option/README.md) therefore gives at least four and eight completed days, respectively. Never multiply inclusive observation counts by a daily financing rate.

* **Unreported tenant.** A clean file and an unreported change have byte-identical evidence. Both reach review in D. A fresh device check alone misses a different authorized user. A separate access register in `tenant` exposes the discrepancy on 4 December, four days before the hypothetical deadline. A device identifier does not identify its economic beneficiary.
* **False conflict.** An incorrect receiving record is withdrawn on 10 June. A stop lasted two days beyond the deadline in C and D. A recognized correction resolves the contradiction. Counting every earlier stop as a financial benefit would reward a needless delay.
* **Permission withdrawal.** D loses the right to consult the disputed record after 5 June. An independently permitted internal pause remains. Without separate retention authority the software must not recover details from an inaccessible history. An institution needs a governed unresolved-case register before relying on this behavior.
* **Rule change.** The fictional 9 April instruction reopens two checks two days before the 11 April option. The public observer learns on 15 April. The January legislative request does not enact a restriction. There is no evidence about actual supplier receipt or option deadlines. The last two studies, instruction and valuation, are outside both hidden-truth denominators.

## Failure of the first removal test

Remove one family from the underlying journal and repeat permission checks and evaluation. Out of 44 exporter-deadline conditions per family, the route changed for **22** custody, **17** user and use, **15** commercial, **16** clearance, **3** warning and **15** valuation removals. At least one issue changed in 33, 33, 33, 30, 3 and 30 respectively. Do not add these effects. Losing one mandatory file can dominate every other change.

The first method removed signals only after the notice had already disqualified old opinions. It reported **zero** warning effects. Removing the original notice before the freshness check changes A, C and D for the April file. Both studies are preserved. The dates on a favorable opinion must now establish that both assessment and issue postdate a changed basis. Same-day ordering remains unresolved at daily granularity. The sealed previous trial still uses its original rule.

## Would I pay for that check?

An illustrative $230 fee applies to every search. Assume 80% timely access, a $100,000 avoidable downside, a 50% chance of effective action after receipt, a 1% conditional false alarm on legitimate timely checks and two days of delay at $2,000 per day. Treat the $100,000 as already net of recovery and time value. These inputs are deliberately invented.

If `p` is adverse prevalence and the current team preserves none of the option, the expected incremental value per search is `40000p − 32(1 − p) − 230` USD. At 1% the result is **+$138.32**. Break-even is `131/20016`, about **0.6545%**. Even ignoring false flags, the necessary joint probability of a successful $100,000 rescue is 0.23%. If a competent existing team can preserve the option at no cost or access never arrives, no positive benefit from this check remains. Of 108 unweighted parameter combinations, 54 cannot be positive even at 100% incidence. The eligible downside, timing, available remedies, operating costs and base rates are unobserved for NVIDIA.

## Reproduce

Run from the repository root with the [Lean kernel](../formal/README.md) ready.

```sh
python -m unittest tests.commerce.test_ledger
python -m research.commerce.experiments.study --check
python -m research.commerce.experiments.effects --check
```

The supplied histories are synthetic. The test harness knows their schedules. Only the fields returned for the selected role and date are review evidence. A journal commitment is a local integrity check. A custodian who replaces the records and the trusted receipt could defeat it. [Test source](../../../tests/commerce/test_ledger.py) includes this negative control.
