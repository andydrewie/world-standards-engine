# Taiwan enterprise verification evidence

This directory records the independent source checks, executable case scores, visual checks and correction history for the two additional workbench decisions. [Campaign contract](../../research/releases/taiwan-enterprise-campaign-v1.json) · [Project status](../../STATUS.md)

## Reproduce the accepted checks

Use the pinned Python dependencies and Lean build from the [runtime guide](../../docs/RUNTIME.md). The benchmark locks retain independent expected outcomes and severity classifications. The facility and assurance investigation directories hold their own additional fixtures and source records. The browser test runs the same evaluator via the workspace API.

```sh
python -m tests.benchmark.taiwan_enterprise_workspace
python -m tests.benchmark.taiwan_enterprise_workspace \
  --lock research/benchmark/taiwan-facility-commencement-v1.json
PYTHONPATH=. python cases/investigations/facilities-local-operations-tw-change-use/verify.py
PYTHONPATH=. python cases/investigations/assurance-ethics-tw-evidence-fit/verify.py
python -m tests.explorer.check_taiwan_workspace --screenshots /tmp/wse-browser
```

[Facility investigation](../../cases/investigations/facilities-local-operations-tw-change-use/README.md) · [Assurance investigation](../../cases/investigations/assurance-ethics-tw-evidence-fit/README.md) · [Independent source reviews](source-review.json) · [First workspace score](workspace-first-score.json) · [Final workspace score](workspace-final-score.json)

[Facility decision brief](umc-facility-consent-brief.md) · [Assurance decision brief · 繁體中文](tsmc-assurance-opinion-brief-zh-Hant.md) · [Desktop facility capture](taiwan-facility-workspace-desktop.png) · [Mobile assurance capture](taiwan-assurance-workspace-mobile-zh-Hant.png) · [README desktop render](readme-desktop.png) · [README mobile render](readme-mobile.png)

## Facility commencement correction

Independent machine review found that the May 2025 building-use regulation was published on May 13 and took effect on May 15. The existing facility package had used May 13 for both dates. It cleared the hypothetical 499 m² case on May 13 and 14 without reviewing the then-operative edition. Those determinations are preserved. The correction retains May 13 as the publication date and starts the package’s legal scope on May 15. Earlier dates now require review. The operative classification requirements of any older edition remain outside this investigation.

[Independent fixed expectations](../../research/benchmark/taiwan-facility-commencement-v1.json) · [Before correction](facility-commencement-before.json) · [After correction](facility-commencement-after.json) · [Incident impact and replay](facility-commencement-incident.json) · [Append-only journal archive](facility-commencement-journal.jsonl)

To rescore the earlier build, check out `395a184` in a separate worktree and build its Lean executable. From that worktree set `PYTHONPATH=.` and run the current checkout’s `tests/benchmark/taiwan_enterprise_workspace.py` by absolute path with the current checkout’s `--lock research/benchmark/taiwan-facility-commencement-v1.json` also resolved as an absolute path. The expected baseline exit is 1 with two false clearances. The commands above rescore the corrected build.

Use `python -m operations.taiwan_history --journal <journal-copy> inspect <assessment-hash>` to inspect an original or replay. Use the hashes in the incident record. The two revised decisions remain review-required, and the unaffected May 15 and assurance assessments remain active. The [review guide](../../operations/README.md) covers dependency-specific containment and replay.
