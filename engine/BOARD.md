# When can the board rely on a record?

A bank wants to approve a service contract. A certificate from the listed parent cannot satisfy a requirement on the bank. A later withdrawal can remove support even if a user keeps an earlier favourable certificate in the file. This release checks those conditions in the [executed evidence resolver](Wse/BoardEvidence.lean). The resulting four-valued facts go to the [same rule evaluator](README.md) as the earlier workspaces. The two executables have separate jobs. Neither supplies legal authority.

## Replay the checks

From the repository root with Python 3.12 and Lean 4.24.0 available, run

~~~sh
lake build Wse wse-eval wse-evidence
python engine/check_board.py
python engine/check_proofs.py
~~~

The [board contract](../research/board/interface.md) describes business inputs. To inspect one low-level evidence group directly, run

~~~sh
.lake/build/bin/wse-evidence <<'JSON'
{"cutoff":"2026-12-12","decision":"approved","groups":[{"id":"policy","entity":"bank","site":"operations","period":"2027-02","scope":"A","records":[{"entity":"parent","site":"operations","period":"2027-02","scope":"A","recorded":"2026-12-11","state":"yes"}]}]}
JSON
~~~

The [wire boundary](BoardMain.lean) returns `wrong-entity`, state `unknown` and `executionAuthorized` false. Matching the entity in this synthetic record produces state `yes`. The vote still cannot execute the contract.

One group represents one replacement stream. Its current batch includes **all** records at the latest observation date visible through the inclusive cutoff. A mismatch, withdrawal or conflict prevents affirmative reliance. A mistaken same-day observation needs a later correction in this day-granularity model. The four binding strings must match exactly. Period identifies the requested business interval. A recorded date measures knowledge. A record in one group cannot supply another group's evidence.

## Frozen propositions and trust boundary

[Commit ef14cf9](https://github.com/andydrewie/world-standards-engine/commit/ef14cf9bdb5c38bc2deee73306e0b5a25713a773) fixed the [statements](Wse/BoardTargets.lean), model, wire and [hashes](board-proof-targets.sha256) before proof generation. Each [proof](Wse/BoardProofs.lean) refers to the functions in the compiled resolver. The statements concern every typed stream, including unsorted and empty streams.

| Declaration in Wse.BoardProofs | Meaning and assumptions |
| --- | --- |
| exactSupport | A group supplies yes exactly when its current batch is nonempty and every current record affirms the proposition for the same entity, site, period and scope. |
| withdrawalRemovesSupport | Any current withdrawal returns unknown, including a withdrawal dated the same day as a positive record. Earlier records cannot silently replace it. |
| opposingClaimsConflict | Current yes and no yield conflict when all current bindings match and there is no current withdrawal. |
| futureDoesNotRewriteHistory | Appending only observations strictly after a cutoff leaves the complete earlier finding, including its explanatory code, unchanged. This assumes unchanged request, recorded dates and mapping. |
| scopedPermission | A conditional choice never grants permission even with the authority flag set. The simulator has no authenticated grant input and no vote in it can authorize execution. |

The [checker](check_board.py) verifies hashes, uses Lean kernel replay through [Audit.lean](Audit.lean) and tests two closed negative controls. It rejects a changed proposition and a transitive unfinished dependency. Kernel replay on 12 December 2026 in Taiwan found only `Quot.sound` and `propext` on the first four proofs and no axioms on the fifth. An initial proof elaboration attempt failed on list simplification and unavailable helper names. Correcting the proof left all targets unchanged. A subsequent induction on future observations removed the standard choice dependency of a library lemma. All fifteen inherited proof declarations also passed.

Review the trusted repository and toolchain before using the checker. External Lean source needs independent sandboxing before elaboration. The statements assume truthful, correctly scoped inputs. Parser behaviour, legal interpretation, construction of the business keys, transformation of a native record into an observation, completeness of evidence, real signatures and display are outside the proofs. This is general verification of the resolver. No case has a separate proof of company compliance.
