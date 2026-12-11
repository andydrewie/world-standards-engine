# Presentation evidence

The [visitor README](../../README.md) shows an acquisition comparison, a live explorer capture, and the prior run’s mobile timing capture. The [status index](../../STATUS.md) identifies published verification builds.

| Asset | Provenance |
| --- | --- |
| [Banner and thumbnail](taiwan-enterprise-banner.webp) | Original ImageGen illustration of an abstract Taiwan silhouette and wafer, with locally composed text. 1440 × 448 WebP. |
| [Social preview](taiwan-enterprise-social.png) | The same illustration in a 1280 × 640 PNG with a different text layout. Repository metadata determines whether this asset is shown on shared links. |
| [Acquisition comparison](taiwan-acquisition-result.webp) | Derived from the two baseline `related-party-acquisition` CLI assessments. The records identify the `price` and `totalAssets` fields under `evidence.acquisition.inputs` and the `tw.acq.art15.shareholders` finding. The graphic divides each issuer’s public FY2025 separate-report total assets by ten and rounds the result to NT$0.001 billion. |
| [English explorer capture](taiwan-acquisition-explorer.png) | Chromium at 1440 × 900 on the local `/taiwan` route, UMC, related-party acquisition, public-evidence preset. Action and knowledge dates are both 11 December 2026. The response identified `umc-related-party-acquisition` with status `review-required`. |
| [Traditional Chinese explorer capture](../../runs/2026-12-11-taiwan-acquisition/taiwan-acquisition-timing-mobile-zh-Hant.png) | Retained 390 × 844 mobile screenshot of the acquisition timing variant from the earlier run. The acquisition browser checks identify the preset and screenshot step. |

To replay the desktop assessment, follow the [local Quickstart](../../README.md#run-the-engine), select UMC and **Related-party asset acquisition**, and keep **Public evidence only** and both captured dates. The local capture matched the CLI response’s evaluator binary SHA‑256 `d1eecad04c4a634a828fe03b951708c2ce07dd011d633df22251b4c4dd90766e` and input SHA‑256 `3074a54a9e62b77a13cdbe87035bcbed13021fca491ae34d3c23c298d943017e`. These digests identify the evaluated artifacts. [Issuer denominator evidence](../../cases/investigations/corporate-governance-tw-related-party/ISSUER_EVIDENCE.md) · [Reproduction and browser checks](../../tests/explorer/check_taiwan_acquisition.py)

## Source-to-result benchmark

Lean U.S. Law pairs each reported result with an official source locator, interpretive reasoning, and a reproducible derivation. Its result schema distinguishes a kernel proof, a mechanical check, and a reading. The World Standards Engine README adapts this sequence by linking the FSC provision, the scoped interpretation, the invoked rule and brief finding, and the replay and proof boundaries. This comparison concerns how the projects expose evidence and reasoning to a reader. [Lean U.S. Law README](https://github.com/lexifina/lean-us-law/blob/07d1dc154aefdea4e156a0fdb794ed8ac71d43cc/README.md) · [Lean U.S. Law result schema](https://github.com/lexifina/lean-us-law/blob/07d1dc154aefdea4e156a0fdb794ed8ac71d43cc/results/SCHEMA.md)

## Layout and Quickstart checks

Render `README.md` with `pandoc --from=gfm --to=html5 README.md`. Serve the HTML and repository-relative links over loopback, with the HTML at the repository root. In Chromium, open the Quickstart anchor and the mobile screenshot disclosure at 1440 × 900 and 390 × 844. For a GitHub-like reading area, cap the article at 1012 CSS pixels and let images scale to the content width. The checked layout kept document width equal to viewport width at both sizes. All four embedded images loaded. The mobile command block scrolls inside the page width.

The Quickstart was run with a fresh Python 3.12 environment, the pinned public requirements, and Lean 4.24.0. Both acquisition commands exported their briefs. UMC fact reuse reported `frozen-processor-run` with the company cache directed to a nonexistent path. The acquisition capture loaded the local evaluator with both additional workflows registered and showed the link to facility change of use. [Runtime setup](../RUNTIME.md) · [Exact-build and publication record](../../STATUS.md)
