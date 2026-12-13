# World Standards Engine

**What are you really signing?** A new packaging line could cost up to **NT$710 million**. The buyer’s approval is on file. One letter is holding up the budget. World Standards Engine checks proposals against the laws, standards, contracts and policies you select, flags compliance gaps and keeps an audit trail.

<a href="https://andydrewie.github.io/world-standards-engine/before/">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="media/before/posters/landscape.jpg">
    <source media="(max-width: 560px)" srcset="media/sign/previews/portrait-en.webp">
    <img width="100%" src="media/sign/previews/landscape-en.webp" alt="Before You Say Yes. A director pauses over a budget when the buyer’s approval covers a different revision. Play the film with sound.">
  </picture>
</a>

**[▶ Before You Say Yes · Play with sound · 59.4 s](https://andydrewie.github.io/world-standards-engine/before/)**　[國語版](https://andydrewie.github.io/world-standards-engine/before/?lang=zh-Hant&audio=cmn)　[繁體中文](README.zh-Hant.md)

The buyer approved **revision B**. The partner plans to use **C**. Cutting the estimate by NT$50 million leaves that gap open. In this simulation, the team uses 0.01% of group assets as a planning limit. It must check available cash separately.

See what gets the budget signed and why a withdrawn record reopens just one of 72 findings.

[Read the decision brief (PDF)](media/sign/paper/decision.pdf) · [Replay all five reviews](media/sign/README.md#five-reviews) · [Download the film](media/sign/README.md)

[**Try a decision →**](https://andydrewie.github.io/world-standards-engine/) · [Choose a review](https://andydrewie.github.io/world-standards-engine/reviews/) · [Run locally](#run-the-engine) · [Use the headless interface](docs/EXECUTIVE.md)

## 15 of 16 checks pass. Would you ship?

A supplier wants to switch adhesives after qualification. The new adhesive passed testing. Has the customer agreed to the change?

<picture>
  <source media="(max-width: 699px)" srcset="docs/media/executive/summary-en-small.svg">
  <img src="docs/media/executive/summary-en.svg" width="100%" alt="A fictional order with 15 of 16 checks supported. Old consent leaves the proposal open. An explicit refusal stops it at exactly the same count. Written consent supports all 16 checks and permits handoff for human review only.">
</picture>

If the letter covers only the old adhesive, **ask for written consent**. If the buyer refused, **stop the substitution**. Both have 15 of 16 checks supported. The evidence changes what to do next.

[Change the reply](https://andydrewie.github.io/world-standards-engine/#executive) and see the next action, its owner and the [exact buyer requirement](research/chain/product.md). Print the brief for a meeting or give an agent the [structured findings](runs/chain/brief.json). The public examples use prepared results. Bring your own records to the local workspace.

## Run the engine

With Python 3.12, Bash and [Elan](https://lean-lang.org/install/) installed, run this from the repository.

~~~sh
./scripts/review --decision
~~~

Open [the local workspace](http://127.0.0.1:8765/reviews/). Select a supply order, then **Order details → New review**. Save before leaving. Review files are unencrypted.

For a terminal, a pipeline or an agent, replay the example without starting a server.

~~~sh
./scripts/review --brief supply runs/chain/change.json --view executive --format text
~~~

[Watch the workflow · One Change](https://andydrewie.github.io/world-standards-engine/film/) · [Four views of one decision](docs/EXECUTIVE.md) · [Operating guide](docs/DECISION.md) · [Revision history](docs/DECISION_HISTORY.md)

## What would make the order worthwhile?

Production needs 1.2 million kWh. The supplier can document 900,000 kWh of qualifying renewable power. What would it cost to secure the balance and keep the order profitable?

<picture>
  <source media="(max-width: 599px)" srcset="docs/media/decision/bid-en-small.svg">
  <img src="docs/media/decision/bid-en.svg" width="100%" alt="Illustrative bid. Demand stays at 1,200,000 kWh. Qualifying evidence covers 900,000. Closing the 300,000 kWh gap costs money. At the assumed costs, break-even needs a 50% win probability at the same price or US$4.50 more per unit at 40%.">
</picture>

The [worked bid](research/decision/apple/README.md) uses Apple’s published supplier requirements and fictional prices. At US$2 more per unit on 10,000 units plus US$10,000 up front, the extra commitment is US$30,000. A better price changes the economics. The team still needs evidence for 300,000 kWh.

[Replay all six revisions](runs/decision/offer-v2.json?raw=true) · [Read the terms](research/decision/apple/requirements.md) · [See a documented purchase](research/decision/apple/procurement.md)

## How far upstream does a customer promise travel?

An adhesive can fall outside the [packaging weight calculation](research/chain/product.md) and still fall under the buyer’s substances specification. The person buying glue needs to know both.

<picture>
  <source media="(max-width: 699px)" srcset="docs/media/chain/route-en-small.svg">
  <img src="docs/media/chain/route-en.svg" width="100%" alt="A possible phone supply chain, from material origin and refining to components, assembly, freight, retail, use and recovery. Each transfer needs its own evidence.">
</picture>

[Follow a phone](research/chain/README.md) from raw materials to recovery. The map combines public records from different programs and years. It traces requirements across activities without claiming a chain of custody for a specific device.

[TSMC identifies five major customers](research/decision/network/foundry.md). It also buys equipment and materials. In its [2025 filing, p. 22](https://www.sec.gov/Archives/edgar/data/1046179/000162828026025362/tsm-20251231.htm), TSMC describes how quarterly reviews of supplier quality and delivery influence future orders.

[Buyer map](research/decision/network/README.md) · [Supplier evidence](research/decision/apple/supplier.md) · [A cybersecurity example](research/decision/network/spacex.md) · [Try a different product](research/chain/transfer/README.md)

## Replay a rollout

**Six tools are due on Monday. Which can go to the release manager?** Three met the checks on Wednesday. By Friday, two had lost support and a different tool qualified.

<picture>
  <source media="(max-width: 599px)" srcset="docs/media/decision/review-en-small.svg">
  <img src="docs/media/decision/review-en.svg" width="100%" alt="Synthetic production rollout. A failed test blocks ProbeLog. A different build reopens TrayCount. WaferMap now qualifies. BinSort still needs an isolation result. Two other tools keep their status.">
</picture>

The recovery test covers build TC112. The plant plans to install TC113. Ask operations for that test. Earlier isolation and integrity findings still stand. [Inspect the 27 records](research/decision/revision/ledger.json) or replay them after setup.

~~~sh
.venv/bin/python -m wse.rollout research/decision/revision/ledger.json
~~~

A new edition can also leave the answer unchanged. The [NIST catalog check](docs/DECISION.md#has-the-equipment-standard-changed) found identical text for all three mapped statements across two different files.

## What an auditor can check

- **Which rule applied?** People identify the law, standard, contract or policy, its effective date and why it governs this proposal. [Coverage](COVERAGE.md) identifies the checks implemented so far.
- **Did the numbers mean the same thing?** The [reporting workspace](https://andydrewie.github.io/world-standards-engine/scope/) keeps entity, period and units attached to the claim. It accepts a validated [xBRL-JSON profile](adapters/scope_xbrl/README.md) and links findings to [native evidence](docs/SCOPE.md).
- **What did we know then?** The [Lean evidence resolver](engine/Wse/BoardEvidence.lean) preserves disagreements and respects historical cutoffs. A [proof](engine/Wse/BoardProofs.lean#L106-L115) checks that later observations leave an earlier finding intact. The [evaluator](engine/Wse/Semantics.lean) runs the modeled rules. Python maps evidence and computes conditional costs. People judge source quality and sign the decision.

## Would an earlier warning have paid off?

A later filing recorded **NT$2.596 billion** in incident costs. At that severity, a hypothetical NT$1 million intervention would break even if it reduced the probability by 0.038521 percentage points. The public record cannot tell us whether it would have worked.

In three masked historical cases, four agents arrived at the same hold decisions. Independent machine scoring gave 27/30 for the public information alone and 30/30 with WSE’s checks. The six-tool exercise tied at 18/18. [See the evidence and economics](research/decision/README.md) · [Blind answers](research/decision/experiment/replies.md) · [2018 replay](research/replay/continuity/README.md)

The [global charter](CHARTER.md) extends beyond the selected Taiwan cases. Named companies are public research subjects. These examples establish no participation, adoption or attributable savings. Check [source rights](docs/SOURCES.md) before use. No project-wide license has been selected.

[Status](STATUS.md) · [Architecture](ARCHITECTURE.md) · [Setup and verification](docs/REPOSITORY_SETUP.md) · [Contribute](AGENTS.md) · [Lean U.S. Law inspiration](docs/media/landing/README.md) · [Development credit](STATUS.md#development-credit)
