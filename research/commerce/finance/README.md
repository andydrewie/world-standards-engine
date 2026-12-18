# Supply chain finance review

**Can the buyer fund this exact proposal, who can collect, and what could still be due if the goods cannot move?** Keep those questions separate. A reserve calculation can identify the next feasible amount. It cannot verify a bank account, release collateral, override a prohibition or postpone an independent payment duty.

Private research · 17 December 2026 · [繁體中文](zh-Hant.md) · [Commerce record](../README.md) · [Acceptance criteria](../record/acceptance.md)

| If you are reviewing… | Start with | Evidence that can change the answer |
| --- | --- | --- |
| A USD 40,000 supplier advance and changed beneficiary | [Reserve and recovery](economics.md#reserve-and-recovery), [payment rights](instruments.md#advances-and-changed-beneficiaries) | Additional costs reduce the reserve ceiling to 35,000. One cent more fails. One extra recovery day separately fails. A new collection instruction still needs independent proof. |
| A multiyear silicon carbide commitment | [Renesas and Wolfspeed](wolfspeed.md), [dated records](timeline.json) | A USD 2 billion unsecured loan was funded in three draws. Check entity, maturity, conditions, priority, calendar and replacement instruments. |
| Receivables finance, duplicate funding or competing claims | [Assignment review](instruments.md#receivables), [early-payment costs](economics.md#which-early-payment) | A first notice, first filing and final discharge may involve different parties. Prove ownership, authorization and priority. |
| Inventory and purchase orders | [Warehouse and order controls](instruments.md#warehouse-and-order-finance), [combined shock](economics.md#a-single-regulatory-shock) | Confirm the lot still exists and may lawfully be sold. Revisit eligibility, production costs, demand and ongoing repayment. |
| A guarantee, standby or documentary credit | [Independent undertakings](instruments.md#independent-undertakings) | A commercial dispute can coexist with a bank obligation. A binding prohibition on the precise payment can still block the transfer. Keep deadlines live. |
| Deterioration and insolvency | [Case questions](instruments.md#insolvency), [loss and priority](economics.md#credit-loss-and-priority) | Check collateral, stay, actual orders, valuation timing and mutually exclusive recoveries. Avoid a manufactured issuer PD. |
| Acquisition or vertical integration | [Acquisition review](instruments.md#acquisition-and-integration), [buy or reserve](economics.md#buy-or-reserve) | Separate the equity cheque from liquidity required to close. Check consent, competition, control and dependencies that remain after acquisition. |
| Reporting and risk | [Accounting](accounting.md), [market signals](economics.md#market-signals-and-operating-costs) | Match actual reporting entity, period and regime. Reconcile supplier-funded balances independently from confirmed amounts. |

## Challenge the result

1. Start at 5 July 2023. What evidence establishes funding? The announcement supports a program and a ceiling. A receipt appears in a later filing.
2. Compare 30 June with 1 July 2025. A petition occurred on 30 June. The selected evidence is a 1 July SEC record. Check what disappears when restricted to the earlier record set.
3. Compare the USD 2,062 million principal, USD 2,127,009,166.67 plan definition and JPY 236,600 million annual loss. Identify debtor, holder, date, currency and measurement basis before combining any values. Move one proposed capitalization date back a day. The apparent exact reconciliation changes by USD 555.55.
4. Give two financiers a claim to the same invoice. A verified collection account and buyer confirmation leave other creditor rights unresolved. Replace the invoice with an independent undertaking and rerun the dispute and legal coverage questions.
5. Test a shipment-only restriction, then one expressly covering the payment. Identify the exact act to stop, the obligations and clocks still open and the evidence necessary for the next decision.

## Reproduce locally

From the repository root, using Python 3.12 with its standard library. These commands make no external calls.

```sh
python3 -B research/commerce/finance/verify.py
python3 -B research/commerce/finance/test_finance.py
python3 -B research/commerce/finance/verify.py --through 2025-06-30
python3 -B research/commerce/finance/verify.py --through 2025-07-01
```

* [verify.py](verify.py) validates the dated records, checks supporting identifiers and recorded rechecks, exercises knowledge-date boundaries and reconstructs selected numbers. The default output includes a **history** block and a separate **fiction** block. [workings.py](workings.py) contains the closed assumptions and calculations. Both scripts use explicit checks that remain active with Python optimization. No runtime recommendation is generated.
* [test_finance.py](test_finance.py) includes adverse changes to dates, references, duplicate amounts, currency, option treatment, estimates, receipt status and cents. [Review notes](review.md) describe results and limitations. These checks exercise a specific fixture set, not an intake validator for arbitrary dossiers.
* The optional `--receipt SOURCE_ID FILE` checks the length and SHA-256 of a locally held decoded HTTP response body. Use `AU-9/pdf`, `AU-7/pdf` or `AU-107/pdf` for a registered companion PDF. A changed page can fail the byte comparison while the relevant wording is unchanged. Never replace the original receipt to make a comparison pass.
* Use `--spans SOURCE_ID FILE` instead to compare a historical body and its [selected passages](anchors.json). Only this option uses lxml for HTML or pdftotext for PDF. Supply `-` instead of FILE to read original bytes from standard input. Confirm the repository version and local document rights first.
* [The existing treasury engine](../../../wse/treasury_capital.py) is the reference for the inherited capital checks. See [the frozen baseline](../record/baseline.md) for engine findings. Finance examples supply independent arithmetic, not a second authorization engine. A favorable result is still subject to human review.

## How to read the evidence

[**sources.json**](sources.json) has 150 source records, including separate sections of enacted law. This count does not measure coverage or independent corroboration. Each record gives publisher, authority type, edition, scope, locators, rights key, original link and decoded-byte receipt. Three accounting sources also have companion editions. WBG-19 links only to the publisher landing page under its terms. That record’s main hash identifies the document reached from the page. The landing page has a separate hash.

[**timeline.json**](timeline.json) has 43 observations. Each carries the subject, event day or bounded interval, classification, supporting records, remaining challenge and, where applicable, amounts with explicit scales. Receipt events alone record amounts funded. Repeated reporting dates, group totals, estimates and retrospective comparative disclosures are separate. Decimal amounts are stored as strings. Outflows and losses are positive magnitudes identified by field. No FX translation is implicit.

**Time policy.** The event day measures the occurrence or reporting date. The available-by day is the latest document date of the selected supporting evidence. For EDGAR exhibits use the parent filing date, with acceptance timestamp separately preserved. For Renesas use the dated issuer report, archive or filing. Diagnostic receipt timestamps indicate when this study accessed a source, distinct from its historical public date. The reconstruction does not prove first publication, intraday availability, actual prior knowledge or a complete earlier search. The filter uses document dates at day resolution. Reviewer questions are present-day annotations. A historical decision also requires the rules in force and evidence accessible to that actor at the time.

**Authority policy.** Read the operative order and signed instrument in context. Use reported observations for the named issuer and period. Government text is jurisdictional. Industry guides supply terminology and risk practice. ICC publisher pages support identification only. The Australian examples illustrate a stated reporting profile. Calculations and decision questions are original analysis. When sources diverge, retain both and specify what needs confirmation. No document grants a license to redistribute all associated material. This package supplies independent analysis, public facts, references and receipts. It does not bundle licensed standards, issuer documents or market datasets.

**Review status.** Research and synthetic demonstrations only. No external practitioner approved the interpretations. Treasury owns cash and mandate evidence, credit owns exposure and recoveries, operations owns stock and qualification, trade specialists own presentation records, legal and compliance own governing rules and prohibitions, and the controller owns reporting judgments. These are proposed review responsibilities. This file neither authenticates an individual nor assigns real authority. Reopen affected conclusions whenever a payer, holder, beneficiary, venue, amount, contract, due date, legal regime, evidence source, reporting period or collateral status changes. Preserve the prior record.
