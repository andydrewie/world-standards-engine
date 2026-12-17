# WSE Visual Atlas

[繁體中文](README.zh-Hant.md) · [Open the interactive Atlas](https://andydrewie.github.io/world-standards-engine/atlas/index.html) · [How to edit these diagrams](EDITING.md)

[**Commerce edition**](commerce/README.md) · Trace the parties, financing and evidence behind a semiconductor order.

Start with **who decides**. Follow the cases to see what WSE can check. The final group asks how institutions could learn from decisions over time.

[Decision architecture](#architecture) · [Two mandates](#mandates) · [Four ambitions](#philosophy) · [Institutional memory](#memory)

**Implemented** · [Who decides?](#architecture) · [What does each reviewer receive?](#review) · [When must a payment stop?](#treasury) · [Which way do obligations travel?](#materials) · [One order, three buyer replies](#replies) · [Can a count hide a veto?](#brief) · [Does the opinion cover this site?](#assurance) · [Which findings changed?](#tools)

**Experimental** · [Same facts, different limits](#mandates) · [How far can we trace a phone?](#supply) · [Is the bid worth the extra cost?](#bid) · [Can every date be promised?](#delivery) · [Do power use and emissions move together?](#electricity)

**Research hypothesis** · [What is WSE trying to learn?](#philosophy) · [Where could WSE fit?](#stack) · [One report, three questions](#reuse) · [What should a successor inherit?](#memory)

<a name="architecture"></a>

## 01 · Who decides?

**Implemented** · A person or an agent proposes an action. WSE checks the supplied rules and evidence. Only an authorized person can approve it, and execution happens elsewhere.

<picture>
  <source media="(max-width: 760px)" srcset="architecture-en-small.svg">
  <img width="100%" src="architecture-en.svg" alt="A person or an agent proposes an action. WSE checks the supplied rules and evidence. Only an authorized person can approve it, and execution happens elsewhere.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#architecture) · [Mermaid](architecture-en.mmd) · [Mobile SVG](architecture-en-small.svg) · [Wide SVG](architecture-en.svg) · [Basis and limits](../../ARCHITECTURE.md)

<a name="review"></a>

## 02 · What does each reviewer receive?

**Implemented** · The same assessment feeds a readable brief and a structured result. When facts change, submit a new review and keep the earlier one.

<picture>
  <source media="(max-width: 760px)" srcset="../media/decision-flow/review-en-small-print.svg">
  <img width="100%" src="../media/decision-flow/review-en-print.svg" alt="The same assessment feeds a readable brief and a structured result. When facts change, submit a new review and keep the earlier one.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#review) · [Mermaid](../media/decision-flow/review-en.mmd) · [Mobile SVG](../media/decision-flow/review-en-small-print.svg) · [Wide SVG](../media/decision-flow/review-en-print.svg) · [Basis and limits](../ROUTE.md)

<a name="treasury"></a>

## 03 · When must a payment stop?

**Implemented** · This fictional advance exceeds the buyer’s limit by USD 10,000. A later file can require reassessment while preserving the earlier hold.

<picture>
  <source media="(max-width: 760px)" srcset="../media/treasury-flow/review-en-small-print.svg">
  <img width="100%" src="../media/treasury-flow/review-en-print.svg" alt="This fictional advance exceeds the buyer’s limit by USD 10,000. A later file can require reassessment while preserving the earlier hold.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#treasury) · [Mermaid](../media/treasury-flow/review-en.mmd) · [Mobile SVG](../media/treasury-flow/review-en-small-print.svg) · [Wide SVG](../media/treasury-flow/review-en-print.svg) · [Basis and limits](../TREASURY.md)

<a name="materials"></a>

## 04 · Which way do obligations travel?

**Implemented** · Follow goods downstream and the buyer’s contract upstream. Passing a factory test leaves a separate question about consent to a material change.

<picture>
  <source media="(max-width: 760px)" srcset="../media/decision-path/flow-en-small-print.svg">
  <img width="100%" src="../media/decision-path/flow-en-print.svg" alt="Follow goods downstream and the buyer’s contract upstream. Passing a factory test leaves a separate question about consent to a material change.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#materials) · [Mermaid](sources/materials-en.mmd) · [Mobile SVG](../media/decision-path/flow-en-small-print.svg) · [Wide SVG](../media/decision-path/flow-en-print.svg) · [Basis and limits](../CHAIN.md)

<a name="replies"></a>

## 05 · One order, three buyer replies

**Implemented** · An old approval, an explicit refusal and written consent produce different instructions. Even written consent sends the file for human review.

<picture>
  <source media="(max-width: 760px)" srcset="../media/decision-io/flow-en-small-print.svg">
  <img width="100%" src="../media/decision-io/flow-en-print.svg" alt="An old approval, an explicit refusal and written consent produce different instructions. Even written consent sends the file for human review.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#replies) · [Mermaid](sources/replies-en.mmd) · [Mobile SVG](../media/decision-io/flow-en-small-print.svg) · [Wide SVG](../media/decision-io/flow-en-print.svg) · [Basis and limits](../DECISION-RECORD.md)

<a name="brief"></a>

## 06 · Can a count hide a veto?

**Implemented** · Fifteen supported checks can still leave the decisive question unanswered. Ask for consent to the exact replacement before changing the order.

<picture>
  <source media="(max-width: 760px)" srcset="../media/executive/summary-en-small.svg">
  <img width="100%" src="../media/executive/summary-en.svg" alt="Fifteen supported checks can still leave the decisive question unanswered. Ask for consent to the exact replacement before changing the order.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#brief) · [Mermaid](sources/brief-en.mmd) · [Mobile SVG](../media/executive/summary-en-small.svg) · [Wide SVG](../media/executive/summary-en.svg) · [Basis and limits](../EXECUTIVE.md)

<a name="assurance"></a>

## 07 · Does the opinion cover this site?

**Implemented** · A public emissions opinion is tested against hypothetical changes. Matching the named sites and period leaves permission to rely on it unresolved.

<picture>
  <source media="(max-width: 760px)" srcset="../media/scope/decision-en-small.svg">
  <img width="100%" src="../media/scope/decision-en.svg" alt="A public emissions opinion is tested against hypothetical changes. Matching the named sites and period leaves permission to rely on it unresolved.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#assurance) · [Mermaid](sources/assurance-en.mmd) · [Mobile SVG](../media/scope/decision-en-small.svg) · [Wide SVG](../media/scope/decision-en.svg) · [Basis and limits](../SCOPE.md)

<a name="tools"></a>

## 08 · Which findings changed?

**Implemented** · Four of six sample equipment reviews changed as evidence arrived. A successful test for a different software build leaves the current one open.

<picture>
  <source media="(max-width: 760px)" srcset="../media/decision/review-en-small.svg">
  <img width="100%" src="../media/decision/review-en.svg" alt="Four of six sample equipment reviews changed as evidence arrived. A successful test for a different software build leaves the current one open.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#tools) · [Mermaid](sources/tools-en.mmd) · [Mobile SVG](../media/decision/review-en-small.svg) · [Wide SVG](../media/decision/review-en.svg) · [Basis and limits](../DECISION.md)

<a name="mandates"></a>

## 09 · Same facts, different limits

**Experimental** · Two board mandates changed the reasons in all six fictional files and the next step in four. This test cannot tell the board which limits are wiser.

<picture>
  <source media="(max-width: 760px)" srcset="mandates-en-small.svg">
  <img width="100%" src="mandates-en.svg" alt="Two board mandates changed the reasons in all six fictional files and the next step in four. This test cannot tell the board which limits are wiser.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#mandates) · [Mermaid](mandates-en.mmd) · [Mobile SVG](mandates-en-small.svg) · [Wide SVG](mandates-en.svg) · [Basis and limits](../../research/treasury/mandates/README.md)

<a name="supply"></a>

## 10 · How far can we trace a phone?

**Experimental** · From extraction through recovery, every transfer raises a question about origin and custody. This illustrative chain makes no claim about a specific supplier.

<picture>
  <source media="(max-width: 760px)" srcset="../media/chain/route-en-small-print.svg">
  <img width="100%" src="../media/chain/route-en-print.svg" alt="From extraction through recovery, every transfer raises a question about origin and custody. This illustrative chain makes no claim about a specific supplier.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#supply) · [Mermaid](sources/supply-en.mmd) · [Mobile SVG](../media/chain/route-en-small-print.svg) · [Wide SVG](../media/chain/route-en-print.svg) · [Basis and limits](../CHAIN.md)

<a name="bid"></a>

## 11 · Is the bid worth the extra cost?

**Experimental** · The example separates the electricity evidence gap from the economics of closing it. A break-even point tells us what would need to change.

<picture>
  <source media="(max-width: 760px)" srcset="../media/decision/bid-en-small.svg">
  <img width="100%" src="../media/decision/bid-en.svg" alt="The example separates the electricity evidence gap from the economics of closing it. A break-even point tells us what would need to change.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#bid) · [Mermaid](sources/bid-en.mmd) · [Mobile SVG](../media/decision/bid-en-small.svg) · [Wide SVG](../media/decision/bid-en.svg) · [Basis and limits](../DECISION.md)

<a name="delivery"></a>

## 12 · Can every date be promised?

**Experimental** · The public 2018 timeline supports different actions on different dates. These proposed actions are hypothetical. They do not describe company decisions.

<picture>
  <source media="(max-width: 760px)" srcset="../media/landing/decision-en-small.svg">
  <img width="100%" src="../media/landing/decision-en.svg" alt="The public 2018 timeline supports different actions on different dates. These proposed actions are hypothetical. They do not describe company decisions.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#delivery) · [Mermaid](sources/delivery-en.mmd) · [Mobile SVG](../media/landing/decision-en-small.svg) · [Wide SVG](../media/landing/decision-en.svg) · [Basis and limits](../media/landing/README.md)

<a name="electricity"></a>

## 13 · Do power use and emissions move together?

**Experimental** · Compare changes within each reporting boundary. Power demand and market-based Scope 2 can move in different directions. The chart alone cannot explain why.

<picture>
  <source media="(max-width: 760px)" srcset="../media/landing/electricity-en-small.svg">
  <img width="100%" src="../media/landing/electricity-en.svg" alt="Compare changes within each reporting boundary. Power demand and market-based Scope 2 can move in different directions. The chart alone cannot explain why.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#electricity) · [Mermaid](sources/electricity-en.mmd) · [Mobile SVG](../media/landing/electricity-en-small.svg) · [Wide SVG](../media/landing/electricity-en.svg) · [Basis and limits](../media/landing/README.md)

<a name="philosophy"></a>

## 14 · What is WSE trying to learn?

**Research hypothesis** · Read upward from research to an engine, an open protocol and useful applications. Follow the return arrow. A failed application can expose a question worth studying.

<picture>
  <source media="(max-width: 760px)" srcset="philosophy-en-small.svg">
  <img width="100%" src="philosophy-en.svg" alt="Read upward from research to an engine, an open protocol and useful applications. Follow the return arrow. A failed application can expose a question worth studying.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#philosophy) · [Mermaid](philosophy-en.mmd) · [Mobile SVG](philosophy-en-small.svg) · [Wide SVG](philosophy-en.svg) · [Basis and limits](../JUDGMENT.md)

<a name="stack"></a>

## 15 · Where could WSE fit?

**Research hypothesis** · Could independent systems exchange the same request and findings? Today’s treasury replay requires the matching evaluator build. Interoperability remains unproven.

<picture>
  <source media="(max-width: 760px)" srcset="stack-en-small.svg">
  <img width="100%" src="stack-en.svg" alt="Could independent systems exchange the same request and findings? Today’s treasury replay requires the matching evaluator build. Interoperability remains unproven.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#stack) · [Mermaid](stack-en.mmd) · [Mobile SVG](stack-en-small.svg) · [Wide SVG](stack-en.svg) · [Basis and limits](../DECISION-ROUTING.md)

<a name="reuse"></a>

## 16 · One report, three questions

**Research hypothesis** · The factory needs the lot, the buyer needs the revision and the auditor needs the period. Sharing evidence by permission would still require three separate judgments.

<picture>
  <source media="(max-width: 760px)" srcset="../media/decision-flow/report-en-small-print.svg">
  <img width="100%" src="../media/decision-flow/report-en-print.svg" alt="The factory needs the lot, the buyer needs the revision and the auditor needs the period. Sharing evidence by permission would still require three separate judgments.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#reuse) · [Mermaid](../media/decision-flow/report-en.mmd) · [Mobile SVG](../media/decision-flow/report-en-small-print.svg) · [Wide SVG](../media/decision-flow/report-en-print.svg) · [Basis and limits](../DECISION-ROUTING.md)

<a name="memory"></a>

## 17 · What should a successor inherit?

**Research hypothesis** · Keep the evidence and assumptions as they stood before the outcome. Compare the forecast with what happened and record what a successor should reconsider.

<picture>
  <source media="(max-width: 760px)" srcset="memory-en-small.svg">
  <img width="100%" src="memory-en.svg" alt="Keep the evidence and assumptions as they stood before the outcome. Compare the forecast with what happened and record what a successor should reconsider.">
</picture>

[View online](https://andydrewie.github.io/world-standards-engine/atlas/index.html#memory) · [Mermaid](memory-en.mmd) · [Mobile SVG](memory-en-small.svg) · [Wide SVG](memory-en.svg) · [Basis and limits](../JUDGMENT.md)

Earlier study · [The original memory sketch](../media/decision-flow/history.mmd) and [its vector drawing](../media/decision-flow/history-print.svg).
