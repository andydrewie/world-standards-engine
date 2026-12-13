# Production credits and source terms

The models, animation, narrative, typography layouts, generative score and effects were made for this film. The English performance is synthetic. There is no stock footage, sampled commercial music, celebrity impression or private company record. The film depicts a fictional installation. No company participation or endorsement is implied. This record assigns no project-wide license.

* The outline of Taiwan’s main island comes from [Natural Earth](../terrain/README.md), public domain. The paper relief, sites, workers, routes and equipment are invented.
* The [claim ledger](../truth/README.md) identifies the reported fact and the rights boundaries of the issuer and taxonomy material. The package contains no original filing or proprietary standards.
* Noto Sans Regular and Bold and Noto Serif Bold are included unmodified with [OFL and Debian notices](../fonts/core-copyright.txt). The Chinese burns use Noto Sans CJK TC Bold from an external Debian collection. [CJK terms](../fonts/cjk-copyright.txt) · [Font checksums](../fonts/SHA256SUMS).
* The [music and effects](../sound/SCORE.md) are original synthesis. The three synchronized FLAC stems let editors remix without speech tools.

## Optional speech rebuild

The [92-word script](../edit/voice.json) accompanies original Traditional Chinese subtitles. [Read](../audio/read.py) used Kokoro-82M v1 preset `am_michael` via kokoro-onnx 0.4.9 and ONNX Runtime 1.32 on CPU. The [model card](https://huggingface.co/hexgrad/Kokoro-82M) lists Apache 2.0 for the weights. [Voice table](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md) · [ONNX release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0). No weights or voice pack are redistributed.

From the studio folder, supply the two model files in MODELS to `python audio/read.py MODELS /tmp/read` with the speech environment. Run `python3 audio/place.py /tmp/read /tmp/voice.wav` with the production SciPy environment to place the lines at the recorded samples. For a different voice, use `--retime` and check all cue boundaries again.

| Retrieved 2026-12-13 UTC | SHA-256 |
| --- | --- |
| Model card | `91dcabced89db6f109b8786642f50402d3ee87450e8189589b6f85520e7f4d78` |
| Voice list | `ec7e4941ad7e194af61e3455928528a9ff5360c7c505e412efab27d6a69ea106` |
| kokoro-v1.0.onnx | `7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5` |
| voices-v1.0.bin | `bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d` |
