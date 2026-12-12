# What stays in the earlier exercises

[Review baseline](https://github.com/andydrewie/world-standards-engine/tree/240cd51b70cf3981affcafab408d5216684d5550) · [Earlier public files](https://github.com/andydrewie/world-standards-engine/tree/65d1ba505aab447223157bf7621be2f8b6b67aa0) · [Preparation guide](PREPARE.md)

These exercises remain simulations. Their actor lists, decision rules, histories and proof statements have not expanded. The Scope 1 intake takes its own entity, request, sources and knowledge date. It does not turn a new issuer into a reviewed production configuration.

## Audit of the production exercise

| Finding | Disposition and evidence |
| --- | --- |
| A “blank” production proposal has an issuer and dates | Confirmed. [`template()`](../wse/meeting.py) empties the ledger and some inputs. `NEW-01` retains [the AP6 simulation](../cases/commitment/ramp.json), entity `22099131`, start 15 January 2027, board route and cost assumptions. The [three mandatory families](../wse/commitment_rules.py) share just this one entity in [`ACTORS`](../wse/board_rules.py). **Label and guidance corrected** in both languages. No change to actor eligibility. [`evidence()`](../wse/commitment.py) binds a reviewer attestation to a subject. A reference to a document cannot establish that funding, consent, safety or delegation is authentic. |
| Changing options can require the old option’s receipt | **Retained limitation.** At the end of [CELL-18](../cases/commitment/replay.py) the weekday choice loses support. Only `full` remains eligible. [`step`](../wse/followthrough.py) still rejects a new resolution while the previous condition lacks a receipt. The editor and guide warn about this. An accountable reviewer must determine which duties survive abandonment outside the exercise. Never enter a fictitious completion. [Executable reproducer](../tests/commitment/test_packet.py) covers this guard. |
| Contrary statements known on the same day | **Intended.** [BoardEvidence](../engine/Wse/BoardEvidence.lean) retains the latest visible batch. [C04](../tests/commitment/challenge.py) tests opposing customer answers. Arrival order cannot pick the winner. The separate [Scope 1 model](../wse/scope.py) records explicit corrections and retains earlier versions. Its semantics must be checked independently. |
| General monitoring after the start | **Outside this model.** CELL-18 starts 10 March 2027. The [same test](../tests/commitment/test_packet.py) exercises a cutoff of 11 March and expects the prospective guard. [First-lot closeout](../wse/followthrough.py) records delivery and spending only. It offers no general re-evaluation of operations. |

## Public readers and routes

* **Preparation fixed.** In a loopback copy of the earlier public files, serving `0.json` at `3.json` with HTTP 200 produced the withdrawal heading over the initial history. [Reader checks](../tests/commitment/check_ui.py) now require stage-specific bytes, test mismatched ZIP downloads, retain the last valid selection and retry. The public build omits the preparation editor.
* **Replay fixed.** Substituting a supported verdict for the 6 August 2018 TSMC commitment previously passed the ID, cutoff and no-execution checks. [Navigation and substitution tests](../tests/commitment/check_public.py) now require that version to be rejected and a clean reload to show “Needs review”. The test also substitutes an invalid UMC projection. The [53-file historical inventory](../runs/replay/site-sha256.json) stays intact. The new replay build checks 54 files including the new shared verification script. [History checks](../tests/replay/history.py) still re-evaluate all 38 cutoffs across six cases.
* **Index protection extended.** [The static helper](../apps/published.py) pins each public preparation and replay payload and the board and Taiwan 20 indexes to the corresponding HTML. The latter two indexes already identify the individual packet digests. The [Scope 1 build](../apps/scope/build.py) binds `review.json` to its HTML, and each review export to the manifest. Tests replace indexes and records with successful HTTP responses containing unexpected bytes. Corruption at the publishing origin that also replaces trusted HTML or code remains outside these checks. SHA-256 does not authenticate a publisher. Use HTTPS or loopback for browser verification.
* **Preparation routing fixed.** The local exercise now submits relative `step` and `report` requests. [Browser checks](../tests/commitment/check_ui.py) exercise the loopback service at `/` and `/prepare/`. Public pages use no evaluation endpoint. The combined build has a localized return link from each earlier reader. The former Taiwan 20 links such as `#2330-tool-review` resolve to `portfolio/` and the old indexed data URLs still work. The board, preparation and historical replay paths are unchanged.

## Reproduce the static checks

After the normal development setup, use empty destinations. `--portfolio` takes a trusted generated Taiwan 20 directory or the public `index.json` and `data/` from the earlier Pages commit above. The builder checks the 40 package IDs, dates, challenge list, notes, path and payload digests. It imports only these indexed public records. Use the generation step for a fresh evaluation.

~~~sh
work=$(mktemp -d)
python -m operations.portfolio_site --output "$work/tw20"
python -m operations.review_site --portfolio "$work/tw20" --output "$work/public"
python -m tests.commitment.check_public --site "$work/public"
python -m tests.commitment.check_ui --site "$work/public/prepare"
python -m tests.replay.history "$work/public/replay"
python -m unittest tests.commitment.test_packet tests.commitment.challenge.Expansion.test_C04_contradiction
~~~

The assembled `site-manifest.json` records the source checkout, the earlier interpretation revision, the SHA-256 of each other file and the digest of that file table. A matching archived portfolio index identifies its previous Pages revision. A changed regenerated index does not inherit that label. The source revision identifies the candidate used to build these files. A future deployment commit or URL needs a separate verification.

## 保留的演練與限制

舊有的投產演練仍限特定法人。範本只清空佐證與部分欄位，保留模擬公司、時程與核決條件。舊方案尚未履行的條件可能阻止改選，請交由負責人判斷哪些義務仍然有效，不可將放棄的工作登記為完成。同日相反陳述仍屬衝突。啟動日後只能記錄首批交貨及支出。公開頁面只提供預先計算的案例，檔案核對失敗請重新載入。檔案雜湊無法證明發布者身分或授權。
