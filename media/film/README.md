# One Change · 一項變更

[Watch the film](https://andydrewie.github.io/world-standards-engine/film/) · [直式繁體字幕](https://andydrewie.github.io/world-standards-engine/film/?lang=zh-Hant&aspect=portrait) · [Try the two replies](https://andydrewie.github.io/world-standards-engine/) · [Editable ZIP](https://andydrewie.github.io/world-standards-engine/film/source.zip)

A2 passes testing. The buyer’s written approval still names A1. A missing approval and a refusal both leave 15 of the 16 selected checks supported. Only one of those situations calls for the account lead to obtain evidence for an open question. A matching reply allows submission for human review. Production requires separate authority.

A2 通過測試，買方的書面同意卻只涵蓋 A1。缺少同意書與買方明確拒絕，同樣有 15 項具備佐證，處理方式卻不同。未確認時先沿用 A1，由客戶主管向買方取得 A2 的書面同意。若遭拒絕，暫緩變更。取得同意也只代表可送人工審查，投產仍須另行核准。

[The fictional order](https://github.com/andydrewie/world-standards-engine/blob/4bf05a06ff82df5204fcf3781b820f62c4074ca1/research/chain/scenarios.py) uses simulated January 2027 dates. The [product](https://github.com/andydrewie/world-standards-engine/pull/10) was captured on 13 December 2026. The island establishes context. The film does not trace an actual device or represent a buyer's participation. Lean checks specified modeled logic. Selected reporting workflows validate structured XBRL assertions. People establish applicability and the truth of the evidence.

## Files

| Edit | Clean MP4 | English captions in picture | 繁體字幕版 | Screen reference |
| --- | --- | --- | --- | --- |
| 1920 × 1080 | [Master](https://andydrewie.github.io/world-standards-engine/film/landscape.mp4) | [Share](https://andydrewie.github.io/world-standards-engine/film/landscape-en.mp4) | [橫式](https://andydrewie.github.io/world-standards-engine/film/landscape-zh-Hant.mp4) | [Shots](previews/landscape.jpg) · [360p](previews/landscape.mp4) |
| 1080 × 1920 | [Master](https://andydrewie.github.io/world-standards-engine/film/portrait.mp4) | [Share](https://andydrewie.github.io/world-standards-engine/film/portrait-en.mp4) | [直式](https://andydrewie.github.io/world-standards-engine/film/portrait-zh-Hant.mp4) | [Shots](previews/portrait.jpg) · [360p](previews/portrait.mp4) |

Both edits have English narration. Switchable tracks use [English WebVTT](captions/en.vtt) and [繁體中文 WebVTT](captions/zh-Hant.vtt). Editors can use [English SRT](captions/en.srt) and [繁體中文 SRT](captions/zh-Hant.srt). [Release inventory](https://andydrewie.github.io/world-standards-engine/film/release.json) identifies the code, product and download digests. Playback, masters and ZIP live on Pages. The repository carries editable sources, timing tests, screen captures, posters, stems and receipts.

## Recut

Start with the [direction and three alternative openings](edit/DIRECTION.md), [timed rough](previews/timing.mp4), [shot list](edit/plan.json) and [script](audio/lines.json). Each shot uses an ID, inclusive start frame, exclusive end frame, editorial name, claim IDs and branch. The [claim ledger](records/CLAIMS.md) identifies editorial explanations and actual product evidence. [Rights](records/RIGHTS.md) identify imported assets and the synthetic voice. [Render receipt](records/render.json) links cuts to sources and delivered files. The [file index](records/files.json) lists the ZIP contents except itself. Preserve the [verification notes](records/CHECKS.md) when comparing versions.

Use Linux with g++ and OpenMP, FFmpeg with libx264 and libass, ffprobe, Python 3, Pillow, NumPy and SciPy. Tested with GCC 14.2, FFmpeg 7.1.5, Pillow 11.1, NumPy 2.2.4 and SciPy 1.15.3. Install Debian fonts-noto-core and fonts-noto-cjk for caption burn-in. Check that `fc-match 'Noto Sans CJK TC:style=Bold'` selects NotoSansCJK-Bold.ttc. Use a new scratch directory with several GB free. Run from the extracted film directory or `media/film` on a working copy.

```sh
set -eu
work=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
(cd fonts && sha256sum -c SHA256SUMS)
python3 audio/captions.py --check
python3 audio/mix.py "$work"
bash edit/scenes.sh "$work/renders"
python3 edit/render.py "$work/renders" "$work/mix.wav" "$work/edits"
python3 edit/color.py "$work/edits" "$work/dist"
python3 edit/inspect_media.py "$work/dist" --check
python3 edit/posters.py "$work/renders"
```

Use the accepted, sample-aligned 48 kHz [narration, score and effects](audio/stems) to avoid a new performance. To change music see [Fold](audio/SCORE.md). To record a different synthetic read, see [narration sources](records/RIGHTS.md), run `python3 audio/voice.py /path/to/models "$work/read"` in an environment with kokoro-onnx, then `python3 audio/mix.py "$work" "$work/read"`. This replaces the aligned speech stem. Review pronunciation, translations and timing again. The rough and treatment scripts take 640×360 coast and box previews, with a third mix WAV argument for the rough. They are preproduction material.

[Terrain](coast/README.md) and [product](box/README.md) use CPU perspective renders with different cameras in each aspect. [The compositor](edit/design.py) takes real pixels from the approved captures. It also draws editorial labels, comparison cards and connective lines. Shot ranges refer to the delivered master with zero spare frames. For extra handles rerender the carton insert with `--handles 30` or extend an editorial hold in the shot code. No additional generated image service is needed. Use a separate copy for a recut. Inspection regenerates previews and measurements. Pixel values and codec digests may vary across toolchains. Re-index with `python3 edit/index.py` only after reviewing the changed assets. Keep working files outside the source directory.

## Reproduce product evidence and stage Pages

[Product source](https://github.com/andydrewie/world-standards-engine/commit/4bf05a06ff82df5204fcf3781b820f62c4074ca1) and [archived Pages](https://github.com/andydrewie/world-standards-engine/tree/7ee3b13d3198fbaa12d52d90bfa857444dea3728) identify the exact interface used here. Screenshots use public data only. To repeat acquisition, unpack that Pages tree, use the product checkout and its test environment, build `lake build Wse wse-eval wse-evidence`, and run the following from the product root. Choose an empty output directory.

```sh
PYTHONPATH=. python /path/to/film/edit/capture.py --site /path/to/product-pages --out /tmp/film-captures
```

The ZIP is self-contained for editing. The repository also has the player and staging tools. At the film source revision recorded in [release.json](https://andydrewie.github.io/world-standards-engine/film/release.json), run these commands from the repository root. Use the six verified MP4 distributions with their recorded digests and the unmodified product Pages tree. Serve locally on loopback only.

```sh
PYTHONPATH=. python media/tests/replay.py
python media/publish.py /path/to/product-pages /tmp/new-film-site /path/to/dist "$(git rev-parse HEAD)"
python -m http.server 8015 --bind 127.0.0.1 --directory /tmp/new-film-site
```

In a second terminal with Chromium and Playwright available, run `python media/tests/player.py --base http://127.0.0.1:8015/film/` and `python media/tests/playback.py http://127.0.0.1:8015/film/ /tmp/screening`. The staging script neither pushes nor changes access. The release manifest separates the film source, the product used for capture and the previous publication. The [project delivery log](https://github.com/andydrewie/world-standards-engine/blob/main/research/review-release/README.md) records the deployed revision.
