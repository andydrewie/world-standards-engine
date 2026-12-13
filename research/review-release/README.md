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

## One Change · published film

[Play landscape](https://andydrewie.github.io/world-standards-engine/film/?aspect=landscape) · [直式繁體字幕](https://andydrewie.github.io/world-standards-engine/film/?lang=zh-Hant&aspect=portrait) · [Masters and sharing copies](../../media/film/README.md#files) · [Editable ZIP](https://andydrewie.github.io/world-standards-engine/film/source.zip) · [Public checks and digests](publication.json)

In this fictional order, A2 passed testing but the buyer approved A1. The account lead needs the buyer's written consent for A2. Both open consent and refusal leave 15 of 16 selected checks supported. They have different implications. A matching reply supports submission for human review. No modeled result grants authority to start production.

[PR #11](https://github.com/andydrewie/world-standards-engine/pull/11) used [film source `379b04c`](https://github.com/andydrewie/world-standards-engine/tree/379b04c93fbe032edb8139b177cee1ca9afdca1f/media/film). The [merge](https://github.com/andydrewie/world-standards-engine/commit/1da9442ca002e898c44e8a716fe36e138de584bd) preserved tree `3f8dd3df7a84c68776c43cd0f5c804cedfb602b9`. Local `scripts/verify`, [branch](https://github.com/andydrewie/world-standards-engine/actions/runs/49101790726) and [PR](https://github.com/andydrewie/world-standards-engine/actions/runs/49101814773) passed before publication. [Main check](https://github.com/andydrewie/world-standards-engine/actions/runs/49103453724) · [Pages deployment](https://github.com/andydrewie/world-standards-engine/actions/runs/49103489670) · [Pages tree](https://github.com/andydrewie/world-standards-engine/tree/8aba8462e76c8ea4fa1e36453492ffbe2b9c83fd/film).

The [public inventory](https://andydrewie.github.io/world-standards-engine/site-manifest.json) identifies artifact `efd5729c46c2e6ae4451cc41a714e01083268936eb0a4b38ddbdbfc654491d95`. The 220 existing file paths remain. Only three reader entry pages gained a film link. The player points to the original product revision. The inventory and [distribution record](https://andydrewie.github.io/world-standards-engine/film/release.json) distinguish product, edit and publication. Later documentation and handoff cleanup do not change the film.

### What we checked on 13 December 2026

- All **245** deployed file and route checks matched on the first read, including the six MP4 files and the source archive. [Both GitHub introductions](../../README.md) retained the working example. Poster, link and first illustration loaded at desktop and mobile widths in English and Traditional Chinese.
- [Desktop player](player.jpg) and [phone-sized Traditional Chinese playback](phone.jpg) reached the end at 1× with all 21 cues. Chromium reported eight dropped display frames on desktop and zero in portrait. The [file checks](../../media/film/records/render.json) decoded 1,800 frames in each distribution. Both formats have stereo 48 kHz narration and score at −16.01 LUFS and −4.16 dBTP.
- Keyboard playback, format selection, caption controls, downloads, pinned sources, transcript and fallback after test-induced media and caption failures passed. The prepared decision brief and existing readers remained available in both languages.
- [Production checks](../../media/film/records/CHECKS.md) record the pronunciation pickup, subtitle clearance, color tags, low-motion inspection, cutoff and fiber clarification. The machine reviewers assessed the story and correspondence with four native evaluations. No human trial, practitioner acceptance or physical-device testing was inferred.
- Codex based on GPT-6 directed the work. Original C++ scenes, Python, Pillow, NumPy, SciPy, Kokoro-82M v1 `af_heart`, FFmpeg, Playwright and Chromium produced and checked the release. [Sources and permissions](../../media/film/records/RIGHTS.md) are retained with the edit.

### Final handoff

The delivery record and screenshots precede a separate single-path deletion of the temporary execution brief. Its [original revision](https://github.com/andydrewie/world-standards-engine/blob/7be10d02f908637b0ff36fcb06247900c2b01a45/CODEX_NEXT.md) remains available in history. No change to licensing, settings or real-world authority was made.
