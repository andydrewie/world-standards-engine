# Independent replay review · 12 December 2026

[H01–H16](challenges.md) froze in `c5f8406`. The [executable checks](challenge.py) froze in `c92dc84`. The first full run passed **16/16** on the integration tree before `d58b6fb`. After adding current evidence references, **16/16** passed again on `d58b6fb`. No expectation, threshold, denominator or test changed between scores. These checks assess public reconstructions and invented stress cases. They cannot establish advance knowledge, prevented harm, practitioner approval or operational authorization.

## Pre-release failures and containment

Synthetic probes caught the following issues before scoring. The resulting live mappings, arithmetic or source joins were unsuitable for publication until corrected. No archived decision or earlier benchmark required migration. [Five separate reproductions](regressions.py) preserve those failures.

| Affected conclusion | Initial probe | Repair |
|---|---|---|
| All historical joins | The previous source pin list excluded the four incident files. Loading stopped on labor.json. | Pin all four under the new replay manifest. Preserve the previous list. Use the snapshot bound for undated environmental dispositions. |
| Option status | An option could supply its own status alongside an unresolved finding. | Restrict option input fields. Reject injected findings or status. |
| Missing evidence | A question called `use.approval` collided with the applicability flag of `approval` and appeared satisfied. | Reserve the generated namespace. Reject the colliding question. |
| Historical integrity | Editing a nested label in the input also changed the earlier output. | Copy the packet before evaluating. Check isolation for labels, questions and dated notes. |
| Electricity planning | A zero starting intensity yielded a relative cut of 1/6 for 1,000 → 1,200 MWh. | Withhold the undefined relative cut. Preserve known zero totals. |

The first supplemental run during repair passed **3/5**. The namespace collision still reproduced and the new pin file was absent. The first complete integration and `d58b6fb` each passed **5/5**. These checks are outside the fixed sixteen.

| SHA-256 identity | Digest |
|---|---|
| Initial supplemental run, retrospective.py | `4b00361e5929e11864f7d033e5cd47f8db07b4c7765ef9118a76fbdd9fbfe31e` |
| First full score, retrospective.py | `2ecbbed283790ea485ebf7c7cfe7fb6598739d2e172b9ac58a1b18f0244ab773` |
| Replay at d58b6fb, retrospective.py | `335c26271611345375624e396fa1c1abbec191499a797ca061f7a0687193b7ae` |
| Both full runs, research/replay/pins.json | `fa8bf5d474ad936b15b62c000c13aee4cf4edad7e67ff2791dbd15ff7f392fd0` |

## Recheck the release snapshot

After the repository setup and Lean build, run `python tests/replay/challenge.py` and `python tests/replay/regressions.py`. A further comparison at `d58b6fb` covered six cases, 36 observations and 28 distinct case/day pairs. Removing all future rows left every prior result unchanged. Every new row appeared on its assigned public day. This checks the date filter and the current evidence pointers. The source investigation determines the assigned dates, some of which are observation bounds or proxies.

```python
from datetime import date, timedelta
from wse.retrospective import cases, replay

counts = [0, 0, 0]
for case in cases().values():
    rows = case["records"]
    counts[0] += 1
    counts[1] += len(rows)
    for day in sorted({x["known"] for x in rows}):
        prev = (date.fromisoformat(day) - timedelta(days=1)).isoformat()
        prior = replay(case, prev)
        view = replay(case, day)
        assert prior == replay(dict(case, records=[r for r in rows if r["known"] < day]), prev)
        arrived = {r["id"] for r in view["visible"]} - {r["id"] for r in prior["visible"]}
        assert arrived == {r["id"] for r in rows if r["known"] == day}
        for key, claim in view["claims"].items():
            stream = [r for r in rows if r["key"] == key and r["known"] <= day]
            latest = max((r["known"] for r in stream), default=None)
            assert set(claim["currentIds"]) == {r["id"] for r in stream if r["known"] == latest}
        counts[2] += 1
print(counts)
```

The [17-incident register](../../research/board/incidents/README.md) represents later research. Use the displayed publication date for the disposition only. For CTBC the regulator's article and page update disagree. Four environmental entries lack publication dates. The integration uses the 12 December 2026 acquisition for these five. Keep payment and review status, a reversal with unknown date, issuer corroboration and modern group affiliations outside the earlier packet unless separately dated. US and Taiwan civil dates may differ by a day.

## Reassessment after locating the historical bank rule

The [July 2005 edition](../../research/replay/bank/sources.json) adds a dated requirement to the 2007 packet. That change supports requesting an approval check. Loading the revised schedule and retaining the prior one both still need evidence on 31 December 2007. The adverse FSC finding first enters on its 30 March 2012 publication date. The amended source manifest `25a0b15b7586dc57d1af50b3697b60dc3fa98c82fc279d26f467207c77d21294` passed the unchanged 16/16 and 5/5. The date comparison now passed for 37 observations and 29 case/day pairs across the same six cases.
