"""Rebuild the stereo mix of Before You Say Yes from three lossless stems."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy import ndimage

from studio import N, RATE, ZERO, level, rise, write


def audio(path, channels):
    """Accept lossless PCM16 WAV or FLAC. Reject any implicit format conversion."""
    fmt = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)
    ]))["streams"]
    if len(fmt) != 1 or not (
        fmt[0]["codec_name"] in ("flac", "pcm_s16le")
        and fmt[0]["sample_fmt"] == "s16"
        and fmt[0]["channels"] == channels
        and int(fmt[0]["sample_rate"]) == RATE
    ):
        raise ValueError(f"Expected one {RATE} Hz 16-bit {channels}-channel lossless stream in {path}")
    pcm = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(path),
        "-f", "s16le", "-"
    ])
    if len(pcm) != N*channels*2:
        raise ValueError(f"Expected {N} samples per channel in {path}")
    lufs, peak, lra = level(path)
    report = {
        "pcm_s16le_sha256": hashlib.sha256(pcm).hexdigest(),
        "channels": channels, "integrated_LUFS": lufs, "true_peak_dBTP": peak,
        "loudness_range_LU": lra
    }
    return np.frombuffer(pcm, "<i2").reshape(N, channels) / 32768, report


def dialogue(voice):
    """10 ms speech activity, 100 ms lead, 180 ms hold, soft transitions."""
    block = RATE // 100
    rms = np.sqrt(np.mean(voice.reshape(-1, block)**2, axis=1))
    active = rise(20*np.log10(rms+1e-8) + 44, 16)
    hold = ndimage.maximum_filter1d(active, size=29, origin=4, mode="nearest")
    shape = ndimage.gaussian_filter1d(hold, sigma=5.0, mode="nearest")
    return np.interp(ZERO, (np.arange(len(shape))+.5)/100, shape)[:, None]


def master(voice, music, foley, dest):
    # Dialogue sits in the centre. Preserve the score's wide image through rests.
    duck = dialogue(voice)
    x = voice + music*10**((1.85-3.15*duck)/20) + foley*10**((.95-1.15*duck)/20)
    # One static trim. Keep the uncompressed dynamics and headroom for AAC.
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as d:
        path = Path(d)/"measure.wav"
        write(path, x*.5)
        loud, peak, _ = level(path)
        gain = min(-16.0-loud, -2.0-peak)
        write(path, x*.5*10**(gain/20))
        measured, report = audio(path, 2)
        if report["true_peak_dBTP"] > -1.95:
            raise ValueError("Check the master true peak")
        if measured[round(12.3*RATE):round(12.785*RATE)].any():
            raise ValueError("Recheck the withheld beat after the machine cut")
        if measured[-1].any():
            raise ValueError("Recheck the sound tail")
        path.replace(dest)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("voice", "music", "foley", "mix", "levels"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.mix.suffix.lower() != ".wav" or args.levels.suffix.lower() != ".json":
        parser.error("Supply .wav and .json output paths")
    if len({p.resolve() for p in vars(args).values()}) != 5:
        parser.error("Supply five different paths")
    measures = {
        "rate_Hz": RATE, "frames_per_channel": N, "seconds": N/RATE,
        "intentional_silence_s": [12.3, 12.785],
        "meter": "FFmpeg loudnorm input, native channel counts"
    }
    voice, measures["voice"] = audio(args.voice, 1)
    music, measures["music"] = audio(args.music, 2)
    foley, measures["foley"] = audio(args.foley, 2)
    measures["mix"] = master(voice, music, foley, args.mix)
    args.levels.parent.mkdir(parents=True, exist_ok=True)
    args.levels.write_text(json.dumps(measures, indent=2)+"\n")
    print(args.mix, measures["mix"])


if __name__ == "__main__":
    main()
