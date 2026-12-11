# Moving from PR #1 to the change review

The successor starts at [the reviewed PR #1 head](https://github.com/andydrewie/world-standards-engine/tree/ca07e50cc08ae5bdad0f674e2845e5b61b7ff027). [PR #2](https://github.com/andydrewie/world-standards-engine/pull/2) targets its implementation branch so reviewers can isolate the changes. Merging either PR is a separate maintainer decision. Before retargeting, check that the destination includes the inherited implementation or explicitly review the combined diff.

**Existing users can keep their commands.** The generic explorer stays at `/` and the six issuer workflows at `/taiwan`. Both link to `/change`. Old scenario IDs, workbench presets, rule locks, journals, benchmarks and local data caches are unchanged. No database migration or transfer of private files is required. The [baseline review](research/inherited-review.md) records what was independently rechecked.

| Concern | Successor behavior |
| --- | --- |
| Setup | Rebuild with `lake build Wse wse-eval` for the new proof modules. The pinned version, evaluator definitions and wire format are retained. The CLI, Arelle and Playwright dependency versions are unchanged. |
| Integration | Use [the new CLI and HTTP request](RUNTIME.md#entry-points). Consumers of older endpoints need no change. A change request is a bounded scenario with a fixed action date. It has its own [output contract](../schemas/change-assessment-v1.json). |
| Discovery | Domain records retain all original IDs. Consumers of `workflowIds` must recognize `ECO-17` as a dedicated decision surface. It has independent controls and evidence dates, outside the six-preset-family workbench registry. [Generated inventory](../COVERAGE.md) |
| Export | Keep the full decision record with its XBRL companion. Decision IDs bind the input snapshot, including costs and evidence. Compare the execution hashes separately. Historical byte digests include local executable identity. Equivalent builds on different platforms can have different binary hashes. |
| Evidence | Continue to keep original issuer filings and licensed materials outside the repository. Synthetic trial evidence and issuer-publication metadata travel with this release. No new rights or credentials are presumed. |
| Verification | Run `scripts/verify` after the [verification setup](REPOSITORY_SETUP.md#processor-and-test-modes). The new benchmark, package recovery tests and bilingual browser checks run alongside the earlier suites. |

## Why preserve the core?

The old evaluator already distinguished missing facts, conflicting evidence, conditions, independent exclusions and mandatory blockers. Its input and output already supported eligibility before nominal-cost ranking. Independent reproduction and [additional properties over the executed definitions](../engine/Wse/ChangeTargets.lean) justified retaining it. A separate scenario bridge makes option-specific records and partial evidence explicit while reusing the processor, schema validation, native graph handling, journal and Lean process. Its [own dependency queue](../research/enterprise/queue.json) leaves the historical queue and [closure dispositions](../research/releases/taiwan-enterprise-closure-dependencies.json) intact.

The board view now leads with an action and shows a feasible alternative, dated evidence changes, removable assumptions and reasons to withhold approval. Both the API and the exported record expose the source and rule IDs behind the presentation. More jurisdictions, continuous intake from authorized systems and additional commercial objectives remain future work.
