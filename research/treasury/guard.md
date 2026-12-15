# Who receives the next review?

The fictional buyer’s routing policy `treasury-handoff/1` uses three Boolean inputs. The calling assessment identifies a historical view, a mandatory block and an incomplete review. Lean chooses the next step. The dated findings stay separate. No output grants approval, payment or publication authority.

| Exact result | Necessary and sufficient condition | Theorem in `Wse.TreasuryProofs` |
|---|---|---|
| `reassess` | Historical, whatever the findings | `reassessExactly` |
| `hold-proposal` | Current and blocked, including cases with missing evidence | `holdExactly` |
| `seek-evidence` | Current, unblocked and incomplete | `seekEvidenceExactly` |
| `human-review` | Current, unblocked and complete | `humanReviewExactly` |

Commit `b47c5c24ba5179ebbb645e1e8cb3dc4937cf8947` froze the [executed function](../../engine/Wse/Treasury.lean), [propositions](../../engine/Wse/TreasuryTargets.lean), [argument parser](../../engine/TreasuryMain.lean) and Lean version before [proof work](../../engine/Wse/TreasuryProofs.lean). The [lock](guard-targets.sha256) has SHA-256 `43dcc1fcf830aa76255297e0d39f408757b8406007e6d75b36caa71bd7cee1b8`. Each proposition quantifies over all three flags without additional premises.

## Reproduce the checks

Use a trusted checkout with the [Python dependencies and pinned Lean toolchain](../../docs/REPOSITORY_SETUP.md#structure). From the repository root run

~~~sh
python engine/check_treasury.py
.lake/build/bin/wse-treasury false true true
.lake/build/bin/wse-treasury true true true
~~~

The two commands after the check give `hold-proposal` and `reassess`. The [Python adapter](../../wse/treasury_guard.py) checks exact input types and reply bytes. It raises `EngineUnavailable` on failure. Its `provenance()` records the local executable hash, lock hash and policy version.

The [checker](../../engine/check_treasury.py) verifies the lock before and after the run. The [auditor](../../engine/Audit.lean) checks the exact target types and replays the proofs with Lean’s kernel at trust level 0. All four passed with **no axiom dependencies**. Both the altered statement and the indirect unfinished proof were rejected. A separate check in a disposable copy disabled historical routing, then updated the lock to match the edit. The checker rejected both attempts before building. All 20 earlier declarations also replayed under their original axiom policy.

In a fresh build directory on 14 December 2026 UTC with Lean 4.24.0 and Python 3.12.14, the [five adapter tests](../../tests/atlas/test_treasury_guard.py) passed, including all eight flag combinations, invalid values, timeouts and malformed replies. The executable matched the local working build at SHA-256 `1cabd961ecf6a93fef14899d92ad99e5a7ae1fc69102f680f4916e29cb9c2232`. Other hosts may generate different bytes.

## Limits

The proofs cover the returned string for each typed input. They assume that the caller classified dates, evidence, policy, arithmetic and restrictions correctly. They give no assurance about a bank account, legal obligation or particular payment. The bridge, parser, compiler, executable installation and presentation rely on testing and a trusted local build. A digest identifies bytes against a trusted reference. An attacker able to replace the verifier and its references is outside this check. Replay uses Lean’s own kernel. External proof source requires isolated review before elaboration.
