# Review a change · 變更審查

[Choose a review](https://andydrewie.github.io/world-standards-engine/reviews/) · [選擇審查](https://andydrewie.github.io/world-standards-engine/reviews/zh-Hant.html) · [Product manifest](https://andydrewie.github.io/world-standards-engine/site-manifest.json) · [Queue](queue.json)

**When origin evidence fails, hold the lot.** Retaining a processor cannot establish where the material came from. Reopen the original order to refresh earlier suggested actions. The underlying negative finding and the human approval boundary remain intact.

**來源佐證未通過時，應暫緩使用該批材料。** 沿用加工廠無法釐清材料來源。請重新開啟原訂單，更新建議措施。原判讀與人工核准權限維持不變。

## Changes and verification

The starting point was [7be10d0](https://github.com/andydrewie/world-standards-engine/commit/7be10d02f908637b0ff36fcb06247900c2b01a45). Only the temporary handoff had changed since [PR #9](https://github.com/andydrewie/world-standards-engine/pull/9). The new publication instruction supersedes the earlier candidate stops for the scoped product and film only. The [prior acceptance record](../executive/acceptance.md), assessment identities, permissions and proof targets remain in place.

| Area | Observed before correction | Action and retained evidence |
| --- | --- | --- |
| Material | Switching processors with a new adverse origin record gave an inappropriate fallback for the same lot. | [Native replay and impact](lot.json) and [tests](../../tests/scope/test_executive.py). The nine order histories reproduced. The source, combined and withdrawal examples need refreshed guidance. The adhesive example is unaffected. |
| Decision history | Removing or swapping intermediate quotes could preserve the last assessment and pass after recomputing the outer checksum. | [Native reproduction](../decision/history-before.json), [versioned format](../../docs/DECISION_HISTORY.md) and [regressions](../../tests/scope/test_decision_history.py). The legacy six revisions retain their identities. New histories check predecessor links. Retain an independent trusted copy to detect full replacement. |
| Private errors | A duplicate JSON member containing Chinese text reached the local error response. Some CLI errors exposed the key too. | [Recovery checks](privacy.txt) and [loopback tests](../../tests/scope/test_local_errors.py). Unknown messages use fixed recovery guidance. This evidence concerns local output only. |
| Intake and navigation | Users had to know historical paths. The current and proposed configurations could be hard to distinguish. | [Task index](../../apps/scope/chooser.py), [order entry](../../apps/scope/ui/chain-form.js), [intake checks](../../tests/scope/chain_ui.py) and [navigation checks](../../tests/scope/public_brief.py). Copy fills only blank fields. An initial duplicate target shared by the index and Open JSON was caught on loopback and fixed before release. |

Run `./scripts/review --decision` for the chooser. Without the flag, the same root still opens the Scope 1 workspace. `/index.html`, `/chain.html`, `/decision.html` and `/reviews/` work in both modes. For setup and verification use [the repository guide](../../docs/REPOSITORY_SETUP.md). Production, committee and historical interfaces remain separately scoped. The headless audit includes the history integrity mode when replaying a saved decision.

To rebuild the publication, use the [PR #8 Pages tree](https://github.com/andydrewie/world-standards-engine/tree/b2642aa107c0917ce0d1118e89803b9c0e4d0a9c) as the unpacked prior site and [the staged site commands](../executive/README.md#stage-the-website). The chooser is part of the version 3 inventory. CI regenerates the earlier readers, so that temporary inventory can differ. The MP filing check uses a retained receipt. No new Lean proposition, compliance claim or corporate trial follows.

### Local and independent readback

Both launch modes returned their documented pages on ephemeral ports. The [browser regression](../../tests/scope/public_brief.py) opens all four profile links and the supply and Scope 1 entries. English and Traditional Chinese order and decision suites passed at 1440 and 390 pixels. A separate machine reviewer tested omission, reordering and quote replacement, English and bilingual errors, and missing, conflicting and withdrawn material evidence. This was engineering review with synthetic records. The [product verification](../../scripts/verify) also runs the existing proof audits and XBRL checks.

## Repository metadata

GitHub returned HTTP 403, “Resource not accessible by integration,” for both the homepage update and topic replacement. Neither write was retried. A repository administrator can set the homepage to https://andydrewie.github.io/world-standards-engine/ and add `decision-support`, `supply-chain`, `formal-verification`, `lean4`, `xbrl`, `sustainability` and `evidence-based-decision-making`. This affects discovery only.

## Published review workflow

[PR #10](https://github.com/andydrewie/world-standards-engine/pull/10) captures product source `4bf05a06ff82df5204fcf3781b820f62c4074ca1` and [merge `69e2bdb`](https://github.com/andydrewie/world-standards-engine/commit/69e2bdb998c1305051966468261ff533000e0937). They share tree `63842e114350d9104a8df37ff8b9ad330fb659a0`. The [Pages commit](https://github.com/andydrewie/world-standards-engine/commit/7ee3b13d3198fbaa12d52d90bfa857444dea3728) preserved existing routes. [Branch](https://github.com/andydrewie/world-standards-engine/actions/runs/49098010766), [PR](https://github.com/andydrewie/world-standards-engine/actions/runs/49098033223), [main](https://github.com/andydrewie/world-standards-engine/actions/runs/49099589056) and [deployment](https://github.com/andydrewie/world-standards-engine/actions/runs/49099600935) checks succeeded.

The initial publication served all 227 expected file and route responses with matching hashes on 13 December 2026 UTC. Site identity `6e9cbc463bba06cc8aa8b0335ca453ff598629092d97b785740b3380a8edca2e`, staging ZIP SHA-256 `d1b8e07fe9cad0948e3717f17663286cb565b962f55af40600dd72b38d2404b6`. Both rendered GitHub introductions passed at 1280 and 390 pixels. Both public languages passed at 1440 and 390 pixels. The full local verification passed with the retained MP receipt. This is the capture baseline for [One Change](../../media/film/README.md).
