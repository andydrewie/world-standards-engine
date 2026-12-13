"""Render Mandarin titles over the original camera negatives, then burn sharing copies."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / "before"
sys.path.insert(0, str(BASE / "edit"))
import conform
import share
from titles import overlay

english_words = share.words
CUES = json.loads((ROOT / "cues.json").read_text())
BREAKS = {4: "B 版，", 5: "標準、", 6: "降低了，", 10: "C 版。", 11: "佐證，",
          12: "期限。", 16: "先確認"}
SIZES = {"landscape-cmn": (1920, 1080), "portrait-cmn": (1080, 1920)}


def words(i, zh=True):
    if not zh:
        return english_words(i, False)
    return share.split(CUES[i][3], BREAKS.get(i))


def subtitles(output):
    output.mkdir(exist_ok=True)
    for ext, sep in (("srt", ","), ("vtt", ".")):
        def stamp(n):
            ms = round(n * 1000)
            return f"00:00:{ms//1000:02d}{sep}{ms%1000:03d}"
        parts = ["WEBVTT"] if ext == "vtt" else []
        parts += [f"{i+1}\n{stamp(a)} --> {stamp(b)}\n{words(i)}"
                  for i, (a, b, *_) in enumerate(CUES)]
        (output / ("cmn." + ext)).write_text("\n\n".join(parts) + "\n", encoding="utf-8")


def build(negative, mix, output):
    subtitles(output)
    # Reuse the original cut, colour pipeline, audio encoder and subtitle faces.
    conform.overlay = overlay
    share.lines, share.words, share.spec = CUES, words, SIZES
    for name, (w, h) in SIZES.items():
        conform.conform(negative, 1, mix, output / (name + ".mp4"), 1080, h > w)
        share.burn(output, name, "zh-Hant")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("Use film.py NEGATIVES MIX.wav OUTPUT_DIRECTORY")
    build(*map(Path, sys.argv[1:]))
