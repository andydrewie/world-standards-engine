# Taiwan enterprise release closure

The six-workflow release remains on draft PR #1. This follow-up inspects the issuer-hosted UMC DNV verification statement, updates the evidence for WSE-027 and rechecks the existing release dependencies. It preserves the original campaign, scores, proof targets and transaction examples. [Original release](../../research/releases/taiwan-enterprise-campaign-v1-results.json) · [Status](../../STATUS.md) · [Closure dependency ledger](../../research/releases/taiwan-enterprise-closure-dependencies.json)

## UMC evidence and outcome

The prior investigation missed the direct PDF link in the official certificate index. Both opinion pages and Appendix A were retrieved by direct HTTPS and independently fingerprinted. For FY2025 the PDF reports 435,398 tCO₂e at reasonable assurance for direct Scope 1. The verification procedure cites ISO 14064-3:2019 and the inventory basis is GHG Protocol. Reuse is blocked for the existing ISO 14064-1:2018 request. The exact site-to-inventory crosswalk and permission for intended reliance remain unresolved. The public PDF refers to Appendices B and C without including them, and the private verification agreement was unavailable. [Independent source review](umc-source-review.json) · [Assurance package](../../cases/investigations/assurance-ethics-tw-evidence-fit/README.md)

The original 17-case integration lock and 24-case standalone matrix remain unchanged. The new integration lock revises the one expectation affected by the updated evidence and adds five checks. Its baseline scored 18/22, and the revised workbench scored 22/22. The append-only journal preserves the full original assessments, links four revised records to those originals and retains four unaffected controls. It records a scoped research replay with no operational issuance. [Original lock](../../research/benchmark/taiwan-enterprise-workspace-v1.json) · [Updated lock](../../research/benchmark/taiwan-enterprise-workspace-v2.json) · [Before](workspace-before.json) · [After](workspace-after.json) · [Replay](umc-assurance-replay.json) · [Journal](umc-assurance-journal.jsonl)

```sh
python -m tests.benchmark.taiwan_enterprise_workspace
PYTHONPATH=. python cases/investigations/assurance-ethics-tw-evidence-fit/verify.py
python -m wse --company umc --workflow assurance-evidence-fit --variant underlying \
  --language zh-Hant --brief /tmp/wse-umc-assurance.md
python -m tests.explorer.check_taiwan_workspace --screenshots /tmp/wse-closure-browser
```

Use the original `2e1dc25` worktree to reproduce the original locked results. The [replay driver](replay_umc_assurance.py) compares that clean checkout with the current one using the same pinned Lean executable. It checks the reproduced original against the published historical digest. From the current repository root, run the following commands after building Lean.

```sh
git worktree add --detach /tmp/wse-umc-prior 2e1dc25
PYTHONPATH=. python runs/2026-12-11-taiwan-enterprise-closure/replay_umc_assurance.py \
  --baseline /tmp/wse-umc-prior \
  --regression research/benchmark/taiwan-enterprise-workspace-v2.json \
  --independent runs/2026-12-11-taiwan-enterprise-closure/umc-source-review.json \
  --output /tmp/wse-umc-replayed
```

The current explorer and brief report the actual criteria and scope limitations. [English brief](umc-ghg-protocol-en.md) · [Traditional Chinese brief](umc-ghg-protocol-zh-Hant.md) · [Desktop capture](taiwan-umc-ghg-protocol-desktop.png)

## Publication boundary

Independent verification of the release concerns the scoped implementation and recorded evidence. Taiwan T4 still requires authoritative period-matched endorsement evidence. Qualified practitioner review, authenticated private records and source-use permissions remain separate dependencies. The maintainer decides when to mark PR #1 ready or merge it to default `main`, and whether to configure the committed social-preview image in repository settings. See the draft PR for the CI and GitHub-rendered README checks on the published head. [Draft PR #1](https://github.com/andydrewie/world-standards-engine/pull/1) · [Exact T4 evidence](../../cases/taiwan/law/edition-verification-requirements.json)
