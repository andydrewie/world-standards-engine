# Does the record cover the proposal?

14 December 2026 · [Build record](scope.json) · [Earlier results](README.md) · [Try all three cases](https://andydrewie.github.io/world-standards-engine/match/) · [中文說明](../../docs/MATCH.md#核對範圍與日期)

**An exact number can answer the wrong question.** The group has NT$80 million. The subsidiary needs NT$8 million by 21 December. On 15 December the records show only NT$6 million is unrestricted and the first draw date falls a day too late. On the 16th both conditions improve. On the 17th the bank withdraws its timing confirmation. Recheck the timing. The new balance calculation still holds.

The [lot, training purpose and cash cases](../../docs/MATCH.md) are fictional. Each has five dated views. The last view of each can go to a person for review. Earlier views carry a current instruction to reassess because the packet contains later evidence. There is no authority to use data, install a part or release money.

## Reproduce the checks

From the repository root after [setup](../../docs/REPOSITORY_SETUP.md#run-a-reviewed-checkout), use the project environment and the two Lean executables. For the UI checks install Chromium as described in the [verification workflow](../../.github/workflows/verify.yml). Use the [history replay](../../docs/MATCH.md#replay-the-three-histories) to inspect each finding.

~~~sh
python -m unittest discover -s tests/atlas -v
python -m unittest discover -s tests/scope -v
python -B -m research.route.replay
python -m research.chain.publish --check
python -m wse.atlas_docs --check
python -m wse.coverage --check
python media/sign/check_readmes.py
~~~

- The source and decision run passed 135 tests. The [navigation test](../../tests/atlas/test_review_links.py) added after discovery also passed. Five reader tests reran on the final files. The combined count is 136 distinct tests. The order and scope suite passed 105 tests.
- [Scope checks](../../tests/atlas/test_scope_match.py) include equal-day conflict, missing evidence, wrong subjects, expired records, exact funding, reversal, later versions and malformed evaluator replies. During development, repeating the string `undefined` on both sides of a lot comparison produced a false match. The common validator now rejects that reserved value. Review any import whose missing values had been encoded as text. The engine does not authenticate local identifiers.
- The [viewer tests](../../tests/atlas/test_match_site.py) exercise dates, copied addresses, a denied clipboard, downloads and fixture changes. The [handoff tests](../../tests/atlas/test_trial.py) exercise an order refusal and a comparison with a checklist, including invalid costs, editing and print. The [retry contract](../../docs/REPLAY-CONTRACT.md) rejects stale requests and late responses.
- The staged bilingual reader produced 172 inspected states at seven widths with no measured horizontal document overflow. Eight fresh contexts reopened changed buyer replies with the same choice and answer. These are Chromium checks. The [ten film exports](../../media/sign/README.md) and nine order assessments remain unchanged.

## Work queue

| State | Question | Next check |
| --- | --- | --- |
| Implemented | Does a reviewed assertion match the proposed action at the requested date? | Replay the scope histories and inspect each difference, expiry and withdrawal. |
| Implemented | Does the next person know who follows up? | [Rehearse one fictional refusal](../../docs/TRIAL.md). Keep A1 within its approved scope. |
| Open | Is each control appropriate for the firm? | An authorized specialist must map the policy, assess the documents and confirm each delegation. |
| Open | Does an independent team benefit from using WSE? | Freeze ordinary results first. Compare misses, unnecessary holds and effort on permitted cases. Include setup, correction and abandoned attempts. |
| Open | Can a receiving organization rely on a shared record? | Verify provenance, custody, permissions, retention and independent authorization in that environment. |

These tests measure behavior of the supplied examples. They establish no staff savings or professional assurance. This release uses the existing Lean programs. Python binds evidence to the modeled questions, interprets the handoff and computes cash comparisons. The new bindings have no separate formal proof.
