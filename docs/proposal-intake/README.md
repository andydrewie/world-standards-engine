# From a spoken request to a decision review

[繁體中文](README.zh-Hant.md) · [General workflow](#general-workflow) · [Existing treasury review](../TREASURY-FLOW.md)

**Design proposal.** Imagine showing a document or screen recording and saying, “Pay the supplier’s affiliate instead.” Astra would draft the change and show where each detail came from. You would check the draft before submitting it to WSE. The current [treasury workspace](../TREASURY.md) starts with structured data. It has no Astra, voice or recording input.

<picture>
  <source media="(max-width: 760px)" srcset="en-phone.svg">
  <img width="100%" src="en.svg" alt="Astra drafts a USD 40,000 advance to an affiliate. A person checks the draft. WSE finds that the total reaches the cap. Treasury must verify the account and Legal must check collection rights. Only an authorized person can approve payment separately.">
</picture>

[Phone](en-phone.svg) · [Desktop](en.svg) · [Editable Mermaid](en.mmd)

## What does confirmation establish?

**It establishes what you are asking for.** If the screen says USD 40,000 and the speaker says USD 14,000, the proposed interface should show both sources and keep the draft open. It should never guess which amount to submit.

**The payee still needs verification.** In the [fictional example](https://andydrewie.github.io/world-standards-engine/treasury/#cap/summary), USD 60,000 is outstanding. Another USD 40,000 reaches the buyer’s USD 100,000 limit exactly. The next step is `seek-evidence`. The earlier callback covered the seller’s account. Treasury needs an independent check of the new account. Legal must establish whether payment to the affiliate would settle the debt. These are [two of the outstanding checks](../TREASURY-PARTY.md).

**Change one fact.** Increase the advance by one cent and the limit alone requires `hold-proposal`. Lowering it again clears that objection. The questions about the affiliate remain open.

## General workflow

The proposed intake ends when you confirm the details. The [existing review](../TREASURY-FLOW.md#which-instruction-applies-now) returns a dated finding and a next step. If you change a term, submit a new review and retain the earlier result. Only `human-review` refers the proposal for a separate decision.

```mermaid
flowchart TB
    accTitle: From a spoken proposal to a structured review
    accDescr: Design proposal. Astra would draft a request with source references. A person must resolve discrepancies before asking WSE to evaluate it. A changed proposal returns for confirmation. Only a referral goes to an authorized person for a separate decision.
    subgraph intake["Proposed intake"]
        proposal["Show a document or screen recording<br/>Explain the proposed change aloud"]
        draft["Astra drafts the request<br/>Cite sources and flag uncertainty"]
        confirm{"Can you confirm each<br/>material detail?"}
        clarify["Resolve the discrepancy<br/>or leave the draft open"]
        proposal --> draft --> confirm
        confirm -->|No| clarify
        clarify -. Corrected draft .-> confirm
    end
    inputs["Institutional goals and limits<br/>Applicable rules and contracts<br/>Dated evidence and exposure"]
    wse["WSE reviews structured inputs"]
    review["Brief and JSON<br/>Dated findings, next step and owner"]
    revisit["Check what would change the answer<br/>Compare alternatives or add evidence"]
    decision["Outside WSE<br/>An authorized person decides"]
    confirm -->|Confirmed proposal| wse
    inputs --> wse --> review
    review --> revisit
    revisit -. Revised terms or evidence .-> confirm
    review -->|Only on referral| decision
    classDef core fill:#103637,stroke:#09645a,color:#fffefa
    classDef fact fill:#e2f1e9,stroke:#09645a,color:#103637
    classDef person fill:#fff2d9,stroke:#91401e,color:#703114
    class wse core
    class proposal,inputs,review fact
    class confirm,clarify,decision person
```

[Drawing source](draw.py) · To regenerate both layouts, run `python docs/proposal-intake/draw.py` from the repository root with Inkscape 1.4, Liberation and Noto CJK fonts. Add `--check` to verify the drawings and the two embedded graphs.
