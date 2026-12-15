# Independent challenges of the buyer file

[Inspect the first and corrected captures and repeat the comparison](../replication/)

These are 66 synthetic checks, separate from the [79 baseline requests and 14 histories](../challenge/README.md). A second machine reviewer froze two sets of expectations before invoking each suite. The [main](main.json) and [supplemental](roles.json) files preserve each original reason, input digest and expected findings. The gzip files store the same JSON inputs in the same order. The [test](../../../tests/atlas/test_treasury_crosscheck.py) verifies the locks, repeats every input, checks individual findings and specified adverse record references, and rejects any authority grant.

| Version | Exact main | Exact roles | False referrals | Missed required reasons |
|---|---:|---:|---:|---:|
| [Main first](main-first.json) and [roles first](roles-first.json) | 43/51 | 11/15 | 8/47 | 1/29 |
| [Main isolated](main-archived.json) and [roles isolated](roles-archived.json) | 43/51 | 12/15 | 8/47 | 1/29 |
| [After](main-revised.json) [corrections](roles-revised.json) | 51/51 | 15/15 | 0/47 | 0/29 |

The isolated first tests used `ee304bb` and `945d90f`, which have identical core modules. In the original roles run, an edit during a pair changed the provenance digest once. Its disposition did not change. The isolated rerun removed that ambiguity. The first corrected run used `c8f7727`. Neither role conformance nor putative document independence was assessed by a human. See the [rules for disagreements](../decisions.md) and [additional criteria](../hardening.md).

- Five placeholder IDs, one requester/checker collision and two unrecognized provider roles reached human review incorrectly. A confirmed restriction still applies when a role is unclear. A second valid contact affirmation should leave a prior listing intact.
- One already insufficient cash balance lost the stress shortfall reason when the outflow schedule was absent. C2 still held the proposal. C3 now reports the upper bound.
- After correction the combined suites missed 0/18 holds and imposed 0/38 incorrect holds, with 12/56 valid results requesting more evidence. No invalid input was accepted (0/10). No case changed on replay (0/66). A supplied current register statement and common identity directory remain assumptions. One of the trust cases intentionally demonstrates the limit of an undated supplied statement.
- Run `python -m unittest tests.atlas.test_treasury_crosscheck -v` from the repository root after building the Lean targets. The private independent package retains earlier outputs, scripts and full-pair digests. These correlated cases do not estimate transaction error rates, savings or adoption.
