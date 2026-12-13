# Decision review candidate

The [engineering checkpoint](https://github.com/andydrewie/world-standards-engine/commit/023b868237b553e25c4d6c88860e93b5d8ed14a1) adds the local editor and multi-tool replay. The branch adds the [report](report.html?raw=true), guide and regenerated landing pages. Nothing here reissues a prior decision or modifies a released proof target.

The [buyer extension](https://github.com/andydrewie/world-standards-engine/commit/760f681) adds an Apple supplier response, [six saved revisions](offer.json), [independently calculated controls](../../research/decision/apple/pricing-checks.json) and [public research](../../research/decision/network/README.md). The 375-combination check below covers the three original profiles only. The new path has separate buyer and browser tests, including a 300,000 kWh gap, replacement evidence, uncertainty, price changes and loss of the order. The first branch CI detected coverage drift at 7540bf0. The generator and published coverage were reconciled in ac9d623. The original checks remain enabled.

## Evidence and verification

- The [preparation guide](../../docs/DECISION.md) starts an editor for actual inputs. The [public experiment](../../research/decision/README.md) separates pre-event information from subsequent observations, assumptions and independent machine scoring.
- [Recorded observations and hashes](../../research/decision/results.json) cover all 12 historical responses, both mixed-release runs, the policy and the underlying packets. The [new receipt register](../../research/decision/acceptance-sources.json) separates historical and current controls. Sources for [design](../../research/board/incidents/rights.json) and [trial timing](../../research/replay/mailiao/sources.json) retain their existing locators.
- Versioned research policy **decision/1.0** selects requirements. The runtime executes the existing [Lean evidence](../../engine/Wse/BoardEvidence.lean) and [rule](../../engine/Wse/Semantics.lean) definitions via the 1.0.0 wire format. The Python adapter, date-to-edition mapping, coverage, source interpretation, JSON history, UI and economics are outside those proofs. Both binary hashes appear in CLI output. XBRL remains in the [reporting workflow](../../docs/SCOPE.md).
- [Browser tests](../../tests/scope/decision_ui.py) passed Chromium at 1440×960 and 390×844 in both languages. [Regression tests](../../tests/scope/test_decision.py) rerun the economics and ledger. An independent machine reviewer exercised all 375 combinations of yes, no, unknown, withdrawn and missing across three checks in three profiles. Only all-supported cases allowed handoff. Execution authority stayed false.
- During testing, a checksum mismatch and late-record warning gap were corrected. Saved histories now reject missing earlier records and mixed profiles. Thresholds above 100 percentage points or positive spending against zero conditional loss display an impossible break-even. A failed comparison of tuples and JSON lists in the six regression tests was corrected by representing receipt pairs as JSON arrays, with unchanged stored outcomes. The landing-page generator caught a fourth changed status in addition to the three tools that changed readiness.

The responses were collected in separate Codex sessions with no inherited conversation. Model-specific superiority was never a test condition. Machine review remains distinct from an observed company workflow. An accountable reviewer must verify the supplied attestations, editions and legal effect. No time or cost saving has been measured.

## Regeneration

After setup run the following in an activated environment. Use the final commit's [GitHub checks](https://github.com/andydrewie/world-standards-engine/actions) for repository-wide verification.

~~~sh
python -m research.decision.compare | diff -u research/decision/results.json -
python -m docs.media.decision.render --check
python -m research.decision.brief --check
python -m unittest tests.scope.test_decision
python -m tests.scope.decision_ui
python -m research.decision.offer --check
python -m docs.media.decision.buyer --check
python -m unittest tests.scope.test_buyer tests.scope.test_standards
python -m tests.scope.buyer_ui
~~~
