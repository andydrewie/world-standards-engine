# Before You Say Yes · 在你答應之前

**Archived production record.** [Watch the current film and get the new files](../sign/README.md) · [觀看最新版](https://andydrewie.github.io/world-standards-engine/before/?lang=zh-Hant)。

[Watch in landscape][l] · [Portrait][p] · [繁體中文字幕][lz] · [Download editable sources and sound](https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/source.zip)

A pen hangs over an installation budget. The paper folds out into the world behind it. The price falls, but the buyer agreed to a different revision. Once the right consent arrives, evidence for a deadline extension disappears. Which question has to go back to the team?

一支筆停在裝機預算書上方。紙張展開，露出整條生產線。估價降低了，買方同意的卻是另一個版本。等到新版取得買方同意，回收水測試的展延佐證又遭撤回。哪些判斷需要重審，哪些仍有依據？

**LINE-07 is fictional.** A real public filing supplies one reported fact. Four reproducible assessments supply the changes to the modeled decision. The film imagines the physical world around this exercise. [Inspect the evidence, assumptions, Lean checks and XBRL mapping](truth/README.md). 本片為虛構的決策推演。公開申報資料僅提供一項財務事實，片中情節與企業實際決策無關。

| 59.400 s · 30 fps | Clean picture | English captions | 繁體中文字幕 | Poster |
| --- | --- | --- | --- | --- |
| 1920 × 1080 | [MP4][l] | [MP4][le] | [MP4][lz] | [JPG][lj] |
| 1080 × 1920 | [MP4][p] | [MP4][pe] | [MP4][pz] | [JPG][pj] |

All six have English audio. The clean masters retain story typography. [English VTT](captions/en.vtt) · [SRT](captions/en.srt) · [繁中 VTT](captions/zh-Hant.vtt) · [SRT](captions/zh-Hant.srt). The player offers both tracks and transcripts. The separate [One Change](https://andydrewie.github.io/world-standards-engine/film/) walks through buyer consent in the working product.

[The Mandarin edition](../mandarin/README.md) has its own performance, Traditional Chinese titles and captions. Select English in the player to hear the original with either subtitle track.

## Edit and reproduce

* [Direction and shot notes](edit/DIRECTION.md) · [Frame ranges](edit/cut.json) · [Final timed script](edit/voice.json) · [Recorded starts and ends at 48 kHz](audio/read-times.json)
* [Narration](sound/voice.flac) · [Score](sound/music.flac) · [Effects](sound/foley.flac) · [Music, cue design and mix](sound/SCORE.md)
* [Verification](records/CHECKS.md) · [Rights and credits](records/RIGHTS.md) · [Release manifest](https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/release.json)

From this folder or the extracted ZIP, run on Linux with Bash, GCC 14.2 (C++17 and OpenMP), FFmpeg/ffprobe 7.1.5 with libx264 and libass, fonts-noto-core and fonts-noto-cjk, Python 3.13.5, Pillow 11.1.0, NumPy 2.2.4 and SciPy 1.15.3. The production machine used four CPU threads. Allow several GB of working space. The film rebuild needs neither a GPU, a hosted model nor access to an issuer filing.

```sh
(cd fonts && sha256sum -c SHA256SUMS)
bash render.sh /tmp/line07-new-cut
```

Use a fresh destination. The script bakes the type and terrain, checks captions, mixes the retained stems, renders both cameras, composes titles, exports posters and sharing copies, then decodes the output. Find the twelve deliverables under `output/` and the inspection report in `decoded.json`. Encoded bytes can vary with hardware and libraries. [Checksums](records/dist.json) identify the released files.

For a quick look at one shot, run from this folder after the bakes. Local time starts at frame zero. The last three numeric arguments control portrait framing, alternate take and frame step.

```sh
python3 edit/atlas.py
python3 terrain/mesh.py terrain/island.bin
bash build.sh /tmp/line07-camera -DPOSTER
python3 look.py /tmp/line07-camera terrain 0 0 153 270 1 0 1 /tmp/fold.mp4
```

For an isolated change, use `python3 edit/rush.py CAMERA NEW_CACHE 1080 1 --both --shot GATE REOPEN`. The rush tool reuses existing clips by name. Replace the corresponding clips in a copy of the negative before conforming. The repository includes [proxies, contact sheets and editorial tests](https://github.com/andydrewie/world-standards-engine/tree/main/media/before/previews) separately from the source ZIP.

[l]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/landscape.mp4
[le]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/landscape-en.mp4
[lz]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/landscape-zh-Hant.mp4
[lj]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/landscape.jpg
[p]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/portrait.mp4
[pe]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/portrait-en.mp4
[pz]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/portrait-zh-Hant.mp4
[pj]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/portrait.jpg
