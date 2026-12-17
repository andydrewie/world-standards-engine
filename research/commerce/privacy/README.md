# Can we answer the buyer without sending the file?

**Private research · G7 · 17 December 2026** · [繁體中文](zh-Hant.md) · [Permission and law](review.md) · [Signed exchange](exchange.md) · [Source register](sources.json)

A buyer wants to know whether the seller can trace a specific lot to its present custodian. The seller can keep the serial numbers, parties, sites, commercial terms and review notes on its own machine. **Permission to inspect the file does not permit the seller to send even a short answer.** The original synthetic export receipts say `review` and `none`. Keep the answer back.

In a separate exercise the file owner permits a limited finding for this buyer. The local [adapter](../../../wse/commerce/privacy.py) checks the permissions, repeats the commerce evaluation and isolates the custody evidence and the continuity of the recorded movements. If both support the finding, the business payload contains just a random reference, the date and the condition state. No answer establishes delivery, ownership, export eligibility, entitlement to credit or permission to act. All keys, parties, dates and grants in the examples are fixtures.

## What a single answer leaves out

| Reader | Decision | What to request next |
|---|---|---|
| Seller’s custodian | May the reviewer inspect these records and may this buyer receive this predicate for this purpose? | Check each permission, the prior recipients, legal and contractual restrictions, retention schedule and transfer route. Withhold if the checks remain open. |
| Buyer | Is there current, scoped support for the custody finding? | Supply a fresh challenge through a trusted verifier. Check the expected role, date, subject alias and key pins separately. A refusal leaves this unanswered. |
| Independent examiner | Did these particular records support the claim about this particular lot at the stated cutoff? | Under separate inspection permission, reconcile receipt references, serial range, handoffs, time, ownership claims and contrary evidence. Escalate disputed scope or authority to a person who can stop reliance. |
| Owner after a challenge | Which earlier recipients need review or a notice? | Suspend use, record the challenge, retrieve independent evidence and assess notification duties. Reassess cumulative disclosure before any replacement. The software contacts nobody. |

The signed demonstration runs in one trusted local process. Distinct test keys represent three roles. It supplies no independent institutions, secure transport, identity checks, production key custody, rights adjudication or retention service. The [exchange notes](exchange.md) define every retained and released field.

## Two replies can reveal a quantity

Suppose a supplier’s available quantity is one of **10 through 17**, and the buyer and lender compare notes.

| Question | Answer when the quantity is 14 | What remains possible if seen alone |
|---|---|---|
| Buyer asks whether there are at least 14 | Yes | 14, 15, 16, 17 |
| Lender asks whether there are at least 15 | No | 10, 11, 12, 13, 14 |

Together they identify **14**. If the supplier refuses only when its actual reply would identify 14, the refusal reveals 14 as well. In the guarded exercise, every supplier left in the first group withholds the second answer. A question about 16 can still be answered because it divides the group into two pairs.

A public correction that removes one unit changes the meaning of a repeated request. Asking about 14 after the correction asks about 15 in the original file. The old answer still counts. The correction in this example applies identically to every possible quantity. A disputed or confidential correction would require a different model.

### Results on the fixed menu

[Questions fixed before scoring](plan.md) · [Direct enumeration](transcripts.py) · [Exact counts](transcripts.json) · [Later challenges](challenge.md) · [Tests](../../../tests/commerce/test_privacy.py)

The buyer asks first, then the lender, then the buyer. Each can ask about a threshold from 10 through 18. Repeats and constant answers count. That gives 729 schedules, 5,832 combinations of a schedule and an initial quantity, and 17,496 requested answers per method. The observer knows the questions, policy, response order, refusals and the initial menu. A disclosure in this table means the entire transcript is consistent with only one quantity.

| Policy | Unique quantity out of 5,832 | Answers given out of 17,496 | Wrong answers among those given |
|---|---:|---:|---:|
| Answer everything | 722 | 17,496 | 0 |
| Separate history per recipient | 122 | 13,644 | 0 |
| Refuse only if the actual answer would identify the quantity | 606 | 16,230 | 0 |
| Check every possible answer against the joint history | 0 | 13,720 | 0 |
| Refuse everything | 0 | 0 | Undefined |

**Counting answers can reverse the comparison.** The joint guard supplies 76 more answers than the separate guards. A [post hoc recount](adaptive.py) asks whether the outcome was still uncertain to the combined observer just before each question. Only 6,588 of the joint guard’s answers were uncertain, compared with 7,084 for separate histories. The remaining 7,132 and 6,560 respectively were predictable. The additional information under separate histories can itself be costly. Neither count measures commercial value. These constructed comparisons cannot establish real-world risk or workload.

**Why this particular guard works.** Retain the set of possible *initial* quantities consistent with public knowledge and all observed replies. Before consulting the actual quantity, partition that set by every possible next answer. If a nonempty group would contain just one quantity, withhold for the entire current set. Every member then generates the same refusal. Otherwise send the truthful answer and keep its group. Starting with at least two possibilities, each step thus leaves at least two. This argument assumes deterministic predicates, complete prior observations, a common public schedule or one chosen from earlier observations, and no other visible channel. It covers no hidden uncertainty about which rule generated an old reply.

**A counterexample outside that model.** Suppose the supplier believes all eight quantities possible, but the buyer already knows the quantity is either 10 or 14. A yes for 14 then identifies 14. Providing the true prior to the guard changes the answer to a refusal. One remaining possibility before the request is already a failure of the two-value floor. A later refusal cannot restore it. The count says nothing about guessing probabilities or the value of learning a range.

In a [later exercise](adaptive.py), the next question depended on prior answers and refusals, with a common one-unit correction after the second reply. Across the 255 nonempty subsets of the eight quantities there were 1,024 prior–quantity combinations. Eight were already unique. The guard exposed no additional singleton on the other 1,016 and gave 2,435 of 4,096 answers. The same constructed quantities appear many times. This additional stress test reuses the original population.

## What the earlier research changed

**Private lineage.** The Phase I disclosure and versions experiments showed how two separately acceptable reports could isolate a balance. The successor study preserved a failed prediction about tied first releases. Its later comparison found a higher refusal cost when a successor no longer knew which rule had been used. The transfer study kept the initial failure on an incomplete history. The memory study showed a favorable past vote could leave current authority completely undetermined. Those results concern separate invented populations. None is pooled into the table here.

For this study we therefore kept the recipient’s observations, release rule, refusals and replay context in the model. We distinguish current review from older statements. A custodian who lacks the relevant history should withhold and investigate. Any retention of that history needs its own lawful basis and limit. The ideas of intersecting releases and checking the information revealed by a denial have established precedents in [Ganta, Kasiviswanathan and Smith, §2.1](https://arxiv.org/pdf/0803.0032v2) and [Kenthapadi, Mishra and Nissim, §§4.1 and 4.3](https://cs.stanford.edu/people/kngk/papers/denialsLeakInformation-JCSS2013.pdf). We claim no priority.

## Reproduce locally

From the repository root use Python 3.12 with `cryptography==50.0.0`. The separate receiver uses the OpenSSL 3.5 command line. The custody adapter additionally requires the working commerce evaluator. The quantitative studies themselves use the standard library. No command sends messages, looks up customers, loads external credentials or publishes data.

~~~sh
python -B -m wse.commerce.privacy
python -B -m research.commerce.privacy.transcripts
python -B -m research.commerce.privacy.adaptive
python -B -m research.commerce.privacy.openssl_check
python -B -m unittest discover -s tests/commerce -p test_privacy.py
~~~

The demo suppresses random key, proof, token and nonce values from the replay summary. Without the optional signature provider it exits with an explicit error. The projection withholds content. A missing provider is a blocked signature check.

[What is covered](exchange.md) · [Technical and legal review](review.md) · [Release criteria](../record/acceptance.md)
