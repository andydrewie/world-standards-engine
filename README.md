# World Standards Engine

**Does the verification opinion support your Scope 1 emissions figure?** Reporting and assurance teams can compare a claim with a PDF or excerpt locally and export a review brief with source passages, gaps and next steps.

[**Try the prepared example →**](https://andydrewie.github.io/world-standards-engine/) · [Review your own documents locally](#run-the-engine) · [繁體中文](README.zh-Hant.md)

**The tonnes match. One extra site changes the answer.** DNV’s opinion covers the sites in Annex A. If your claim includes another plant, obtain evidence for that plant or correct the scope. Even an exact match leaves reliance rights open.

<picture>
  <source media="(max-width: 599px)" srcset="docs/media/scope/decision-en-small.svg">
  <img src="docs/media/scope/decision-en.svg" width="100%" alt="TSMC reported Scope 1 of 2,196,516 tCO₂e for 2025 in the DNV opinion. Adding a hypothetical site breaks the population match. Returning to Annex A restores technical fit. A simulated withdrawal removes support. Reliance stays unresolved.">
</picture>

The public example uses prepared results and accepts no uploads. Select **Correct to Annex A**. Only the population comparison changes. The second document still excludes direct greenhouse gas verification. **Withdraw opinion** simulates losing the first document’s support. Both earlier records remain available.

To work offline, [download the prepared example](runs/scope/review.zip?raw=true), unzip it and open `index.html`.

**Test a business decision before you commit.** Compare suppliers, production plans and investments against laws, standards, contracts and internal policies. See which findings change when evidence changes.

[40 worked decisions across 20 companies](runs/tw20/README.md) · [Lean 4](engine/Wse/Semantics.lean) · [XBRL](adapters/scope_xbrl/README.md) · [GPT-6.3 Astra in Codex](STATUS.md#development-credit)

## Run the engine

From this checkout with Python 3.12, Bash and [Elan](https://lean-lang.org/install/), start a blank review.

~~~sh
./scripts/review
~~~

Open [127.0.0.1:8765](http://127.0.0.1:8765/). Bring an exact claim or a [WSE xBRL-JSON assertion](adapters/scope_xbrl/example.json). Add permitted evidence, check the proposed fields beside their passages and explain the identity and site mappings. Save a brief, replayable JSON and validated XBRL. **Keep an export.** Browser storage is local and unencrypted. Packets contain document text.

[Walk through a fresh review](docs/SCOPE.md) · [Original brief](runs/scope/sample/training-1-en.txt) · [After withdrawal](runs/scope/sample/training-2-en.txt) · [Setup and tests](docs/REPOSITORY_SETUP.md#processor-and-test-modes)

## Check the finding

The **12 December 2026 UTC** assessment compares the [1 October 2026 DNV opinion](https://esg.tsmc.com/file/public/ISO14064_TSMC_2025%281%29.pdf) with a request for its **own FY2025** Scope 1 assertion at reasonable assurance. The extra site and withdrawal are fictional. The [source investigation](cases/investigations/assurance-ethics-tw-evidence-fit/README.md) distinguishes the opinion from assurance of the broader sustainability report.

- [The policy](research/scope/interface.md) compares eleven facets of **one document at a time**, including ISO 14064-1:2018 inventory criteria and ISO 14064-3:2019 procedure. An exact technical match leaves reliance unresolved. Ask the engagement owner to confirm rights for your use.
- [Lean](engine/Wse/Targets.lean) checks that an unknown required expression cannot satisfy a rule. [Python](wse/scope.py) maps reviewed passages, calculates exact quantities and replays the history. [Arelle](adapters/scope_xbrl/README.md) validates the WSE XBRL exchanges. These checks cannot establish source authenticity, actual emissions, legal eligibility or full ISO conformity.
- [Independent machine review](research/scope/transfer/README.md) found a material inventory-criteria mismatch in a previously unseen opinion. Twelve fields needed manual entry. A worksheet, a cited model review and WSE [found the same five warnings](research/scope/effort/README.md). Human time remains unmeasured.

[Release checks](runs/scope/README.md) · [Review PR #8](https://github.com/andydrewie/world-standards-engine/pull/8) · [Public file inventory](https://andydrewie.github.io/world-standards-engine/site-manifest.json)

## What changes when the evidence changes?

- **Can we still start production?** In a [factory simulation](runs/commitment/meeting.txt), withdrawing evidence for one environmental deadline put the preferred plan back under review. [One finding changed and 71 held](tests/commitment/test_packet.py#L28-L36) across three alternatives.
- **Can we add a company without rewriting the engine?** After the interface was frozen, [a separate Codex agent](research/tw20/transfer-author.md) added ten hypothetical decisions for five more companies through data alone. [All 90 earlier assessments replayed identically](operations/portfolio_replay.py#L79-L106).
- **Did the assessment use hindsight?** We removed observations unavailable on each decision date. [All 38 assessments](tests/replay/history.py#L21-L36) across six historical cases stayed identical.

[Development credit](STATUS.md#development-credit) · Project owner [@andydrewie](https://github.com/andydrewie) identifies GPT-6.3 Astra as the model used in Codex. Lean evaluates the rules. XBRL carries structured business facts. People remain responsible for decisions.

## Historical example · Could we promise a delivery date?

**5 August 2018.** TSMC reported that about 80% of affected tools had recovered. Imagine a customer asks for a firm date. What can you promise?

You can draft a provisional update. A firm date still needs a match between the affected lots, qualified capacity and customer terms. In the [replay](https://andydrewie.github.io/world-standards-engine/replay/), choose **Next date**. A better revenue outlook leaves that answer unchanged.

### From announcement to proof

Inspired by [Lean U.S. Law](https://github.com/lexifina/lean-us-law), WSE makes the path from a source to a result inspectable. Here is what each step establishes.

1. **Source.** TSMC’s [5 August release](https://www.sec.gov/Archives/edgar/data/1046179/000119312518238914/d590392d6k.htm) describes equipment recovery and ongoing customer discussions. Its [6 August revision](https://www.sec.gov/Archives/edgar/data/1046179/000119312518238975/d588173d6k.htm) changes the estimated quarterly revenue impact from roughly 3% to at most 2%.
2. **Interpretation.** The [review model](cases/replay/tsmc-recovery.json#L28-L71) asks for three checks before reconfirming every order. These are research assumptions. TSMC’s internal process is unknown.
3. **Result.** Compare the [5 August record](https://andydrewie.github.io/world-standards-engine/replay/tsmc-recovery-2018-08-05.json) with [6 August](https://andydrewie.github.io/world-standards-engine/replay/tsmc-recovery-2018-08-06.json). The estimate changes. The `commit` option stays `review-required`.
4. **Proof.** The [Lean proof](engine/Wse/BoardProofs.lean#L106-L115) shows that adding observations recorded after the [cutoff](engine/Wse/BoardTargets.lean#L34-L38) preserves the earlier finding for that evidence group. A [separate test](tests/replay/history.py) removes later observations and reruns all 38 published snapshots. Whether a factory can deliver remains a question for its operators.

[Source receipts](research/replay/continuity/sources.json) · [Frozen challenges](tests/replay/challenges.md) · [Failures and repairs](tests/replay/review.md)

**Could earlier prevention have paid off?** [Test a break-even point](https://andydrewie.github.io/world-standards-engine/replay/#cost) against the expense reported later. The avoidable share is unknown.

## Explore other decisions

**Can electricity demand grow while emissions fall?** UMC’s parent-only figures show higher electricity use and lower market-based Scope 2 emissions. TSMC reported lower Scope 2 emissions per 12-inch wafer layer while total market-based tonnes rose. [Test a growing load →](https://andydrewie.github.io/world-standards-engine/replay/#power)

<p>
<a href="https://andydrewie.github.io/world-standards-engine/replay/#power">
  <picture>
    <source media="(max-width: 700px)" srcset="docs/media/landing/electricity-en-small.svg">
    <img src="docs/media/landing/electricity-en.svg" width="100%" alt="FY2024 to FY2025. UMC parent electricity rose 7.32% and market-based Scope 2 fell 4.03%. TSMC electricity rose approximately 12.60% and market-based Scope 2 rose 1.58%.">
  </picture>
</a>
</p>

Compare annual changes within each reporting boundary. The figures cannot establish what a single power contract achieved. [UMC inputs](research/replay/value/README.md) · [TSMC inputs](research/replay/power/README.md) · [Download WSE’s UMC XBRL export](https://andydrewie.github.io/world-standards-engine/replay/umc-parent-xbrl.zip) · [WSE transformation](research/replay/xbrl/README.md)

- **[Prepare a production proposal](https://andydrewie.github.io/world-standards-engine/prepare/)** · Compare staffing, water recovery testing and customer consent. Withdrawing the simulated environmental evidence reopens one finding and leaves 71 unchanged. [Director brief](runs/commitment/meeting.txt)
- **[Review a committee decision](https://andydrewie.github.io/world-standards-engine/board/#labor)** · Challenge a roster, environmental deadline, outsourcing plan, bank limit or technology license. [Five decision models](docs/BOARD.md)
- **[Explore 20 Taiwan issuers](https://andydrewie.github.io/world-standards-engine/portfolio/#2330-tool-review)** · Try 40 worked decisions or reconcile [25 reported distributions](https://andydrewie.github.io/world-standards-engine/replay/#dividends). [Coverage](COVERAGE.md)

[Reproduce all six histories](docs/REPLAY.md)

## Scope and limits

The [global charter](CHARTER.md) spans laws, standards, contracts and internal policies across 17 domains. The working examples begin in Taiwan. [Coverage by jurisdiction](COVERAGE.md#network-context) varies, and [Taiwan endorsement gate T4](cases/taiwan/law/edition-verification-requirements.json) remains partial.

This is research software. Company names identify research examples only. No customer relationship, endorsement, efficiency gain or savings have been established. Check applicable editions, [source rights](docs/SOURCES.md), private evidence and professional interpretations before reliance. No project-wide code license has been selected.

[Architecture](ARCHITECTURE.md) · [Status](STATUS.md) · [How to contribute](AGENTS.md) · [Presentation research](docs/media/landing/README.md)
