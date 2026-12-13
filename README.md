# World Standards Engine

**Know what supports a decision and what would change it.**

Give WSE a proposal, the commitments it affects and dated evidence. Executives get a one-page brief. Teams get the next action and who owns it. Auditors can trace the finding. Agents can replay it.

[**Try the decision brief**](https://andydrewie.github.io/world-standards-engine/) · [Run locally](#run-the-engine) · [Agent guide](docs/EXECUTIVE.md) · [繁體中文](README.zh-Hant.md)

**Can we switch adhesives after qualification?** In this fictional order, A2 passed testing. The buyer’s letter covers A1. **Keep A1.** Have the account lead obtain written consent for A2.

<picture>
  <source media="(max-width: 699px)" srcset="docs/media/executive/summary-en-small.svg">
  <img src="docs/media/executive/summary-en.svg" width="100%" alt="A fictional order with 15 of 16 checks supported. Old consent leaves the proposal open. An explicit refusal stops it at exactly the same count. Written consent supports all 16 checks and permits handoff for human review only.">
</picture>

**An old approval and an explicit refusal both leave 15 of 16 checks supported.** Switch the buyer’s response to see why the next action changes. Inspect the [requirement](research/chain/product.md), print the brief or export the [work list and evidence index](runs/chain/brief.json). The site uses prepared examples. New inputs run locally.

## What would make the order worthwhile?

**Can we win the order and keep our energy promise?** A manufacturer needs 1.2 million kWh for a customer. Its records cover 900,000 kWh of qualifying renewable electricity. Can procurement secure and document the remaining 300,000 kWh while production grows?

<picture>
  <source media="(max-width: 599px)" srcset="docs/media/decision/bid-en-small.svg">
  <img src="docs/media/decision/bid-en.svg" width="100%" alt="Illustrative bid. Demand stays at 1,200,000 kWh. Qualifying evidence covers 900,000. Closing the 300,000 kWh gap costs money. At the assumed costs, break-even needs a 50% win probability at the same price or US$4.50 more per unit at 40%.">
</picture>

The [worked bid](research/decision/apple/README.md) uses Apple’s published supplier standards and fictional commercial terms. The extra cost is US$2 per unit on 10,000 units plus US$10,000 up front. Test the price or chance of winning. **A more profitable quote cannot fill an evidence gap.** When the supplier withdraws its replacement record, WSE reopens the power finding and preserves the earlier reviews.

[Download all six revisions](runs/decision/offer.json?raw=true) · [Read the buyer’s actual requirements](research/decision/apple/requirements.md) · [See a documented purchase](research/decision/apple/procurement.md)

## Run the engine

With Python 3.12, Bash and [Elan](https://lean-lang.org/install/), run this from the repository.

~~~sh
./scripts/review --decision
~~~

Open the [supply order](http://127.0.0.1:8765/chain.html) and select **Order details → New review**. To replay a saved review without starting the server, run the following command.

~~~sh
./scripts/review --brief supply runs/chain/change.json --view executive --format text
~~~

[Explore the four views](docs/EXECUTIVE.md) · [Follow a phone](research/chain/README.md) · [Buyer requirements](research/decision/network/README.md)

Open [the customer review](http://127.0.0.1:8765/decision.html?profile=buyer) or [choose another decision](http://127.0.0.1:8765/decision.html). Start blank or try the fictional example. Choose a decision, identify the exact action and date, then enter dated review findings and their sources. Change one record, compare revisions and export the brief and replayable JSON. Keep your export private. It is unencrypted.

| Decision | Evidence that matters | Alternative while waiting |
| --- | --- | --- |
| Respond to a customer | Buyer terms, production boundary, qualifying electricity and progress | Document the gap and agree a correction plan |
| Connect new equipment | An isolated test, installed build integrity and demonstrated recovery | Test separately and keep unaffected lines running where safe |
| Use third-party designs | Origin and permission for each input, independently checked draft history | Rebuild from cleared sources |
| Rely on a later trial date | Governing terms, effective approvals and a feasible schedule | Retain the existing deadline and verify a safe fallback |

Each workflow uses a specific set of checks and dated references. Your team confirms which requirements bind the action and whether the evidence is genuine. When the checks pass, export the packet and send it to the person responsible for approval. [Buyer policy](cases/decision/buyer.json) · [Other rules and editions](cases/decision/policy.json) · [Operating guide](docs/DECISION.md)

**Did the standard change?** [Check NIST’s latest published catalogs](docs/DECISION.md#has-the-equipment-standard-changed) against the equipment review. The v1.5.0 and v1.6.0 files differed. All three mapped statements kept the same text. The checker separates a changed file from a changed requirement and identifies which records need review.

## How requirements travel through supply chains

**Can a supplier change the glue in a phone box?** Apple excludes adhesives from its US iPhone 17 retail packaging weight calculation. Its [substances specification](research/chain/product.md) still covers the adhesive. A supplier subject to those terms needs prior written consent to make the change after qualification. In the worked order, the fiber calculation holds while WSE reopens the change review.

<picture>
  <source media="(max-width: 699px)" srcset="docs/media/chain/route-en-small.svg">
  <img src="docs/media/chain/route-en.svg" width="100%" alt="A possible phone supply chain, from material origin and refining to components, assembly, freight, retail, use and recovery. Each transfer needs its own evidence.">
</picture>

[**Explore the illustrated research →**](research/chain/README.md) · [Download the offline reader](runs/chain/phone.html?raw=true) · [Review your own supply order locally](http://127.0.0.1:8765/chain.html)

Choose **Follow a phone** on the decision brief, then select a stage to see the evidence and missing links. Then switch processors, change freight or withdraw a record in a fictional order. [Export the next actions](runs/chain/actions.json) with affected promises, responsible roles and evidence requests. A separate [desk lamp order](research/chain/transfer/README.md) shows how the same checks work for a different product. The map spans different programs and years. No individual device is traced.

[TSMC names Apple, NVIDIA, AMD, Broadcom and Qualcomm as customers](research/decision/network/foundry.md). It sets its own requirements for equipment, materials and suppliers. Trace which requirement reaches which activity before passing it down to another supplier.

**What earns the next order?** In its [2025 annual filing, p. 22](https://www.sec.gov/Archives/edgar/data/1046179/000162828026025362/tsm-20251231.htm), TSMC says it reviews raw material suppliers’ quality and delivery every quarter and adjusts future quantities based on those reviews. To test commercial value, compare a supplier’s review findings with subsequent allocations on comparable orders.

[Buyer and standards map](research/decision/network/README.md) · [Compare public commitments with reported outcomes](research/decision/apple/supplier.md) · [Check a cybersecurity assumption](research/decision/network/spacex.md)

## Would an earlier warning have mattered?

We reconstructed three decisions using information public before a disruption, a disputed design input and a missed project milestone. Four fresh agents reviewed masked packets. All reached the same hold decisions. An independent machine reviewer scored **27/30** for the public information alone and **30/30** with WSE’s checks. The difference was in the reasoning and follow-up actions. The six-tool exercise above was a tie at **18/18**.

In the equipment case, a later issuer filing identified a missing isolation step. The company booked **NT$2.596 billion** in incident costs. At that severity, a hypothetical NT$1 million intervention breaks even at a **0.038521 percentage point** reduction in incident probability. The filings give us no estimate of that reduction. In another case, even avoiding the entire fine could not cover the assumed intervention cost.

[**Read the evidence and challenge the economics →**](research/decision/README.md) · [Download the offline report](runs/decision/report.html?raw=true) · [Blind answers](research/decision/experiment/replies.md)

## Replay a rollout

**Six tools are due on Monday. Which can go to the release manager?** Three met the checks on Wednesday. By Friday two of those had lost support and one other tool qualified. The difference matters more than the count.

<picture>
  <source media="(max-width: 599px)" srcset="docs/media/decision/review-en-small.svg">
  <img src="docs/media/decision/review-en.svg" width="100%" alt="Synthetic production rollout. A failed test blocks ProbeLog. A different build reopens TrayCount. WaferMap now qualifies. BinSort still needs an isolation result. Two other tools keep their status.">
</picture>

**Inspect one decision.** The latest recovery test for TrayCount covers build TC112. The plant plans to install TC113. WSE reopens recovery for that tool and keeps the isolation and integrity findings. Ask operations for the TC113 test. [See the 27 records](research/decision/revision/ledger.json) · [Reproduce every change](#replay-a-rollout)

After setup, run the dated equipment ledger. Add `--trace` for the evidence references and evaluator inputs.

~~~sh
.venv/bin/python -m wse.rollout research/decision/revision/ledger.json
~~~

**Why the same review can be checked again.** The [Lean evidence resolver](engine/Wse/BoardEvidence.lean) selects the latest records known on each date, checks their scope and preserves disagreement. A [proof](engine/Wse/BoardProofs.lean#L106-L115) shows why later observations leave the earlier finding intact. The [decision evaluator](engine/Wse/Semantics.lean) applies the selected rules. Python binds the records, compares revisions and computes conditional costs. The proof covers the modeled behavior. People still establish applicability, source quality and authority.

**Where XBRL fits.** The [reporting workspace](docs/SCOPE.md) imports a validated xBRL-JSON claim and compares it with passages in native documents. It exports a review packet and a validated reporting projection. Equipment tests and contracts retain their own references. [Try the published Scope 1 example](https://andydrewie.github.io/world-standards-engine/scope/) · [XBRL profile](adapters/scope_xbrl/README.md)

## Explore other decisions

- [Prepare a production commitment](https://andydrewie.github.io/world-standards-engine/prepare/) across staffing, customer consent, funding and water availability.
- [Review a committee proposal](https://andydrewie.github.io/world-standards-engine/board/) or [explore the Taiwan case library](https://andydrewie.github.io/world-standards-engine/portfolio/).
- [Test growing electricity demand](https://andydrewie.github.io/world-standards-engine/replay/#power) against different emissions factors.
- [Reconstruct a delivery commitment after the 2018 disruption](research/replay/continuity/README.md) or [replay other historical cases](docs/REPLAY.md).

The [global charter](CHARTER.md) connects laws, standards, contracts and internal policy. [Coverage](COVERAGE.md) starts with selected Taiwan cases. The public site contains prepared research examples. Fresh reviews run locally. Named companies are public research subjects. Participation, adoption and attributable savings remain unestablished. Check [source rights](docs/SOURCES.md) before use. No project-wide license has been selected.

[Status](STATUS.md) · [Architecture](ARCHITECTURE.md) · [Setup and verification](docs/REPOSITORY_SETUP.md) · [Contribute](AGENTS.md) · [Lean U.S. Law inspiration](docs/media/landing/README.md) · [Development credit](STATUS.md#development-credit)
