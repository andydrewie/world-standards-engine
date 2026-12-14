"""Optional regeneration of the approved read. Sample locks are at 24 kHz."""
from pathlib import Path
from hashlib import sha256
import json
import subprocess
import sys
import wave

import numpy as np

ROOT = Path(__file__).resolve().parent
LOCK = json.loads((ROOT / "read.json").read_text())
MODELS = {
    "onnx/model.onnx": "94b973941b1852754f979be5d5e20be666d5c81d9bb886b88ae1dc85c9b895ca",
    "tokenizer.json": "5715a60b09d5e4b9074435d68c6ccd5675b9d48b220e109fdea3cda681e23d15",
    "voices/zf_019.bin": "ab5906846335ac1227c47fd04be8b7b10a47c3ee77729296cc4c0f3f8fe79073",
}


def record(models, directory):
    import onnxruntime as ort
    for name, digest in MODELS.items():
        if sha256((models / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Unexpected asset " + name)
    directory.mkdir()
    options = ort.SessionOptions()
    options.intra_op_num_threads = 3
    options.inter_op_num_threads = 1
    session = ort.InferenceSession(str(models / "onnx/model.onnx"), options,
                                   providers=["CPUExecutionProvider"])
    vocab = json.loads((models / "tokenizer.json").read_text())["model"]["vocab"]
    styles = np.fromfile(models / "voices/zf_019.bin", np.float32).reshape(-1, 256)
    for i, line in enumerate(LOCK):
        ids = [vocab[ch] for ch in line["phones"]]
        samples = session.run(None, {
            "input_ids": np.array([[0, *ids, 0]], np.int64),
            "style": styles[len(ids)][None, :],
            "speed": np.array([line["speed"]], np.float32),
        })[0].reshape(-1)
        start, end = line["trim"]
        with wave.open(str(directory / f"{i}.wav"), "wb") as out:
            out.setparams((1, 2, 24000, 0, "NONE", ""))
            out.writeframes((np.clip(samples[start:end], -1, 1) * 32767).astype("<i2").tobytes())


def assemble(directory, dest):
    from scipy.io import wavfile
    from scipy.signal import resample_poly
    cues = json.loads((ROOT / "cues.json").read_text())
    voice = np.zeros(2851200)
    previous = 0
    for i, line in enumerate(LOCK):
        rate, pcm = wavfile.read(directory / f"{i}.wav")
        lower, upper = line["trim"]
        a, b = cues[line["cue"]][:2]
        start = 2 * line["start"]
        stop = start + 2 * len(pcm)
        if (rate != 24000 or len(pcm) != upper-lower or start < previous or
                not round(a*48000) <= start < stop <= round(b*48000)):
            raise ValueError(f"Check the clock on take {i}")
        previous = stop
        x = resample_poly(pcm.astype(float)/32768, 2, 1)
        x = np.tanh(x*.26/np.mean(x*x)**.5)*.56
        ramp = np.linspace(0, 1, 300)
        x[:300] *= ramp
        x[-300:] *= ramp[::-1]
        voice[start:stop] = x
    subprocess.run(["ffmpeg", "-v", "error", "-n", "-f", "s16le", "-ar", "48000",
                    "-ac", "1", "-i", "-", "-compression_level", "8", dest],
                   input=(voice*32767).round().astype("<i2").tobytes(), check=True)


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] not in ("record", "assemble"):
        sys.exit("Use read_cmn.py record MODELS NEW_DIR or read_cmn.py assemble DIR OUTPUT.flac")
    {"record": record, "assemble": assemble}[sys.argv[1]](*map(Path, sys.argv[2:]))
