# Presentation evidence

The [English](../../README.md) and [Traditional Chinese](../../README.zh-Hant.md) pages lead with the [film](../../media/sign/README.md#github-playback) and 26 decisions that link to the [standards guide](../standards/tasks.md). The illustrations answer different questions.

- [Where does WSE fit?](decision-flow/review-en.mmd) The engine checks a proposal and passes a brief to the decision maker. People retain authority.
- [What can be reused?](decision-flow/report-en.mmd) Three reviewers could ask different questions of a report shared by permission. This exchange is a proposal.
- [What should a successor remember?](decision-flow/history.mmd) The proposed [decision history](../DECISION-ROUTING.md#what-the-next-decision-should-remember) keeps earlier assumptions available for comparison with outcomes.
- [Whose requirements reach the factory?](decision-path/render.py) Goods and records travel downstream. Buyer terms can travel upstream by contract. The five stages are illustrative.
- [What does the model return?](decision-io/render.py) The generator checks three consent records against the evaluator. It also compares the selected JSON fields in both READMEs to the refusal brief.
- [Where else could a record matter?](chain/render.py) Eight stages trace materials, production, retail, use and recovery. The [interactive route](../../runs/chain/phone.html?raw=true) still uses editable stage labels.

## Check the phone and desktop diagrams

GitHub’s interactive viewer can cover labels on narrow screens. The [layout script](decision-flow/render.py) uses the labels and checks the edges of the English and Chinese Mermaid graphs before drawing separate phone and desktop layouts. The history loop has one [hand-authored layout](decision-flow/history.svg) for both widths. When editing it, update its Mermaid source too.

Each editable SVG has a corresponding `-print.svg` for GitHub. These copies store the lettering as vector outlines, so a device substituting a wider font cannot move or clip a label. They retain the accessible titles, descriptions and individual labels. The README also supplies alt text. After changing an illustration, rebuild its source with the corresponding generator, then export with Inkscape 1.4, Liberation and Noto CJK fonts. Inspect both sizes and languages before committing the [new hashes](readme-art.json). CI checks the paired files and measures every label in an offline Chromium page. It rejects overlaps, missing labels and less than 1.5% clearance to the edge.

~~~sh
python docs/media/decision-flow/render.py
python docs/media/decision-path/render.py
PYTHONPATH=. python docs/media/decision-io/render.py
python docs/media/readme_art.py
python docs/media/readme_art.py --check
python docs/media/check_bounds.py
~~~

The [earlier landing-page study](landing/README.md) preserves the historical figures.

## Earlier Taiwan 20 release

The previous release used [original Taiwan 20 artwork](tw20/README.md) and [captures from the hosted explorer](../../runs/tw20/visuals/). The Open Graph image is served by GitHub Pages. The repository's social preview is a separate setting.

## Earlier enterprise change review

The earlier README followed ECO-17. Its [timeline generator](../../runs/2026-12-12-change/timeline.py) reads the journal for the three UMC simulation snapshots. Each caption identifies the fixture event and each status, choice and cost comes from an assessment. The [browser checks](../../tests/explorer/check_change.py) capture live data, mobile plan comparison and the source trail. The original vector wafer and mark are inline in [the explorer](../../apps/explorer/change.html). The [prior Taiwan assets](https://github.com/andydrewie/world-standards-engine/tree/ca07e50cc08ae5bdad0f674e2845e5b61b7ff027/docs/media) remain here for historical reproduction. The [status index](../../STATUS.md) identifies published verification builds.

| Asset | Provenance |
| --- | --- |
| [Banner and thumbnail](taiwan-enterprise-banner.webp) | Original ImageGen illustration of an abstract Taiwan silhouette and wafer, with locally composed text. 1440 × 448 WebP. |
| [Social preview](taiwan-enterprise-social.png) | The same illustration in a 1280 × 640 PNG with a different text layout. Repository metadata determines whether this asset is shown on shared links. |
| [Acquisition comparison](taiwan-acquisition-result.webp) | Derived from the two baseline `related-party-acquisition` CLI assessments. The records identify the `price` and `totalAssets` fields under `evidence.acquisition.inputs` and the `tw.acq.art15.shareholders` finding. The graphic divides each issuer’s public FY2025 separate-report total assets by ten and rounds the result to NT$0.001 billion. |
| [English explorer capture](taiwan-acquisition-explorer.png) | Chromium at 1440 × 900 on the local `/taiwan` route, UMC, related-party acquisition, public-evidence preset. Action and knowledge dates are both 11 December 2026. The response identified `umc-related-party-acquisition` with status `review-required`. |
| [Traditional Chinese explorer capture](../../runs/2026-12-11-taiwan-acquisition/taiwan-acquisition-timing-mobile-zh-Hant.png) | Retained 390 × 844 mobile screenshot of the acquisition timing variant from the earlier run. The acquisition browser checks identify the preset and screenshot step. |

To replay the desktop assessment, follow the [local Quickstart](../REPOSITORY_SETUP.md#run-a-reviewed-checkout), select UMC and **Related-party asset acquisition**, and keep **Public evidence only** and both captured dates. The local capture matched the CLI response’s evaluator binary SHA‑256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e` and input SHA‑256 `3074a54a9e62b77a13cdbe87035bcbed13021fca491ae34d3c23c298d943017e`. These digests identify the evaluated artifacts. [Issuer denominator evidence](../../cases/investigations/corporate-governance-tw-related-party/ISSUER_EVIDENCE.md) · [Reproduction and browser checks](../../tests/explorer/check_taiwan_acquisition.py)

## Source-to-result benchmark

Lean U.S. Law pairs each reported result with an official source locator, interpretive reasoning, and a reproducible derivation. Its result schema distinguishes a kernel proof, a mechanical check, and a reading. The ECO-17 README used a different starting point. The reader first sees an action, the eligible route and the event that changes it. From there the reader can inspect the original Article 14, the shared-sheet interpretation, the actual expression, the alternative-specific evidence and the proof boundary. The source ID and finding ID connect the browser, brief, and machine record. Licensed text stays outside the repository. This comparison concerns how the projects expose evidence and reasoning to a reader. [Lean U.S. Law README](https://github.com/lexifina/lean-us-law/blob/07d1dc154aefdea4e156a0fdb794ed8ac71d43cc/README.md) · [Lean U.S. Law result schema](https://github.com/lexifina/lean-us-law/blob/07d1dc154aefdea4e156a0fdb794ed8ac71d43cc/results/SCHEMA.md)

## Prior Taiwan layout and Quickstart checks

Render `README.md` with `pandoc --from=gfm --to=html5 README.md`. Serve the HTML and repository-relative links over loopback, with the HTML at the repository root. In Chromium, open the Quickstart anchor and the mobile screenshot disclosure at 1440 × 900 and 390 × 844. For a GitHub-like reading area, cap the article at 1012 CSS pixels and let images scale to the content width. The checked layout kept document width equal to viewport width at both sizes. All four embedded images loaded. The mobile command block scrolls inside the page width.

The Quickstart was run with a fresh Python 3.12 environment, the pinned public requirements, and Lean 4.24.0. Both acquisition commands exported their briefs. UMC fact reuse reported `frozen-processor-run` with the company cache directed to a nonexistent path. The acquisition capture loaded the local evaluator with both additional workflows registered and showed the link to facility change of use. [Runtime setup](../RUNTIME.md) · [Exact-build and publication record](../../STATUS.md)
