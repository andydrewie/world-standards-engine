# A second reader tries a different product

At [b2567af](https://github.com/andydrewie/world-standards-engine/commit/b2567af692a7281dc2084609ad616d731d94adad), a separate machine reader used the public guide and CLI with an original simulated US desk lamp. The reader received the order idea and the two changes. It worked without the implementation, tests or reference answers. The agreement, parties, findings and future dates are fictional. This tests usability for one machine reader. It cannot establish customer demand or real conformity.

The [original results](observed.json) are retained before adding a shorter export. The reader started with six unanswered requests. Six simulated findings supported the two original promises. Both changes used that same baseline.

| Proposal | Still supported | Work requested |
| --- | --- | --- |
| Change the aluminum processor | Delivery, terms and origin | Six checks for processor, part, formulation, notice, tests and qualification coverage or consent. |
| Keep the processor, change freight | Material, terms and part | Logistics and distribution must reconfirm route and arrival. No product footprint was promised. |

**Problem identified by the reader.** Some inactive questions also have a changed evidence binding. For example, the air route changes the inputs to the product estimate. Treating every changed binding as a new task would give the buyer work it did not request. The correct existing list is the latest assessment’s `requests`.

The compact export must contain exactly those active requests with owners, source IDs, affected commitments, reason and action. Preserve both mandatory and optional scope, supported and reopened questions, alternatives, monetary units, cutoff, review identifiers and limitations. Omit raw ledger passages. Never use a compact export as input evidence. Reproducing the full record must leave the four substantive digests above unchanged.

## Reproduce the two branches

Use the [setup guide](../../../docs/CHAIN.md). From the repository root, run these examples in the Python environment with the Lean binaries built. Output files contain only simulated transactions.

~~~sh
d=research/chain/transfer
python -m wse.chain "$d/intake.json" > empty.json
python -m wse.chain empty.json --append "$d/support-step.json" > supported.json
python -m wse.chain supported.json --append "$d/processor-step.json" --actions
python -m wse.chain supported.json --append "$d/air-step.json" --actions
~~~

The second branch starts from the same supported order. The transport cost and emissions comparison is available even though there is no product footprint commitment. The [regression test](../../../tests/scope/test_chain_artifacts.py) checks these task lists and the four retained digests. The compact file omits private ledger passages but still includes the supplied order identifiers. Handle the export under your disclosure policy.

**中文重點。** 獨立機器審閱者以虛構的美國檯燈訂單測試兩種變更。更換鋁材加工廠產生六項待辦，交貨佐證仍有效。改用空運時有五項佐證關聯變動，但訂單只承諾材料與交貨，因此僅須重查路線及收貨條件。產品碳足跡未列入本次承諾。這項測試無法證明企業採用或商業成效。
