# Decision handoff checks

These results describe the [seven-workflow release](https://github.com/andydrewie/world-standards-engine/tree/dc6409793e6d41fbe50af199d0b6dcf75935a265). See [scope and handoff checks](scope.md) for the next revision and current work queue.

14 December 2026 · [Build record](manifest.json) · [Public example input](../../cases/route/advance.json) → [Result](advance.json) · [Contract](../../docs/ROUTE.md)

**A historical referral is unsafe to reuse after the payment changes.** The 14 December result was correct for the original instruction. Its old count of later assertions missed two later changes to the transaction itself. The [correction record](../../research/atlas/advance-replay.md) and [router tests](../../tests/atlas/test_route.py) preserve the original finding and verify a current handoff of `reassess`. The later limit breach remains visible. A later view must account for every unresolved item before referral.

## Verification on the publishing build

With the [project dependencies and Lean binaries](../../docs/REPOSITORY_SETUP.md) available, run from the repository root.

~~~sh
python -m research.route.example | cmp - cases/route/advance.json
python -m wse.route cases/route/advance.json
python -m wse.capacity reconsidered --cutoff 2026-12-17
python -m unittest discover -s tests/atlas -v
python -m wse.coverage --check
python -m wse.atlas_docs --check
python -m research.chain.publish --check
python media/sign/check_readmes.py
~~~

- **111 of 111 tests** in the source and decision suite passed, including the seven supported paths, prior cutoffs, blocked or expired evidence, reversion, exposure limits, malformed requests and loopback behavior. The tests include a simulated internal inconsistency. Earlier code checked only outer permissions and could retain a contradictory nested grant. The current adapter and response contract reject that case.
- All three prepared buyer responses reproduced their exported native briefs. The same nine order assessments remain in the prepared reader. The dated trace distinguishes the modeled consent rule, reviewer record, scope, correction owner and limits. It cannot authenticate a buyer’s letter.
- Eight links reopened with the same selected reply and headline on a staged site. The matrix used two changes from refusal, two languages and two viewport sizes in fresh Chromium contexts. The lower consent banner had a dark background override that left text near 1∶1 contrast. The lowest of nine sampled text ratios after correction was 6.14∶1 across three widths and two languages. This checks the sampled panel only.
- The [board case](../../docs/CAPACITY.md) uses the existing Lean engine for the modeled conditions. Python supplies the bindings, review logic and weighted comparison. Changing a preference cannot admit an ineligible alternative. A tie requires a person to resolve it.
- The local run used the retained Lean executables named in the manifest. A clean build can produce different binary hashes. The regression suite compares the saved advance result with a fresh calculation after excluding the executable receipt and the digest over that receipt. Preserve the original for exact replay.

## Work queue

| State | Question | Evidence needed |
| --- | --- | --- |
| Implemented | Can a caller identify changes, stale views and blocked proposals? | [Router contract](../../docs/decision-route-v1.json) and [end-to-end cases](../../tests/atlas/test_route.py) |
| Implemented | Can a second reader trace a buyer reply and see what survives it? | [Dated consent history](../../apps/scope/ui/chain.js) and [browser tests](../../tests/scope/chain_ui.py) |
| Open | Can an independent practitioner validate the advance questions for a particular firm? | Its actual delegation, policy version, applicable law and completed professional review |
| Open | Does this reduce work without missing a mandatory hold? | Compare ordinary and WSE-assisted work on consecutive, permitted, redacted cases. Include preparation, repeat requests, disputes and false holds. Freeze the ordinary result first. |
| Open | Can a receiving institution trust the packet and enforce its permissions? | Independent custody, signed evidence and a separately tested authorization boundary |

The examples are fictional. No customer, auditor or financial institution supplied these judgments. The tests establish behavior of specified examples and guard conditions. They cannot measure human demand, legal sufficiency, time savings or operating effectiveness.
