# Decision brief verification

[Use the brief](../../docs/EXECUTIVE.md) · [Acceptance record](acceptance.md) · [Baseline](baseline.json) · [Current build](../../runs/chain/build.json) · [PR checks](https://github.com/andydrewie/world-standards-engine/pull/9/checks)

The [original assessment revision](https://github.com/andydrewie/world-standards-engine/tree/7df0f763f9b8ff44af5efb3443480068d7dfd903) predates the brief. A separate machine reader replayed the originals before interface work. The baseline file retains the nine phone and four lamp results from that readback. The [frozen contract](acceptance.md) also covers adverse findings, contradictions, later records, optional work, missing calculations and a shared prerequisite. An early input guard rejected the native conflict state in two tests. The guard now preserves conflict as a distinct unresolved state. Both regressions remain in the suite.

A second machine reader used only the command, guide and independent lamp inputs on [4ab4569](https://github.com/andydrewie/world-standards-engine/tree/4ab4569). Replay and append agreed. Two regression tests then failed on that revision. The text implied earlier delivery from a shorter transit estimate, suggested a new lot during a processor-only switch and left the remaining task count out of the executive text. The projection now labels modeled transit time, retains the original lot in its fallback and identifies the complete workload. The order, evidence, checks and original findings stay fixed. The second readback confirmed the corrections and identified a raw list of transport legs in the text summary. The bilingual text formatter now names the route and affected commitments. The agent JSON retains all route details.

| Checks | What to reproduce |
| --- | --- |
| 1–3 | [Order tests](../../tests/scope/test_executive.py) check the original digests, both scopes, coverage denominators, negative before unknown, task changes and historical results. The two 15/16 cases must produce different answers. |
| 4 | The independent [lamp transfer](../chain/transfer/README.md) keeps two air freight tasks and six processor tasks. [Proposal tests](../../tests/scope/test_decision_view.py) cover all four other profiles, money, duplicate locators, withdrawal and scope changes. |
| 5 | [Headless tests](../../tests/scope/test_brief_cli.py) compare the [export](../../runs/chain/brief.json) to replay and test malformed input, privacy and errors. Agent input must come from the original packet. The audit view can contain sensitive information. |
| 6 | [Browser tests](../../tests/scope/chain_ui.py) exercise the local and prepared versions in English and Traditional Chinese at 1440 and 390 pixels. They change records, follow the source, print the brief and compare exports. [Publication checks](../../tests/scope/public_brief.py) exercise previous routes, language choices, file inventory and negative controls under a project subpath. |

The opening [illustration generator](../../docs/media/executive/render.py) reads the evaluated cases. [The publishing command](../chain/publish.py) rebuilds the prepared page and representative brief, retaining the source and binary identities of the published fixtures for comparison. [Full verification](../../scripts/verify) also checks prior Lean proof pins and operational XBRL adapters. The MP filing check in CI uses the [retained receipt](../../runs/chain/README.md). No new formal property, issuer filing or assurance opinion is asserted here.

## Reproduce

Use the [setup instructions](../../docs/REPOSITORY_SETUP.md) and run these commands in the test environment. Browser checks use Playwright Chromium.

~~~sh
python -m unittest tests.scope.test_executive tests.scope.test_decision_view tests.scope.test_brief_cli
python -m docs.media.executive.render --check
python -m research.chain.publish --check
python -m tests.scope.chain_ui
scripts/verify
~~~

## Stage the website

Full verification builds a fresh set of prior readers and the new site in a temporary directory. To preserve a particular earlier release, use its verified, unpacked `public-site/1` directory including its manifest as the input. Use a clean checkout and new paths.

~~~sh
python -m operations.decision_site --site PRIOR_SITE --output NEW_SITE --zip candidate.zip
python -m tests.scope.public_brief --site NEW_SITE --zip candidate.zip
~~~

`site-manifest.json` records the candidate source commit, prior source commit and artifact, standalone reader digest and new file inventory. Keep the separately printed archive digest for review. A different prior build can yield a different inventory. The ZIP itself is the artifact for review. Building it does not publish it.

The checks establish software behavior with research examples. Executive comprehension, actual assignment of responsibility, commercial value, a complete set of applicable requirements and operational sign-off require independent evidence. The [source limits](../../docs/SOURCES.md) and [scope of the order](../../docs/CHAIN.md) remain in force.

## Pre-publication correction · supplier fallback

At [9f76136](https://github.com/andydrewie/world-standards-engine/tree/9f76136300ab5fa0df91ddb96f3c6aa139a77288), the change type could override the reason for a hold. A review of A2 with a subsequent adverse material-origin finding correctly returned No, but suggested keeping the adhesive in production. Relying on that suggestion could leave the material problem unaddressed. Discard that guidance and regenerate affected summaries from the full order. The original assessments, proofs and evidence remain available.

In the [regression suite](../../tests/scope/test_executive.py), append a 16 January 2027 negative finding to the written-consent branch for material origin, manufacturing inventory or the packaging calculation. Separately append an origin withdrawal to the refusal branch. Four assertions failed across these ten test methods on the old projection. For each single failure the fallback must address the affected commitment. For the double hold both outstanding issues must remain visible. No summary may approve production.

The corrected projection selects the fallback from the affected commitment and reserves the adhesive-specific alternative for a single consent gap. When several issues remain, it shows the most urgent triggers and points to the work list. Both languages and all four cases passed on replay. All nine phone and four lamp assessment digests matched the earlier baseline. The derived brief digest changes when its guidance changes.
