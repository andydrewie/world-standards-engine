# What did the next person receive?

14 December 2026 · [Build record](field.json) · [Earlier scope checks](scope.md) · [案例選單](https://andydrewie.github.io/world-standards-engine/reviews/zh-Hant.html)

A colleague who opens a link should recover the question, the relevant record and the next step. From the [review list](https://andydrewie.github.io/world-standards-engine/reviews/), copy an example with the adjacent button. From the [order](https://andydrewie.github.io/world-standards-engine/?example=refused#executive), change the buyer reply, then copy the handoff. Open it in another browser and compare the date, buyer reply and decision. Blank checklists omit the example facts. Fill them in only in approved storage.

## Reproduce the checks

Use the [project environment](../../docs/REPOSITORY_SETUP.md), its Lean executables and Chromium as in [CI](../../.github/workflows/verify.yml). Run from the repository root.

~~~sh
python -m wse.receipt cases/receipt/meeting.json
python -m wse.community --date 2027-01-05
python -m research.route.replay
python -m unittest discover -s tests/atlas -v
python -m unittest discover -s tests/scope -v
python -m research.chain.publish --check
python -m wse.atlas_docs --check
python -m wse.coverage --check
python media/sign/check_readmes.py
~~~

- **Meeting cutoff.** [Compare six logs](../../docs/RECEIPT.md). At 10:00 the secretary had no matching delivery record for revision B. All records show delivery at 10:07. Purchasing received a copy earlier. No log establishes what anyone read or approved. This is a separate Python timestamp check.
- **Community grant.** [Compare three dates](../../docs/COMMUNITY.md). On 5 January the market declined to host the book cart. The next day a correction covered that space and event. The existing Lean evaluator checks two conditions using the prepared evidence. People still verify the documents, choose a shortlist and decide on awards.
- **Repairs.** An entry with a missing receipt time could conceal a conflict with the claimed first arrival. A log made before issue also needs reconciliation. The [regression tests](../../tests/atlas/test_receipt.py) check ordering and missing values. The shared input validator rejects the text marker `NaN` as an identifier. If an import used that marker, suspend affected assessments, correct the mapping and replay the original packets.
- **Release checks.** The source and decision suite passed 153 tests and the scope suite passed 105. A separate staged Chromium pass covered 256 states in English and Traditional Chinese at seven widths from 320 to 1440 pixels. No document overflow exceeded one pixel. Eight fresh sessions reopened the chosen buyer reply and same result. These checks emulate browser sizes. The [film files](../../media/sign/README.md) are unchanged.

## Work queue

| Question | State | Next check |
| --- | --- | --- |
| Can a recipient identify who acts next? | Prepared handoff available | Compare the brief against the original file and ask a colleague to reconstruct the hold. |
| Can an earlier view be reused after a change? | [Local replay](../../docs/REPLAY-CONTRACT.md) tested | Check the receiving system’s cutoff, identity and retry behavior before operational reliance. |
| Are the modeled conditions sufficient? | Professional assessment pending | Confirm the actual policy, decision authority and evidence with their owners. |
| Does this save work without missing a hold? | Unknown | Record ordinary results first. Compare staff time, waiting, corrections, missed blockers and false holds on the same permitted cases. |

The two new examples are independent of the [eight-workflow local API](../../docs/ROUTE.md). The public reader shows fictional records. It cannot approve a proposal, issue a grant, move money or publish a decision.
