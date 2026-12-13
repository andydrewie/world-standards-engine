# Rights and provenance

These credits cover the production assets and their sources. Project-wide reuse terms are outside this record. No project license was chosen.

| Material | Origin and handling |
| --- | --- |
| Coast | [Natural Earth, public domain](../coast/SOURCES.md). The accompanying WGS84 outline, extraction script, geographic extent and archive digest allow a geometry check. The scene uses invented relief. |
| Product | [Custom geometry and lighting](../box/README.md), with procedural grain, screen wallpaper, type on the sample cards, and material samples. No branded assets or endorsement. |
| Interface | [Public product](https://github.com/andydrewie/world-standards-engine/tree/4bf05a06ff82df5204fcf3781b820f62c4074ca1) in the owner-authorized film. The [receipt](../captures/receipt.json) gives the simulated records, crop coordinates, browser and pixel digests. No private uploads or actual customer records. |
| Typography | Three unmodified Noto typefaces distributed with [Debian copyright and SIL OFL terms](../fonts/core-copyright.txt). The Traditional Chinese sharing copies render Noto Sans CJK TC Bold, installed from Debian fonts-noto-cjk. The external collection is identified in [font checksums](../fonts/SHA256SUMS) and [CJK terms](../fonts/cjk-copyright.txt). |
| Music and sound | [Original synthesized score and effects](../audio/SCORE.md) composed for the film. The narration is synthetic American English, using the model's named preset below. No celebrity imitation, sampled third-party recording or stock score. |

## Narration source

The accepted narration waveform is included. No model file, voice pack, account or network access is needed to edit it. The exact 119 English words appear in [the timed script](../audio/lines.json). Traditional Chinese is a caption and transcript translation.

The optional [voice script](../audio/voice.py) used kokoro-onnx 0.4.9 on CPU, Kokoro-82M v1 and preset `af_heart`. [Model card](https://huggingface.co/hexgrad/Kokoro-82M) declares Apache 2.0 for the weights. See the [voice table](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md) and [ONNX files release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0). No weights or voice embeddings are redistributed. The release uses original narrative text.

| Retrieved 2026-12-13 UTC | SHA-256 |
| --- | --- |
| Model card | `91dcabced89db6f109b8786642f50402d3ee87450e8189589b6f85520e7f4d78` |
| Voice list | `ec7e4941ad7e194af61e3455928528a9ff5360c7c505e412efab27d6a69ea106` |
| kokoro-v1.0.onnx | `7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5` |
| voices-v1.0.bin | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` |
