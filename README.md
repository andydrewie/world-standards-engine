# World Standards Engine

Before committing money or people, test a proposal against laws, standards, contracts and policies. Compare alternatives and see which decisions need another look when the evidence changes.

[**Try the decision replay →**](https://andydrewie.github.io/world-standards-engine/replay/) &nbsp; · &nbsp; [Run locally](#run-the-engine) &nbsp; · &nbsp; [繁體中文](README.zh-Hant.md)

<a href="https://andydrewie.github.io/world-standards-engine/replay/">
  <picture>
    <source media="(max-width: 700px)" srcset="docs/media/landing/decision-en-small.svg">
    <img src="docs/media/landing/decision-en.svg" width="100%" alt="TSMC delivery rehearsal. On 19 July a lot review had support. On 5 August a provisional estimate also gained support. Reconfirming every order still required review on 6 August.">
  </picture>
</a>

**5 August 2018.** TSMC reported that about 80% of affected tools had recovered. Imagine a customer asks for a firm date. What can you promise?

You can draft a provisional update. A firm date still needs a match between the affected lots, qualified capacity and customer terms. In the [replay](https://andydrewie.github.io/world-standards-engine/replay/), choose **Next date**. A better revenue outlook leaves that answer unchanged.

## Check the finding

Inspired by [Lean U.S. Law](https://github.com/lexifina/lean-us-law), WSE makes the path from a source to a result inspectable. Here is what each step establishes.

1. **Source.** TSMC’s [5 August release](https://www.sec.gov/Archives/edgar/data/1046179/000119312518238914/d590392d6k.htm) describes equipment recovery and ongoing customer discussions. Its [6 August revision](https://www.sec.gov/Archives/edgar/data/1046179/000119312518238975/d588173d6k.htm) changes the estimated quarterly revenue impact from roughly 3% to at most 2%.
2. **Interpretation.** The [review model](cases/replay/tsmc-recovery.json#L28-L71) asks for three checks before reconfirming every order. These are research assumptions. TSMC’s internal process is unknown.
3. **Result.** Compare the [5 August record](https://andydrewie.github.io/world-standards-engine/replay/tsmc-recovery-2018-08-05.json) with [6 August](https://andydrewie.github.io/world-standards-engine/replay/tsmc-recovery-2018-08-06.json). The estimate changes. The `commit` option stays `review-required`.
4. **Proof.** The [Lean proof](engine/Wse/BoardProofs.lean#L106-L115) shows that adding observations recorded after the [cutoff](engine/Wse/BoardTargets.lean#L34-L38) preserves the earlier finding for that evidence group. A [separate test](tests/replay/history.py) removes later observations and reruns all 38 published snapshots. Whether a factory can deliver remains a question for its operators.

[Source receipts](research/replay/continuity/sources.json) · [Frozen challenges](tests/replay/challenges.md) · [Failures and repairs](tests/replay/review.md)

**Could earlier prevention have paid off?** [Test a break-even point](https://andydrewie.github.io/world-standards-engine/replay/#cost) against the expense reported later. The avoidable share is unknown.

## Explore other decisions

**Can electricity demand grow while emissions fall?** UMC’s parent company used more electricity and reported fewer market-based Scope 2 tonnes. TSMC reported lower Scope 2 emissions per 12-inch wafer layer while total market-based tonnes rose. [Test a growing load →](https://andydrewie.github.io/world-standards-engine/replay/#power)

<a href="https://andydrewie.github.io/world-standards-engine/replay/#power">
  <picture>
    <source media="(max-width: 700px)" srcset="docs/media/landing/electricity-en-small.svg">
    <img src="docs/media/landing/electricity-en.svg" width="100%" alt="FY2024 to FY2025. UMC parent electricity rose 7.32% and market-based Scope 2 fell 4.03%. TSMC electricity rose approximately 12.60% and market-based Scope 2 rose 1.58%.">
  </picture>
</a>

Compare annual changes within each reporting boundary. The figures cannot establish what a single power contract achieved. [UMC inputs](research/replay/value/README.md) · [TSMC inputs](research/replay/power/README.md) · [Download WSE’s UMC XBRL export](https://andydrewie.github.io/world-standards-engine/replay/umc-parent-xbrl.zip) · [WSE transformation](research/replay/xbrl/README.md)

- **[Prepare a production proposal](https://andydrewie.github.io/world-standards-engine/prepare/)** · Compare staffing, water recovery testing and customer consent. Withdrawing the simulated environmental evidence reopens one finding and leaves 71 unchanged. [Director brief](runs/commitment/meeting.txt)
- **[Review a committee decision](https://andydrewie.github.io/world-standards-engine/board/#labor)** · Challenge a roster, environmental deadline, outsourcing plan, bank limit or technology license. [Five decision models](docs/BOARD.md)
- **[Explore 20 Taiwan issuers](https://andydrewie.github.io/world-standards-engine/#2330-tool-review)** · Try 40 worked decisions or reconcile [25 reported distributions](https://andydrewie.github.io/world-standards-engine/replay/#dividends). [Coverage](COVERAGE.md)

## Run the engine

From a checkout with Python 3.12 and [Elan](https://lean-lang.org/install/), reproduce the opening decision. The command returns the dated evidence, modeled requirements and Lean results as JSON.

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
lake build Wse wse-eval wse-evidence
python -m wse.retrospective at tsmc-recovery 2018-08-05
~~~

Change the date to `2018-08-06` and compare `claims.estimate.currentIds`. To test a new proposal, [start the local evaluator](docs/PREPARE.md). The public readers serve prepared assessments. Use synthetic inputs locally.

[Full verification](docs/REPOSITORY_SETUP.md#processor-and-test-modes) · [Reproduce all six histories](docs/REPLAY.md) · [Run a blind comparison](research/replay/trial/README.md)

## Scope and limits

The [global charter](CHARTER.md) spans laws, standards, contracts and internal policies across 17 domains. The working examples begin in Taiwan. [Coverage by jurisdiction](COVERAGE.md#network-context) varies, and [Taiwan endorsement gate T4](cases/taiwan/law/edition-verification-requirements.json) remains partial.

This is research software. The companies are reference cases. Participation, operational approval and savings attributable to WSE remain unverified. Check applicable editions, [source rights](docs/SOURCES.md), private evidence and professional interpretations before reliance. No project-wide code license has been selected.

[Architecture](ARCHITECTURE.md) · [Status](STATUS.md) · [How to contribute](AGENTS.md) · [Presentation research](docs/media/landing/README.md)
