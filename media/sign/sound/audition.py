"""Check the two pitched onsets after AAC encoding and mono fold-down."""
from pathlib import Path
import json
import subprocess
import sys
import numpy as np

RATE = 48000


def levels(movie):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", movie, "-vn",
                                   "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"])
    samples = np.frombuffer(raw, "<f4")
    result = []
    for start, pitch in ((14.25, 494), (14.41, 294)):
        i = round(start * RATE)
        window = samples[i:i+round(.105 * RATE)]
        bins = np.fft.rfft(window * np.hanning(len(window)), RATE)
        peak = np.abs(bins[pitch-20:pitch+20]).max() / len(window)
        result.append(round(20 * np.log10(max(peak, 1e-10)), 2))
    return result


def check(directory):
    cuts = json.loads((Path(__file__).parent/"pictures.json").read_text())
    rows = {}
    for name in cuts["videoSHA256"]:
        rows[name] = levels(directory/name)
        if min(rows[name]) < -34:
            raise ValueError(f"Missing rejection tone in {name}: {rows[name]}")
    if len(rows) != 10:
        raise ValueError("Expected ten cuts")
    return rows


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1])), indent=2))
