# Decision room · evidence of use

[Run it](../../docs/BOARD.md) · [Acceptance contract](../../research/board/contract.md) · [Research register](../../research/board/incidents/README.md) · [Manifest](manifest.json) · [Exact publication checks on PR #4](https://github.com/andydrewie/world-standards-engine/pull/4)

## What could a committee actually change?

The independent evaluator entered a proposed conversion of a Wistron production line. Its fastest plan exceeded the ordinary monthly limit by **two minutes**. Parallel teams retained a 19-day advantage over phasing until an objection to travel time undermined one roster. A later reconciliation restored that option. A conditional choice, dissent and follow-up survived withdrawal. The [new assessment](trial/latest-en.txt) returned to phasing with 26 other findings unchanged. [繁體中文摘要](trial/latest-zh.txt) · [Decision and conditions](trial/choice.json) · [Complete record](trial/latest.json) · [Independent trial](../../research/board/challenge/TRIAL.md)

This is a prospective exercise with synthetic inputs, including dates, costs, actors' statements and work plans. Every role is simulated. **No strict historical replay was possible** for the 17 selected historical records. The register documents the earlier signals and distinguishes later findings from the unavailable internal facts. The engine cannot detect concealed acquisition from a seemingly complete but dishonest submission. No credit is taken for avoided losses.

| Proposed commitment | Opportunity to intervene | Evidence and action tested |
| --- | --- | --- |
| Factory launch | Check real peak and cumulative limits before promising output. Reassign work or test the flexible regime. | [Act and rules](../../research/board/labor.md) · [Two transfers, 46 observations across four families](../../research/board/challenge/BASIS.md) |
| Retrofit outage | Withhold reliance on an unconfirmed date while retaining earlier options. | [MOENV inputs and timing](../../research/board/env.md) · [Two approvals, absence and conflict](../../tests/board/test_environment.py) |
| Bank outsourcing | Keep a direct provider or narrow the service. Recheck authority when scope, commitment or approver changes. | [FSC and approved internal policy route](../../research/board/banks.md) · [Mandate checks](../../tests/board/test_review.py) |
| OBU investment schedule | Confirm prior assent and approval for the exact limits. An internal publication cannot replace the regulator. | [Fixed treasury readings](../../research/board/treasury-challenges.json) · [33 outcomes and 132 findings](../../tests/board/test_treasury.py) |
| Process sublicense | Limit the transfer to a supported grant and recipient while investigating provenance. | [Rights analysis and detection limits](../../research/board/rights.md) · [Independent controls](../../research/board/challenge/lock.json) |

These answer narrow questions. A company activity anchors each [actor and model pair](../../tests/board/test_actors.py). The 20-company ledger, 14 such pairs, eight unique supported actors and five example proposals measure different things. The exercises do not establish readiness of an entire plant, institution or transaction.

## How the evaluation held up

[First score](first.json) · [Corrected run](score.json) · [Frozen expected outcomes](../../research/board/challenge/lock.json) · [Blind spots](../../research/board/challenge/probes.json)

| Question on selected challenges | Evidence-aware evaluation | Checklist |
| --- | ---: | ---: |
| Known problems missed | 0 / 15 | 0 / 15 |
| Unsupported passes among apparent passes | 0 / 11 | 13 / 24 |
| False holds among supported options | 0 / 11 | 0 / 11 |
| Unknown cases held | 20 / 20 | 7 / 20 |
| Correct binary screen | 46 / 46 | 33 / 46 |

The evaluator returned the intended disposition for all 26 determinate cases. It retained uncertainty for 20 of 46 and replayed 46 of 46 exactly. The benefit here comes from scope, version, conflicting evidence and withdrawal handling. The simpler screen catches the same explicit adverse examples. The sample was designed to challenge the product. It cannot estimate field performance. Separate probes remain outside that denominator. A 618-case timing grid checked 270 eligible, 270 blocked and 78 unresolved plans. It exercises one control. The separate treasury author read the sources and interface. None of these checks constitutes practitioner review.

## Failure and correction record

- Integration initially stopped on a plan-order mismatch. The evaluator sorts identifiers. The adapter now joins by ID and restores proposal order. Early CLI attempts also failed until the brief module landed. Both paths run in the browser and CLI checks.
- [Five unsupported passes](../../research/board/challenge/probes.json) outside the frozen 46 involved impossible aggregates, a receipt dated before filing and planned completion before launch. Preserve the inputs from `26770f0`. All five now require review. Later [additional probes](../../tests/board/test_money.py) and [history checks](../../tests/board/test_history.py) cover an impossible one-minute shift, a speed ranking based on completion before an essential milestone and nondeterministic ordering in four brief projections. Invalid duration affects preference separately from eligibility. Canonical brief replay is exact.
- [Five date labels](../../tests/board/test_environment.py) claimed an effective deadline without an applicable baseline. The release suppresses that date. The [source notes](../../research/board/rights.md) preserve the UMC printed-page correction. The [bank source discrepancy](../../research/board/banks.md) remains open for exact customer terms.
- [A task update failed](defects/task-update.png) with HTTP 422 because a named form control shadowed the form ID. The original page script SHA-256 was `147a181353ef7557fad76609ee0d455c2e000a69e1ac550c4ce866f41bbc736b`. The saved vote survived. Use the form attribute explicitly. Browser checks now require a successful task change and a refusal of premature approval. Construction-time missing styles, a test that toggled the same disclosure twice and browser download throttling were resolved before the full sweep. The test uses touch input for narrow screens and checks every stage.
- Independent review after `e6245de` found an unchanged ID bypassing major-change review, a stale delegation surviving a route or value change, and a mistyped withdrawal being ignored. The [regressions](../../tests/board/test_review.py) retain the original decision IDs and a separate false hold on a shift without overtime. A changed mandate now requires evidence, contradictory schedule claims require review, new records naming nonexistent plans fail intake and zero extension under the ordinary regime leaves consent outside the trigger. Retired records remain in history. All affected examples and independent packages were rebuilt.

## Reproduce from the repository root

Use the [environment instructions](../../docs/REPOSITORY_SETUP.md). These examples expect fresh output paths.

~~~sh
python -m wse.board --resume runs/board/trial/latest.json --brief /tmp/latest.txt
cmp /tmp/latest.txt runs/board/trial/latest-en.txt
python tests/board/independent.py --output /tmp/decision-score.json
WSE_ENV_FULL=1 python -m unittest discover -s tests/board -v
python -m apps.board.server --output /tmp/board-site
python -m operations.board_replay /tmp/board-site
python -m tests.board.check_ui --site /tmp/board-site
python -m tests.board.check_ui --hosted https://andydrewie.github.io/world-standards-engine/board/
scripts/verify
~~~

The independent [browser trial](../../research/board/challenge/TRIAL.md) includes the additional command for an empty proposal. [Reader receipts](reader.json) record all 25 stage hashes, changed dependencies and validated report digests. Platform binaries can change history receipts. Compare normalized semantics separately. The hosted reader preserves its measured binaries. [Source replay](source-replay.txt) used authorized local originals. CI verifies the public projections. For archive-level checks follow the lane instructions for `--archive`, `--registry` and the [filing cache](../../cases/tw20/filings/README.md). The offline score omits the list of reparsed factory file row numbers when the original is unavailable.

## Product checks and limits

We considered a company index, a process diagram and a proposal-first comparison. The index hid competing plans. A diagram emphasized sequence but obscured cost and timing. A compact proposal comparison keeps the decision and options together. A timeline shows exactly when assumptions change, with [source details](visuals/sources-en.png) one step away. [Desktop](visuals/board.png) · [Phone](visuals/withdraw-zh.png) · [Input](visuals/editor-zh-Hant.png) · [Refused approval](visuals/refused-en.png) · [Ledger](visuals/ledger-en.png)

Chromium exercises actual navigation, keyboard and touch, sampled text contrast, document width, responsive controls, earlier versions, tamper refusal and save/reopen across English and Traditional Chinese. Viewports simulate phones. Physical device and assistive-technology review remain valuable. Binary validation and interface testing cannot authenticate records or approve exceptions.

Before operational use obtain an accountable reviewer, dated law and source rights, confirmed actor and scope, authentic native records, signatory authority and separate controls for access, retention and follow-up. T4 is still [partial](../../cases/taiwan/law/edition-verification-requirements.json). No launch depends on treating that gap as closed. No purchase or licensing decision is implied.

**Next opportunity.** Verify actual recovery practice for material outsourced payment operations. Connect the bank's approved service scope to dated maintenance records and witnessed failover results across power, cooling, software capacity and downstream providers. The Cathay order helps identify what to inspect. An attested exercise plan alone cannot demonstrate that payments will continue.
