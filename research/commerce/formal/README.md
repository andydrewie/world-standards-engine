# When must the proposal stop?

[繁體中文](#繁體中文) · [Acceptance test G8](../record/acceptance.md) · [Machine-readable replay](replay.json)

**An established block or conflict requires a hold.** Even a high expected gain, an earlier human review and a separate evidence gap cannot displace it. Human review is possible only for a current assessment with some support and no gap, conflict or block. Every route denies approval, authorization, execution and publication.

These are properties of **supplied findings**. Omitting a required check upstream can still change the answer. No proof here determines the law, authenticates records, establishes who owns a company or grants permission to act.

## Reproduce locally

Use the private checkout with Python 3.12 and Lean 4.24.0 available on the path. Run from the repository root. The driver builds only the commerce executable, proof module and their dependencies. It prints one JSON document on success. A failed build, comparison, rejection test or timeout stops the run.

~~~sh
python3.12 engine/check_commerce.py
~~~

Try two proposals and the reserve boundary directly after the check.

~~~sh
.lake/build/bin/wse-commerce r.0.9007199254740991.human-review.yub r.0.0.-.yo \
  m.15000000.8500000.3000000.3500000.1 m.15000000.8500000.3000000.3500001.1 \
  w.18.17.1.17.16.- w.17.17.1.17.18.- b.1.0.1.y.y
~~~

The seven lines are `hold-proposal/0000`, `human-review/0000`, `supported`, `block`, `expired`, `later` and `0`. In the first proposal, `yub` includes support, a gap and a block. The second has support and an out-of-scope finding. The four zeroes deny every permission. At $150,000 cash, $85,000 known costs and $30,000 protected reserve, $35,000 exactly fits and $35,000.01 fails this test. Recovery time and other conditions remain separate. The final line reopens an unchanged finding because its basis changed.

The [wire entry point](../../../engine/CommerceMain.lean) handles compact primitive arguments. It is an internal test interface. Use the application for validated proposals. Its [Python wrapper](../../../wse/commerce/kernel.py) passes ISO calendar dates as ordinal days.

## What the proofs establish

Commit `601de79533924adabebea7aead64fe299093038f` fixed the [model](../../../engine/Wse/Commerce.lean), [propositions](../../../engine/Wse/CommerceTargets.lean), wire entry point and toolchain before the [proofs](../../../engine/Wse/CommerceProofs.lean). The [manifest](../record/kernel.sha256) has SHA-256 `6296082a8e6a5eda04d53057de6316da4d49bccd36b29bc1eddb9dda0849567d`. Each theorem in `Wse.CommerceProofs` has the corresponding constant in `Wse.FrozenCommerce` as its exact type.

| Theorems | Consequence and assumptions |
| --- | --- |
| `mandatoryDominates`, `humanOnlyWhenComplete` | The hold and human-review conditions above apply to any finite list, including repeated findings. An empty list or only out-of-scope findings cannot reach human review. The caller supplies the history flag and decides what belongs on the list. |
| `adviceNeverExecutes`, `noInheritedAuthority` | All four permission bits are false. With history flag and findings fixed, varying gain or prior route leaves the entire advice unchanged. |
| `supportedExactly`, `adverseDisagreement` | Support requires a positive assertion and confirmation, independent pairing and no negative assertion or denial. A positive assertion plus a denial gives conflict. Independence, provenance, access, source roles and subject matching come from outside Lean. |
| `currentExactly`, `noExpiredPermission`, `noFutureKnowledge` | A current record must have been learned by the knowledge cutoff, have no withdrawal known by that cutoff and cover the effective day, inclusively. Those conditions suffice for this date test. An expired record cannot be current. A later observation is classified as later before other checks. |
| `reserveExactly`, `knownBreachSurvivesGaps`, `reserveMonotonic` | Support requires known cash covering known cost, floor and advance, plus complete cost inputs. A known shortfall blocks even with missing costs. Holding cash and floor fixed, adding nonnegative cost or advance preserves that block regardless of completeness. Inputs must share a unit and the known cost must be a lower bound. |
| `conflictingObligations` | The directive test reports conflict exactly when both required and forbidden are asserted. The caller must establish applicability, common action, authority, exceptions and priority. The model does not infer a contradiction in any actual law. |
| `changeReopens` | A scope change, basis change, loss of currency or unequal finding prevents the unchanged label. The caller must recompute, identify dependencies and compare the correct versions. An identical adverse finding can remain adverse. |

**Time limits.** The model compares natural day numbers. The withdrawal date is the day knowledge of withdrawal arrives. A withdrawal learned on the cutoff day excludes the record. A withdrawal learned later cannot exclude it at that earlier cutoff. The primitive has no time zone or intraday order. It does not validate calendar syntax, require an ordered interval, reconstruct missing events or prove the history of a transaction. The Python evidence layer selects records, handles corrections and determines whether a given interpretation or observation was usable.

## What was checked

The [driver](../../../engine/check_commerce.py) checks the manifest digest, ordered paths and individual hashes. It also pins the accepted proof and audit source. It rebuilds the native program from only the two frozen runtime files in a separate directory and requires byte equality with the executable used by the application. Four compiler modules must agree with clean copies built with `--trust=0`. Digests in the receipt describe this machine. A different platform may generate different bytes. The comparison is between two builds on the same machine.

The [auditor](../../../engine/CommerceAudit.lean) starts with Lean's `Init` at trust level zero. It reads declaration data and uses `Lean.Environment.replay` successively for the model, frozen propositions and proof module. It installs no candidate module initializers. It rejects extra public proofs, changed types, unexpected universes, unsafe or partial code, skipped declarations and axiom dependencies, including in unused private helpers. The receipt lists the model functions and other named proof dependencies found transitively, along with the actual axiom lists.

The recorded run replayed 149 model declarations, 14 targets and 24 proof-module declarations including helpers. **All 14 named theorems had empty transitive axiom lists.** Two use another named result. The expiry proof uses `currentExactly` and the reserve monotonicity proof uses `knownBreachSurvivesGaps`. The replay uses Lean's own kernel. No independent second kernel or separate comparator was used. No individual proposal is accompanied by a proof of its business conclusion.

Three source substitutions and eight compiled negative controls were rejected. The controls include a changed statement, an assumed conclusion, a missing theorem, an unfinished helper, a new axiom and an unused helper depending on propositional extensionality. Two also pass elaboration under counterfeit definitions. One turns the named goal into `True`. The other changes how a forbidden act is treated. Both fail kernel replay against the genuine declarations. Deliberate placeholders exist only in generated rejection controls.

### Runtime evidence

The [synthetic test cases](vectors.py) were specified before the first runtime comparison and pinned by digest. These are white-box tests of the six command families, independent of the separate assessment of whole proposals. The compiled executable and the interpreter each matched **8,228 of 8,228** expected rows, with identical output bytes. Each rejected **16 of 16** invalid batches with no partial answer, including an excess over the 2,048-command limit.

| Primitive | Rows | Coverage |
| --- | ---: | --- |
| Route | 6,525 | All 326 ordered selections without repeats from five findings, including empty, crossed with two history flags, two gains and five previous-route choices. Five more rows repeat findings, including a block at the end of a 512-item list. |
| Reconciliation | 32 | Every combination of five Boolean flags. Only one supplies support. |
| Directives | 4 | Every pair of Boolean flags. |
| Change label | 200 | Eight combinations of three flags and all 25 ordered pairs of findings. |
| Currency | 972 | Three adjacent days for each of five inputs, with four withdrawal choices. Includes overlapping failures and reversed intervals at the raw primitive boundary. |
| Reserve | 495 | 486 small-integer cases, seven monetary examples and two arithmetic cases above the application JSON range. |

The [adapter test](adapter.py) checked **2,321 of 2,321** overlapping rows on the same executable, using one ordering per nonempty finding subset and omitting outsize amounts. It also rejected nine injected faults including timeouts and unexpected permission bits. These observations do not verify the parser, compiler, operating system, higher-level adapters, registry, schema, evidence, translations or presentation. A valid-looking response from a compromised process can still be wrong.

Run the driver from a separately trusted revision with a trusted toolchain and host. A digest can detect substitution only relative to a trusted reference. The driver compiles fixed sources and generated controls in temporary directories. It is not an isolation service for arbitrary external Lean source or binary files. Keep the original result and investigate a failed check before relying on the affected claim. No valid result establishes legal sufficiency or completes practitioner review.

## 繁體中文

**只要有一項明確阻擋或衝突，就要暫停提案。** 即使預期獲利很高、以前曾送人工審查，或另有資料缺漏，結果仍相同。只有在本次評估至少有一項支持，且沒有缺漏、衝突或阻擋時，才可以送人工審查。所有結果都不核准、不授權、不執行、不發布。

在專案根目錄以 Python 3.12 和 Lean 4.24.0 執行 `python3.12 engine/check_commerce.py`，再對照[重播紀錄](replay.json)。14 項定理均通過 Lean 核心重檢，沒有公理相依。編譯版與直譯版各自符合 8,228 筆預期結果，也都拒絕 16 批無效輸入。這些數字計算的是底層指令，不能視為同等數量的交易審查。

有效日期包含起日和迄日。撤回訊息若在知悉截止日當天收到，該紀錄就不能繼續採用。日後才取得的訊息不會改寫當時的知悉狀態。上述現金範例中，35,000 美元剛好符合準備金條件，多一美分就不符合。復原時間、當事人身分、證據真實性、規則是否適用與實際決策權仍須分別確認。證明只涵蓋已送入模型的條件。
