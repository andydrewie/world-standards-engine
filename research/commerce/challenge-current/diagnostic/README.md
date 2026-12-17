# Which additional records would change W03 and W06?

**Both fictional files reached human review only after all three missing topics had matching, independent evidence.** The earlier [failure ledger](../failures.json) retains both disagreements. The observations here were designed after viewing those failures and have no role in the original score.

Each test begins from one exact archived request. [The supplemental filing code](../diagnostic.py) adds only the missing terms to selected relationship headers. It issues new, clearly fictional records on 15 December 2026, leaving every previously filed assertion intact. It never obtains scope or expected results from the evaluator. All non-documentary fields are checked for equality with the original request. No assumption about actual identity, priority, legal authority or the truth of any document follows.

* **Exposure** adds the buyer's role and entity fingerprint, the invoice identifier and contract.
* **Priority** adds the governing law.
* **Assignment** adds the buyer's role and entity fingerprint, the contract and governing law.

A pair contains a claimant and a distinct verifier using the original method for the topic. Each has its own source and reviewer. The named roles, issuer identities and verification are invented test inputs. The interventions were captured using the same isolated evaluator and executable as the [archived replay](../README.md).

## Every subset, with no change to financial terms

The three bits below represent exposure, priority and assignment in that order. A one supplies the expanded link and its pair. Both W03 and W06 gave the following pattern.

| Bits | Outstanding matters | Conditional numerical ceiling | Instruction |
| --- | --- | ---: | --- |
| 000 | Exposure, priority, assignment, security | Unknown | Seek evidence |
| 001 | Exposure, priority, security | Unknown | Seek evidence |
| 010 | Exposure, assignment, security | Unknown | Seek evidence |
| 011 | Exposure | USD 35,000 | Seek evidence |
| 100 | Priority, assignment, security | Unknown | Seek evidence |
| 101 | Priority, security | Unknown | Seek evidence |
| 110 | Assignment, security | Unknown | Seek evidence |
| 111 | None of the selected checks | USD 35,000 | Human review |

At 011 and 111, the conditional collateral amounts are USD 35,000 in W03 and USD 42,500 in W06. The cash constraint keeps the numerical ceiling at USD 35,000 in each. At 011 the completeness of existing exposure is still unverified. The missing exact ceiling in the other rows coexists with an optimistic upper bound of USD 35,000. These conditional figures never authorize funding.

## Controls and limits

Changing the three headers alone, adding only claimant statements or using a common origin within each pair leaves both cases awaiting evidence. An adverse priority verification alongside a favorable assertion holds both proposals. All three favorable pairs still leave W01 blocked at an optimistic USD 34,999.99. They leave W02 awaiting a haircut at an optimistic USD 35,000.00. No financial assumption changed between a control and its own archived source.

The 26 separate observations consist of sixteen subset runs, eight documentation controls and two financial controls. Two subset runs intentionally repeat the original inputs unchanged. [The results](results.json) give exact cents, input and parent hashes, added record counts, open items and blocking reasons. The [individual requests](requests.jsonl.xz) and [receipts](observations.json.xz) permit replay. The [checksums](SHA256SUMS) cover the code and data of this additional experiment.

From the repository root, use the first command to audit the retained observations. The second also runs the installed evaluator and compares the selected results, with the project dependencies and compiled kernel available.

```sh
python3 -B research/commerce/challenge-current/diagnostic.py --check
python3 -B research/commerce/challenge-current/diagnostic.py --live
```

**繁體中文。** 在 W03 與 W06 僅補齊擔保順位及債權讓與資料，雖可算出 35,000 美元的條件上限，仍須核對既有曝險。三類資料各有獨立佐證後才交由人員覆核。W01 仍差一美分，須攔下。W02 的折減率仍不明。這 26 筆觀察是看到先前結果後才設計的補件實驗，未更動原評分。
