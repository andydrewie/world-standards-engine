# Maintaining the WSE Visual Atlas · 維護圖解導覽

[Atlas](README.md) · [繁體中文](README.zh-Hant.md) · [Web reader](https://andydrewie.github.io/world-standards-engine/atlas/)

A diagram earns a place here when it explains a relationship a reader would otherwise have to reconstruct. Name the decision, the direction of the arrows and the limit of the conclusion. Keep the question legible without zooming. Include a text equivalent and an evidence link.

## What to change

The [catalog](../../apps/atlas/catalog.py) owns the stable fragment, order, claim, language pair and evidence for each entry on both surfaces. Keep published fragments working. Each entry has one editable Mermaid graph per language and two independently composed SVG layouts per language. The graph records the logic. The drawings also encode typography and space. Check both when a finding changes.

| Model | Source and reproduction |
| --- | --- |
| Who decides? · Four ambitions | [Drawing program](render.py) and adjacent Mermaid. The [founder's original loop](../JUDGMENT.md#four-ambitions) is preserved verbatim in [English](philosophy-en.mmd). Use `--editable DIR` for live type. |
| Same facts, different limits | [Mandate drawing](mandates.py) reads the [paired findings](../../research/treasury/mandates/). Rerun the comparison before revising the conclusion. |
| Future stack · Institutional memory | [Layout program](futures.py) and adjacent graphs. Preserve the [early sketch](../media/decision-flow/history.mmd) as history. |
| Earlier models | Keep the [original vector generators](../media/) in place. Decision flow and treasury have their own Mermaid sources there. [Companion graphs](sources/) recover the other nine models from their drawings and case records. Each entry links to its actual files. |

**Implemented** means the described behavior has a runnable path. **Experimental** marks a bounded comparison or illustrative reconstruction. **Research hypothesis** describes a possible institution, integration or learning process. A working illustration does not validate the hypothesis. Update a label only with evidence linked in the catalog.

## Rebuild and inspect

Use the [repository setup](../REPOSITORY_SETUP.md). Run these from the repository root. Omit `--check` to regenerate the affected drawings and indexes. Rebuilding outlined text requires Inkscape 1.4 and the documented fonts. The committed outlines can be checked without Inkscape.

~~~sh
python docs/atlas/render.py --check --bounds
python -m docs.atlas.mandates --check
python docs/atlas/futures.py --check
python -m apps.atlas.build --check
python -m tests.atlas.check_visual
~~~

For an offline render of each source, add `--mermaid /path/to/mermaid.min.js` to the browser check with a trusted local Mermaid distribution. The [website builder](../../operations/treasury_site.py) serves the same checked SVG bytes and embeds the Mermaid text. Inspect GitHub and Pages after publication. Check a narrow phone, a wide display, language switching, readable labels, a visible return path and the decision boundary. Do not substitute screenshots for vectors.

## After publishing

The [release checker](../../tests/atlas/check_release.py) compares each Atlas and treasury file to this checkout, then checks the actual URLs. Run `python -m tests.atlas.check_release` against a matching live release. Add `--film` to stream the four full README movies and verify their approved hashes. The check uses the ordinary public URLs so a stale cache surfaces as a failure. The [playback test](../../media/sign/verify_playback.py) exercises language and orientation changes.

At 390 CSS pixels GitHub gave the diagrams 324 pixels of content width. The browser test measures mobile SVG text after nested transforms at that width, including labels inside illustrations. Keep live type at least 12.5 pixels there and check for overlaps. The outlined diagrams also have their own lettering checks.

## 繁體中文

每張圖先提出一個問題，清楚標出箭頭方向、判斷依據及結論的界線。請保留既有網址片段。[共用目錄](../../apps/atlas/catalog.py)決定兩種語言的標題、順序、摘要、證據連結與分類。Mermaid 保存邏輯，橫式與直式 SVG 各自排版。修改結論時，請一併核對兩種語言的圖文與原始案例。

**已實作**表示可執行該項查核。**實驗模型**限於指定條件下的比較或重建。**研究假說**仍待驗證。圖示本身不能證明機構會採用或能節省工時。變更分類前，請在目錄附上可核對的依據。

依上方指令重建與檢查。發布後在 GitHub 和網站各用手機與桌面寬度核對文字、圖例、語言切換與權責界線。請保留[四個面向的原始圖](philosophy-en.mmd)及[早期組織記憶草圖](../media/decision-flow/history.mmd)。
