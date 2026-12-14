# A decision you can check

The [current repository overview](../../../README.md) leads with the engine, source editions, a reproducible NIST comparison and the command-line interface. The [film](../../../media/sign/README.md) illustrates the decision process. This study preserves the earlier historical landing page and its references. The later [Scope 1 artwork](../scope/render.py) follows a verification opinion through three assessments.

[English](../../../README.md) · [繁體中文](../../../README.zh-Hant.md) · [Play the case](https://andydrewie.github.io/world-standards-engine/replay/)

## The anchor is Lean U.S. Law

[Lean U.S. Law opens with a claim, results and a map of the corpus](https://github.com/lexifina/lean-us-law/blob/07d1dc154aefdea4e156a0fdb794ed8ac71d43cc/README.md#L1-L25). It then tells readers [how it knows and what the build checks](https://github.com/lexifina/lean-us-law/blob/07d1dc154aefdea4e156a0fdb794ed8ac71d43cc/README.md#L58-L107). Its [result schema](https://github.com/lexifina/lean-us-law/blob/07d1dc154aefdea4e156a0fdb794ed8ac71d43cc/results/SCHEMA.md#L7-L27) distinguishes a reading, a mechanical check and a kernel proof. A reader can challenge a particular finding.

In the historical design, a reader could pick one cell in the opening graphic and investigate three questions.

- **Why is the 5 August estimate supported?** The [model](../../../cases/replay/tsmc-recovery.json#L49-L71) needs July guidance and a disruption estimate. The [dated sources](../../../research/replay/continuity/README.md) supply both. The issuer described the interruption after the 19 July checkpoint.
- **Why is the 6 August promise still open?** The [new record](https://andydrewie.github.io/world-standards-engine/replay/tsmc-recovery-2018-08-06.json) revises the estimate. Inspect `claims.lots`, `claims.capacity` and `claims.terms`. Those three requirements come from the research exercise. An operator can challenge them individually.
- **What survives a later correction?** The [formal target](../../../engine/Wse/BoardTargets.lean#L34-L38) concerns later records and an earlier group finding. The [history test](../../../tests/replay/history.py#L23-L36) checks the full published packets by removing later records. Deciding whether to promise a delivery date remains a human responsibility.

## What other repositories did well

On 12 December 2026 UTC we sampled [GitHub Trending this week](https://github.com/trending?since=weekly) and [this month](https://github.com/trending?since=monthly), then selected four year-to-date examples from public star activity. Links below pin the READMEs reviewed. The first two windows show observed chart positions. The year-to-date entries show event counts. We selected contrasting presentation patterns. Popularity alone cannot tell us whether a reader understands a result.

| Sample | Observed pattern | WSE choice |
| --- | --- | --- |
| Week #1 · [Magnitude](https://github.com/magnitudedev/magnitude/blob/6e51686adb68a0a49558eb319a632ada9b15bf44/README.md#L1-L46) | Short task statement and an immediate way to start | Run the same case shown above the fold. |
| Week #4 · [LangBot](https://github.com/langbot-app/LangBot/blob/84da915f0600bc877efc433bbb5889ab82d9854c/README.md#L1-L62) | Language navigation and separate hosted and local paths | Offer a complete Traditional Chinese page. Explain where new inputs are accepted. |
| Week #5 · [OpenUI](https://github.com/thesysdev/openui/blob/d347e541969ff2757e9f699977e5177bbfa3eb97/README.md#L1-L50) | A clickable opening graphic leads readers into the project | Make the entire figure open the relevant exercise. |
| Month #5 · [Plannotator](https://github.com/backnotprop/plannotator/blob/c3821c8fb7ba64ba73f877eb79cbb9ceaf5a68a5/README.md#L1-L65) | Screens adjacent to the review task | Place each question next to its actual result. |
| Month #10 · [Skills](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/README.md#L1-L26) | Separates an implementation from the underlying standard | Attribute the three order checks to WSE’s model. |
| Month #18 · [Ladybird](https://github.com/LadybirdBrowser/ladybird/blob/6081cedba8756295f00b6ec50fbfeb5c01360cb0/README.md#L1-L47) | Explicit maturity warning and questions readers ask | State which conclusions require review. |
| Year · 73,969 · [OpenClaw](https://github.com/openclaw/openclaw/blob/4d14069905b0b171192b6d29cb9f3304b1c206f4/README.md#L1-L30) | Artwork adapts to the reader’s display | Use independent mobile layouts and self-contained color palettes. |
| Year · 42,232 · [Superpowers](https://github.com/obra/superpowers/blob/522986dabe61efd8bee711a6ffe30df679cf6195/README.md#L1-L56) | Explains a workflow before setup | Start at a decision, advance a day, inspect the difference. |
| Year · 15,956 · [autoresearch](https://github.com/karpathy/autoresearch/blob/228791fb499afffb54b46200aca536f79142f117/README.md#L1-L29) | A real result leads into a defined experiment | Generate the opening comparison from evaluator runs. |
| Year · 13,142 · [Paperclip](https://github.com/paperclipai/paperclip/blob/0a12c492d5fa00e160f1e1fcbaa04aa2791858b2/README.md#L1-L53) | Compact navigation and a short worked sequence | Keep three entry links and one primary decision. |

### Annual sample and limits

GitHub Trending offers daily, weekly and monthly windows. For the year we queried the [public GitHub event dataset](https://github.com/ClickHouse/github-explorer) in [ClickHouse](https://play.clickhouse.com/), through 11 December, the last complete UTC date. [WatchEvent](https://docs.github.com/en/rest/using-the-rest-api/github-event-types#watchevent) records a public star action. Five of 8,280 hours had no observed events in this sample and monthly volume varied sharply. Counts can include repeat actions, miss data and split renamed repositories. No claim of an official annual chart, net growth, adoption or a complete ranking follows.

~~~sql
SELECT repo_name, count() AS star_events
FROM github_events
WHERE event_type = 'WatchEvent'
  AND created_at >= toDateTime('2026-01-01 00:00:00', 'UTC')
  AND created_at < toDateTime('2026-12-12 00:00:00', 'UTC')
GROUP BY repo_name ORDER BY star_events DESC LIMIT 100
FORMAT JSON
~~~

To check coverage, count distinct UTC hours by month over the same filtered rows. The live charts and archive can change. These SHA-256 fingerprints identify the observed responses. We retain our notes and references here.

~~~text
weekly HTML   91b338a5f972b1a48ae0d28fd07698bc31fdd1e67806c0e4f2cc2550bd4efa6f
monthly HTML  57b8d7c0d76f652e1ec30bed17d56c247cb3ff5bfca28e062af6605266c8c9fd
annual JSON   0c7edfd63fa79f2e94c2a66743248ca694f81adc7ad356d6c4409539cd45fa6a
hours JSON    2ea1650703a6aed613c02e5e275f98e46d0b525ecdd97f645a282758ccbe7c4c
~~~

## Reproduce the artwork

After the [local build](../../../README.md#run-the-engine), run these commands from the repository root.

~~~sh
python -m docs.media.landing.render
python -m docs.media.landing.render --check
~~~

The [renderer](render.py) reads the Lean-backed alternatives at three cutoffs. It computes percentage changes from the public reader’s [pinned electricity inputs](../../../apps/replay/build.py#L20-L31). Both figures have narrow and wide versions in each language. [CI](../../../scripts/verify) checks the committed SVG bytes. Inspect the prose, alternative text and actual GitHub render when inputs change.

The [optional social preview](social.png) is an original 1280 × 640 PNG. Rebuild with `python -m docs.media.landing.share` after [installing Playwright and Chromium](../../REPOSITORY_SETUP.md#processor-and-test-modes). Fonts can differ by environment. GitHub uses a [separate repository setting](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview) for this asset.
