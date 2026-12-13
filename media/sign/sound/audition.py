"""Listen for the mismatch, acceptance and quieter repeat in the AAC mono fold-down."""
from pathlib import Path
import json
import subprocess
import sys

import numpy as np

RATE = 48000
# Keep the rejection check unchanged. In the answer, D and B sound an octave up.
CUES = {
    "mismatch": ((14.25, 494), (14.41, 294)),
    "acceptance": ((36.83, 587), (37.06, 988)),
    "deadline": ((46.83, 587), (47.06, 988)),
}


def levels(movie):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", movie, "-vn",
                                   "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"])
    samples = np.frombuffer(raw, "<f4")
    result = {}
    for cue, pair in CUES.items():
        result[cue] = []
        for start, pitch in pair:
            i = round(start * RATE)
            window = samples[i:i+round(.105 * RATE)]
            bins = np.fft.rfft(window * np.hanning(len(window)), RATE)
            peak = np.abs(bins[pitch-20:pitch+20]).max() / len(window)
            result[cue].append(round(20 * np.log10(max(peak, 1e-10)), 2))
    return result


def check(directory):
    rows = {}
    for name in sorted(json.loads((Path(__file__).parents[1]/"dist.json").read_text())):
        if not name.endswith(".mp4"):
            continue
        rows[name] = levels(directory/name)
        for cue, values in rows[name].items():
            if min(values) < -34:
                raise ValueError(f"Check {cue} tones in {name}: {values}")
    if len(rows) != 10:
        raise ValueError("Expected ten cuts")
    return rows


if __name__ == "__main__":
    print(json.dumps(check(Path(sys.argv[1])), indent=2))
