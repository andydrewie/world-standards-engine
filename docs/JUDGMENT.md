# What should survive a decision?

[Four ambitions · 四個面向](https://andydrewie.github.io/world-standards-engine/atlas/#philosophy) · [組織記憶](https://andydrewie.github.io/world-standards-engine/atlas/zh-Hant.html#memory) · [Atlas sources](atlas/README.md)

**A company should be able to explain why a proposal looked sound on the day it was reviewed, what could overturn that judgment and who had authority to act.** An institution can learn from that explanation even if it never buys the software.

15 December 2026 · Founder direction · [Product decisions](PRODUCT-DECISIONS.md) · [What the software does](../COVERAGE.md) · [Today's payment flow](TREASURY-FLOW.md) · [繁體中文](#繁體中文)

## Four ambitions

The founder's diagram is a long-term hypothesis. Read upward from the research question. Follow the return arrow when experience exposes a mistake or a question worth studying.

```mermaid
flowchart BT
    A["Intellectual Research<br/>The nature of good judgment"]
    B["General-Purpose Decision Engine<br/>Formal reasoning, evidence and institutional intent"]
    C["Open Decision Protocol<br/>Interoperability between humans, agents and organizations"]
    D["Commercial Applications<br/>Treasury, acquisitions, governance and supply chains"]

    A --> B
    B --> C
    C --> D
    D -->|Real-world discoveries| A
```

Research can improve a decision model. An engine can make a model usable across cases. An independently implementable protocol could carry the result across institutions. Use in an application could reveal which assumptions fail. Each arrow needs its own evidence.

| Question | Evidence worth keeping | Current boundary |
|---|---|---|
| **Commercial** · Would a team choose WSE again? | Correct handoffs, total effort including preparation, fewer repeated requests, voluntary reuse and ultimately an actual payment for the product. | The first test concerns a supplier changing a payment beneficiary. Synthetic replays and an empty field kit demonstrate no demand. |
| **Technological** · Which parts of a review transfer? | Run a different decision through the same interface. Record any special rules, lost distinctions and failures. | [Capacity and lot comparisons](TRANSFER-REVIEW.md) reuse the dated handoff. Only the buyer profile applies the extra treasury checks. |
| **Infrastructural** · Could another team implement the same exchange? | A separately written receiver handles valid, unknown, disputed, stale and rejected cases consistently. Record discrepancies and version transitions. | A local schema and replay fixtures exist. The current replay requires the original evaluator build. Independent implementation, adoption and licensing remain open. |
| **Intellectual** · What did we learn about judgment? | Preserve the original question, competing readings, evidence available then, failed predictions and what would change a conclusion. Other researchers should be able to reproduce or challenge it. | [Six original disagreements](../research/treasury/challenge/README.md) and [the file history failures](../research/treasury/queue.md) already warrant study. Their value does not depend on sales. |

A signed contract would speak to the first question. It could leave all three others unanswered. A failed pilot can still yield useful knowledge.

## Principles for subsequent work

1. Allow any serious question about human or institutional judgment to be investigated.
2. Keep the architecture general where several applications actually share semantics.
3. Preserve the possibility of an open protocol that others can implement.
4. Make each selected application useful to someone with a concrete decision to make.
5. Use observed results to decide which applications merit more investment.
6. Protect fundamental research even when it has no near-term commercial justification.
7. Label what has been demonstrated, what is experimental, what is a research hypothesis and what remains an aspiration. State the relevant conditions for every claim.

## What changes now, and what can wait?

**Keep assumptions local.** This buyer specifies an order, currency, roles, date range and limits. Keep them visible in the [party](TREASURY-PARTY.md) and [capital](TREASURY-CAPITAL.md) policies. A universal rule about acceptable currency, recovery days or who may approve would distort other decisions. Wait for another independently specified buyer before introducing a policy language or generalized override hierarchy.

**Separate motivation from authority.** The mandate can preserve a purpose, preference and risk appetite. A cash reserve or missing authorization has its own force. A ranking or persuasive explanation cannot cancel it. Preserve the original reasons and record a later change of mandate as a new decision. Validate a proposed interpretation with the institution before representing it as policy. The institution decides what authority can be inherited.

**Keep the exchange intelligible.** People and software can inspect the same dated finding, present handoff, owner, evidence references and denied permissions. The [schema](treasury-v1.json) describes the local exchange. Replaying the exact evaluator guards one installation. Someone implementing another evaluator will need semantic test vectors and published rules for equivalence, unknowns and migration. A different build must not silently inherit an old receipt. Keep the existing eight-workflow interface unchanged.

**Resolve rights before distribution.** The project-wide code license is undecided. Code, a future specification, supplied evidence, test fixtures and publisher content can have different rights. A public description alone grants no implementation or redistribution rights. Record those decisions separately before offering a protocol for adoption.

**Keep the evidence of failure.** The [first receiver](../research/treasury/receiver/README.md) treated a placeholder as a custodian. Another failure let a later file erase an adverse opinion. Keep the original predictions and disagreements, contain the failure and replay after correction. Do not erase the history when the fix works.

## A research question worth retaining

*When does rechecking improve judgment, and when does it merely repeat work?* A revised guarantee can reopen several findings even when the gross amount stays the same. Some repetition may uncover a real change in recourse. Other repetition may simply cost time. Compare the rules against independent judgments on what actually changed. Preserve missed restrictions, unnecessary holds, repeated requests and total staff effort together. Review the evidence available **before** the outcome was known. A sound decision can still lead to a loss.

Ask which reasons a successor could recover from the record, which preferences were legitimate at the time and which judgments only the next decision maker can make. If the work exposes a question that falls outside the current product, keep it as a research question with a way to challenge it.

## References for investigation

These are prompts for inquiry. They imply no affiliation or endorsement.

| Reference | Question to study |
|---|---|
| Bell Labs | How could sustained fundamental work survive changes in commercial priorities? |
| Wolfram Research | Which representations make knowledge reusable without losing its meaning? |
| Lean | Which claims can be formalized, and what remains outside the proof? |
| Linux | What would allow independent maintainers to preserve compatible behavior? |
| Bloomberg | Which daily professional task earns repeated use under time pressure? |
| Stripe | Can a developer reproduce a meaningful failure and recover from it on the first attempt? |
| Berkshire Hathaway | How can an institution preserve capital-allocation principles while permitting principled disagreement? |
| Ethereum | Which rules could strangers verify independently while sensitive evidence stays private? |

## 繁體中文

**一份決策紀錄應該留下什麼？** 接手的人要能看懂當時為何這樣判斷、哪些事實足以改變結論，以及誰有權採取行動。上圖是待驗證的長期構想。研究促進模型進步，引擎讓模型可供重複使用，共通協定有望讓人與代理程式跨機構協作，實際使用的發現再回到研究。

- **商業。** 先看供應商更換收款人時，接手者能否抓到必要的暫緩原因、減少重工，並願意再次使用或付費。尚無實地成果。
- **技術。** 保留可共用的審查日期、證據、待查事項和交接方式。個別買方的限額、權限與風險偏好只適用於該情境。
- **基礎設施。** 讓人和軟體讀取同一份結果。目前須以相同版本重現。跨版本比對、授權條款與其他機構的獨立實作仍待驗證。
- **知識。** 即使沒有直接商業價值，仍要保存問題、不同解讀、失敗預測、修正原因及可推翻結論的證據。判斷品質與事後盈虧應分開評估。

保留基礎研究的自由。架構共用到哪裡，要看實例。每項應用都要能解決具體問題，後續投資由實際證據決定。清楚區分已驗證的功能、實驗、研究假設與長期願景。
