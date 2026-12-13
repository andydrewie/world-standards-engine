# 在你答應之前 · Before You Say Yes

**Archived production record.** [Watch the current film and get the new files](../sign/README.md) · [觀看最新版](https://andydrewie.github.io/world-standards-engine/before/?lang=zh-Hant)。

[國語橫式][lc] · [國語直式][pc] · [English](../before/README.md) · [製作檔 ZIP](https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/mandarin.zip)

**15 秒，看見合規缺口。** 客戶同意 B 版，提案卻是 C 版。預估成本上限調低，也補不了這份佐證。片中的 15 秒指觀眾在影片裡看見版本落差的時間。合規判斷仍取決於適用規定、合約內容與佐證。

**Spot the compliance gap in 15 seconds.** By 14.24 seconds the film labels the gap between the revisions. The fictional order needs consent for C. The 15 seconds describe where the viewer sees the gap in this film. Actual review time and the responsible person’s judgment depend on the case.

The new performance follows the [same four assessments](../before/truth/README.md). It retains the physical models, English lettering on props, public reporting fact, decision states, music and effects. Traditional Chinese headings and captions accompany synthetic Mandarin narration. A gap in the modeled buyer condition leaves consent unresolved. No finding of a legal violation follows.

| 59.400 秒 · 30 fps | 國語原聲 | 內嵌繁體字幕 |
| --- | --- | --- |
| 橫式 1920 × 1080 | [MP4][lc] | [MP4][ls] |
| 直式 1080 × 1920 | [MP4][pc] | [MP4][ps] |

[Traditional Chinese SRT](cmn.srt) · [VTT](cmn.vtt) · [Timed script](cues.json) · [Voice stem](voice.flac) · [Mix](levels.json) · [Media audit](decoded.json) · [Distribution hashes](dist.json)

## Rebuild

The [combined ZIP](https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/mandarin.zip) includes adjacent `before/` and `mandarin/` folders. From the latter, use the [original production dependencies](../before/README.md) and the [CJK fonts](fonts.sha256) in Debian fonts-noto-cjk. The script accepts a fresh working directory. To reuse original full-resolution camera negatives, supply their directory as an optional second argument.

```sh
sha256sum -c fonts.sha256
bash render.sh /tmp/wse-mandarin-cut
```

The retained narration is lossless 48 kHz mono. The original [mix code](../before/sound/mix.py) ducks the score against the new read. The 17 cues contain 18 takes, including separate takes for the first and second pair of operating concerns. [Sample positions](read.json) are at the speech model’s 24 kHz rate before upsampling. [Titles](titles.py) follow the original scene clock. [Export](film.py) uses the original conform and caption pipeline. Compare semantic, frame and timing results across rebuilds. Compression can vary across runs.

`python3 check_media.py OUTPUT` fully decodes the four releases, checks the two subtitle files, compares each captioned picture with its own master and requires one common audio stream different from the English stream. `python3 verify.py` checks the committed receipts, timing and player references in a repository checkout. Run `python3 playback.py SITE` with Playwright and H.264 Chromium against a staged site, or substitute `--public` for SITE after deployment. Verification is by machine. Physical phone testing and human audience testing remain unmeasured.

## Narration sources

The [model card](https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh) and [pinned ONNX conversion](https://huggingface.co/onnx-community/Kokoro-82M-v1.1-zh-ONNX/tree/6cc0f0d2ebe369a68b0df87c2b65c1af8c0ac3e3) identify the Apache 2.0 model. The voice is stock preset `zm_010`. No person was imitated. Misaki 0.9.4 proposed pronunciation strings, then the editor adjusted pronunciation, pacing and English terms. The locked phones preserve those choices without rerunning text conversion. Other [asset terms](../before/records/RIGHTS.md) continue to apply. No weights, embeddings or project-wide license are included.

Optional speech regeneration uses the three paths and checksums in [voice.py](voice.py) under MODELS from the pinned conversion. The recording environment used Python 3.12, NumPy 2.5.5 and ONNX Runtime 1.32.0 on CPU. Use the production SciPy environment for assembly.

```sh
python3.12 voice.py record MODELS /tmp/wse-reads
python3 voice.py assemble /tmp/wse-reads /tmp/new-voice.flac
```

[lc]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/landscape-cmn.mp4
[ls]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/landscape-cmn-zh-Hant.mp4
[pc]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/portrait-cmn.mp4
[ps]: https://raw.githubusercontent.com/andydrewie/world-standards-engine/4905f3f871513f091c53ccf5a96badf6bf586e03/before/portrait-cmn-zh-Hant.mp4
