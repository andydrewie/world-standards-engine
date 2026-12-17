# Can a later record change yesterday's facility review?

A warehouse advance and a production advance use one facility. The joint reviewer must identify the exact file available for inspection. A bank still examines its undertaking separately. The [trial agreement](../record/facility.md) and [decision 14](../record/decisions.md#14--a-correct-ceiling-can-sit-on-the-wrong-file) distinguish the reviewer's own known terms from events learned later.

## Findings on 17 December 2026

The first two failures were reproduced at HEAD `0d42b5bccf462d88e2474b0c329d85b3e5e07658`, with facility.py SHA-256 `458b6ff82b6d79def7bf98765530fbc70a202a3c888b23d7efb891e7a7d6f117`. The original two-probe script had SHA-256 `4ffb83ac7d1a9debb1ae13286c3eb27770434a3bc1015d6765c72b5ee3294fb4`. The [repository tests](../../../tests/commerce/test_crosswalk.py) reconstruct both and cover adjacent failures found during the review.

| Change to the synthetic case | Observed failure | Result after repair |
|---|---|---|
| On a 20 November file, add a component count withdrawal learned on 23 November. | The desk still referred for human review. The joint opinion became `different-terms` and sought evidence. | The 20 November file remains usable. A withdrawal learned at the cutoff changes it. |
| Flip the value of a separate private account record from true to false. | Same false change to the joint opinion. | The authorized file is unchanged. A competing grant on the **same source** still opens the desk's permission check. |
| Add a later withdrawal to a plant statement or its separate review. | Either field invalidated the earlier opinion. | Each withdrawal enters on its own knowledge day. An unreleased review is absent. |
| Replace the plant reviewer, review receipt day, instrument or issuer while preserving numeric signals. | The stand-alone comparison retained support. | The changed source file reopens that check. |
| Add a later cash or custody record only to the warehouse file. | The join raised an inconsistent-file error before returning the bank clock. | The visible files agree. An additional restricted custody event still prompts coverage review. |
| Recompute a matching hash for an earlier review after a visible withdrawal. | The joint opinion was labeled usable. | Its issue date predates the file. Recomputing the hash cannot establish timely receipt. |
| File a claim on an identified right to proceeds after the joint opinion was issued. | The stale opinion ceased to supply the search term. The joint asset check showed support while the crosswalk sought evidence. | A visible assertion can identify an adverse claim to investigate. The conflict holds funding. Favorable credit still requires a usable opinion. |

## Which changes matter?

[Facility review](../../../wse/commerce/facility.py) uses the same dated projection for the joint fingerprint, the two desks' shared cash and custody comparison, and the test of whether the reviewer could have seen the evidence. The original packets still go to each desk. A contradiction in a shared, visible custody history stops the affected review. Incompatible visible histories or cash ledgers are invalid bundles. In every valid case the bank's separate examination and deadline remain present.

[Operating evidence](../../../wse/commerce/operations.py) includes a separate record clock and opinion clock. The authorized projection removes later and inaccessible rows and masks withdrawals learned after the cutoff. [The comparison](../../../wse/commerce/engine.py) also retains the results, including exclusion reasons. Structurally invalid submissions can still fail validation. The synthetic evaluator assumes lawful possession of the supplied file. It is not an access-control boundary.

A **scheduled withdrawal written into the joint opinion** is known when issued. The reviewer binds that term and cannot rely on the opinion on or after the scheduled day. This differs from a withdrawal of supporting evidence learned later. A private or future opinion cannot supply a search term or establish rights. A stale visible name prompts an adverse search only. A claim remains an assertion pending resolution.

Exact request and report hashes still distinguish different submitted bytes after canonical encoding. The joint evidence fingerprint can stay constant. Neither fingerprint proves identity, truth or authority. No production evidence is reissued.

## Replay

Run from the project root with the local commerce kernel and Python environment available.

~~~sh
export PYTHONDONTWRITEBYTECODE=1
python3 -m unittest discover -s tests/commerce -p test_crosswalk.py -v
python3 research/commerce/finance/second/verify.py
python3 - <<'PY'
from research.commerce.assurance import verify as v
paths = (*v.TRUSTED, v.LOCK, *v.REVIEWED, *v.PYTHON_SOURCES)
files = {p: v.read_source(p) for p in paths}
v.lock(files)
print(v.digest(files[v.PYTHON_SOURCES[0]]))
PY
~~~

All 15 regressions and the 30 existing tests in test_operations.py, test_facility.py and test_engine.py passed. The finance controls compared 32,502 quantities or ratios and rejected six intentionally wrong results. Before and after the repair, the [assurance checker](../assurance/verify.py) verified its frozen inputs and the arithmetic slice from `PAIR` through `_allocate`, SHA-256 `c11163a2607650648d3c9fdeaaffa784e65988832660704b1010eec19e4263da`. The proof scope does not extend to information access or record selection.
