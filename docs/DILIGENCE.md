# Capital due diligence · 資本配置盡職調查

[Eight kinds of capital decision](CAPITAL.md) · [Acquisition](https://andydrewie.github.io/world-standards-engine/diligence/?case=acquisition) · [High-yield debt](https://andydrewie.github.io/world-standards-engine/diligence/?case=bond) · [收購](https://andydrewie.github.io/world-standards-engine/diligence/?case=acquisition&lang=zh-Hant) · [非投資等級債券](https://andydrewie.github.io/world-standards-engine/diligence/?case=bond&lang=zh-Hant)

**One missing piece of evidence can change a bid or a credit decision.** Choose a date to see what the team could support then. Expand the evidence to see the source reference, responsible role and exact question. Download that date’s input and result separately.

Both companies and all documents, yields, terms and figures in the walkthrough are fictional. The committee reviews one assumption at a time. A positive answer cannot authorize a bid, signature, closing, payment or trade.

**兩個案例均屬虛構。** 選擇日期，查看當時已有的佐證、待查事項及負責人。可下載該日輸入與判讀結果。確認一項假設，只代表這項假設可以送交審議。出價、簽約、交割、付款與交易仍須另行授權。

## 01 · A customer can leave

Harbor Capital is considering the purchase of all shares in Island Logic, a Taiwanese chip designer. The bid assumes Customer A stays. Counsel reports that §12 of the signed agreement gives A a termination right if control changes. The buyer’s own policy requires a written waiver when such a customer represents at least 25% of annual sales. That threshold is a fictional investment mandate.

- Controller · FY2025 sales of NT$400 million to A divided by NT$1 billion of total sales = **40%**. Compare exact integers against the threshold in basis points before rounding for display.
- Commercial lead · At an even monthly pace, six months without these orders puts **NT$200 million of sales** at risk if there is no replacement or catch-up. This is a sensitivity. Estimating the price impact requires contribution margins, contract costs, tax and cash-flow timing.
- Deal counsel · A refusal to waive the right leaves the unchanged sales assumption outside policy. It does not prove the customer will leave. A waiver addresses this particular right. It cannot guarantee future orders.
- Committee · Request a revised case, negotiate protection or decline to proceed. The screen cannot choose a price.

[Native input](../cases/diligence/acquisition.json) · [Fourteen diligence requests](ACQUISITION-DILIGENCE.md) · [Buyer checklist](standards/acquisition-policy.md) · [Financial and contract logic](../wse/diligence_acquisition.py)

## 03 · A quote cannot fund repayment

Meridian Credit Fund is considering Alder Forge’s senior unsecured notes due 30 September 2027. The 8.25% coupon and illustrative 11.4% quoted yield describe different things. The engine takes both as context. It does not derive a yield from a price.

From 14 December 2026 through 13 December 2027, scheduled payments total **US$140 million**. The schedule includes $120m principal, $12m cash interest including financing costs and $8m other mandatory payments. Cash of $44m includes $14m restricted. That leaves $30m plus a confirmed $55m revolver, or **$85m**. The gap against supported sources is **$55m**.

A distinct $65m facility can take available funding to $150m and leave $10m arithmetic headroom. Require signed terms and confirmation that the full amount is drawable. Counsel separately checks priority and covenant permission. An adverse legal finding can hold the screen even with headroom. A nonbinding indication receives zero credit. Missing confirmation can leave the case open if the line could change the answer.

[Native input](../cases/diligence/bond.json) · [Twelve credit questions](HIGH-YIELD.md) · [Investor checklist](standards/high-yield-policy.md) · [Funding combinations](../wse/diligence_credit.py)

**Assumptions to challenge.** The reviewed debt schedule includes all uses once. Funding sources are independent, usable together by the same obligor, net of shared caps and available when needed. Future operating inflows receive no credit in this conservative example. Check individual payment dates, availability, overlapping limits, sources and draw costs separately. An annual aggregate cannot establish daily solvency. No rating, default probability, recovery model, trade instruction or fair value is produced.

## Four records, two distinct risks

| Knowledge date | Acquisition | Bond | Handoff |
| --- | --- | --- | --- |
| 14 Dec 2026 | No reply | Facility unconfirmed | Seek evidence |
| 15 Dec | Waiver refused | Indication only | Challenge the assumption |
| 17 Dec | Signed waiver reviewed | Draw conditions confirmed | Refer this assumption to people |
| 18 Dec | Waiver evidence withdrawn | Lender withdraws confirmation | Reopen the affected finding |

The committee date remains 21 December. Withdrawal removes support for reliance. It does not establish the legal cancellation of a waiver or facility.

## Run the evidence review locally

With the [repository prerequisites](REPOSITORY_SETUP.md) installed, run from the project root. The first invocation sets up the dependencies and Lean binaries. Prepared website results use the same Python and Lean path.

~~~sh
./scripts/review --diligence acquisition --cutoff 2026-12-15
./scripts/review --diligence bond --cutoff 2026-12-18 --previous 2026-12-17
~~~

For another proposal copy one of the two input files. Set a new immutable deal reference, fill in the context, clear the records array and request fresh scope identifiers. Use source references without sending private documents to a public site. Work locally with appropriate access controls. JSON files are unencrypted.

~~~sh
./scripts/review --diligence proposal.json --scopes
./scripts/review --diligence proposal.json --cutoff 2026-12-18
~~~

1. Use schema `wse-diligence/1`. Common fields name the buyer, subject, proposal, financial period, preparation and action dates. In the acquisition use one annual period, whole TWD and a concentration threshold in basis points. The bond accepts whole USD millions, a single 12-month window from preparation, one issuer and three distinct instrument references. An altered context requires fresh evidence.
2. For each reviewed assertion append `key`, `scope`, `reviewer`, `ref`, `recorded`, `validThrough` and `state`. The scope identifier binds the full context, case and key. Never relabel an old record with a new digest to transfer a finding. A digest cannot authenticate the document. Keep trusted copies of all revisions. The program cannot detect an entirely rewritten history.
3. Use `yes`, `no`, `unknown`, `conflict` or `withdrawn`. Dates use YYYY-MM-DD. The knowledge cutoff defaults to preparation and must fall on or before the action date. Only evidence recorded by the cutoff is visible. The latest day replaces earlier days for that key. A withdrawal, expired support or scope mismatch never revives an older yes. Positive and negative claims on the same day conflict. Support must remain valid through the review action. The stated funding horizon is a separate assertion.
4. Inspect `status`, `handoff`, `open`, `blocking`, `metrics`, `findings` and `evidence` in the returned `wse-diligence-result/1`. A known failed requirement takes priority over unresolved ones. Those open items stay visible. With `--previous`, compare changed evidence, findings and metrics separately. Exit code zero means the evaluation ran. Execution and publication permissions remain false.

**Broader research.** The [source picker](standards/usage.md) supports `--task acquisition` and `--task high-yield` for a wider, separately scoped Atlas review. The two internal policies supply 14 and 12 questions. The wider task selections also include external references. They do not feed this numerical screen automatically. A specialist must establish applicability and record the relevant conclusions. No document parser, data room, bank or trading connection is involved.

**Trust boundary.** [Python](../wse/diligence.py) validates the supplied packet, projects evidence and expiry, calculates integer comparisons and amounts, and prepares the handoff. The shared Lean [resolver](../engine/Wse/BoardEvidence.lean) and [evaluator](../engine/Wse/Semantics.lean) determine the evidence states and evaluate the supplied conditions. The result records input and binary digests. The case logic and Python arithmetic have regression tests. No new theorem or practitioner approval is claimed.
