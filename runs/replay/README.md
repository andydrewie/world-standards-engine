# Decision replay · verification record

[Local build and resource observations](manifest.json) · [53 generated file digests](site-sha256.json) · [Operating notes](../../docs/REPLAY.md) · [Review history](../../tests/replay/review.md)

The application and all its mappings were integrated at `bb68b75`. The documentation and coverage projection follow it. The initial baseline run and the focused replay checks are separate observations. Consult the associated GitHub pull request for CI and deployment at the actual published revisions. The local manifest makes no inference about those external events.

| Check | Local result |
|---|---|
| [Frozen outcome set](../../tests/replay/challenges.md) | 16/16, including missing evidence, conflicts, withdrawal, timing, revocation, value and electricity cases |
| [Additional failures found in review](../../tests/replay/regressions.py) | 3/5 during development, 5/5 after repairs. Original suite intact. |
| [Distribution adapter](../../tests/replay/distributions.py) | 6/6. Rechecked the projection against the acquired 1,280-row response. Nine additional security rows explain five apparent differences along with TCC's capital source. |
| [XBRL](../../tests/replay/xbrl.py) | 5/5. Offline Arelle validated eight transformed parent facts. Separate tests rejected invalid concepts, units, period, substitutions and mapping drift. |
| [Paired reconstruction](../../research/replay/trial/) | 6/6 using a fictional order only. Earlier inputs, handoff receipt and subsequent observations are separate. |
| [Replay all dates](../../tests/replay/history.py) | Removing later observations preserved 38/38 records. Two local static builds were identical. The latest register and separate full-history pages are outside the cutoff packet. |
| [Browser](../../tests/replay/check_ui.py) | Both languages, 1440 px keyboard and 390 px touch. 320 px overflow checks. Choice, reveal, source, ledger, date filter, screen contrast, cost range, power scenario, JSON and XBRL checks. |

**Reader defect.** During independent inspection a choice on 5 August remained marked after rewinding past the choice. This affected rehearsal labels and print output only. Hide a choice whose date is later than the selected packet. The regression now moves back one date, checks that the mark is absent, then moves forward to restore it. The final debrief loads separately only at the last checkpoint. The reader is a rehearsal surface. The selectable dates and other screens can reveal later context. Use a separate custodian in a blinded test.

## Recheck

After [setup](../../docs/REPLAY.md#how-to-reproduce-a-cutoff) run the following in a fresh checkout. A preinstalled Chromium can be selected with `WSE_CHROMIUM_BIN`. For the entire repository including issued filings, use `scripts/verify` with the [original provisioning instructions](../../docs/REPOSITORY_SETUP.md#processor-and-test-modes).

~~~sh
python -m pip install playwright==1.62.0
python -m playwright install chromium
for experiment in challenge regressions distributions xbrl; do
  python "tests/replay/$experiment.py"
done
python -m unittest discover -s research/replay/trial -v
python -m apps.replay.build --output /tmp/replay-reader
python -m tests.replay.history /tmp/replay-reader
python -m tests.replay.check_ui --site /tmp/replay-reader --screenshots /tmp/replay-shots
~~~

Machine verification checks declared data and logic. The [existing Lean evidence definitions](../../engine/Wse/BoardEvidence.lean) and [proofs](../../engine/Wse/BoardProofs.lean) remain fixed. Entity and scope joins, availability choices, translations, price and grid scenarios, source authenticity and causal impact are outside those proofs. The evaluator's TW profile identifies these exercises. The US proceeding is a dated observation. No new legal determination or predictive model is claimed. No private inputs, code license, additional issuer rights or professional sign-off were supplied.

[Power comparison](visuals/power-1440.png) · [Mobile choice in Chinese](visuals/zh-390.png) · [Mobile cost assumptions](visuals/cost-390.png)
