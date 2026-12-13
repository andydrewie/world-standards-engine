"""Cut the unobstructed roller and lift into the previous sign release.

Arguments: received films, current GATE + REOPEN negatives, fresh workspace,
optional stems. Use the original per-encode IDR boundaries for a lossless join.
"""
import hashlib
import json
from pathlib import Path
import sys
import subprocess
from tempfile import TemporaryDirectory

from alternate import LENGTH, splice
from polish import SIZES, segment, subtitles


def span_to_join(movie):
    """Locate the first safe join after the 249 GATE frames in the source."""
    rows = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_packets",
        "-show_entries", "packet=pts,flags", "-of", "json", movie
    ])
    frames = json.loads(rows)["packets"]
    for frame in (1194, 1195):
        if "K" in frames[frame]["flags"] and frames[frame]["pts"] == frame*512:
            return frame-945
    raise ValueError(f"No closed join at GATE exit in {movie}")


def build(prior, cache, work, stems):
    expected = json.loads(Path(__file__).with_name("with-shutters.json").read_bytes())["files"]
    dest = work / "release"
    dest.mkdir(exist_ok=True)
    subtitles(dest)
    for stem in stems:
        # The first REOPEN frame belongs to the preceding group in eight
        # encodes. The English landscape subtitle burns end one frame earlier.
        subs = ["-zh-Hant"] if stem.endswith("-cmn") else ["-en", "-zh-Hant"]
        span, = {span_to_join(prior/(stem+sub+".mp4")) for sub in subs}
        if span_to_join(prior/(stem+".mp4")) != 250:
            raise ValueError("Unexpected clean edit boundary")
        segment(work, cache, stem, "roller",
                edit=(945, 1195, [("GATE", 249), ("REOPEN", 1)]), caption_frames=span)
        for sub in [*subs, ""]:
            name = stem + sub + ".mp4"
            src, out = prior / name, dest / name
            if hashlib.sha256(src.read_bytes()).hexdigest() != expected[name]["sha256"]:
                raise ValueError("Unexpected source " + name)
            if out.exists():
                raise FileExistsError(out)
            size = span if sub else 250
            with TemporaryDirectory(dir=work) as tmp:
                splice(src, work/"roller"/name, out, Path(tmp), start=945, end=945+size)
            print(name, "identical sound and", LENGTH-size, "unchanged surrounding video packets", flush=True)


if __name__ == "__main__":
    folder, cameras, work = (Path(s).resolve() for s in sys.argv[1:4])
    work.mkdir(exist_ok=True)
    build(folder, cameras, work, sys.argv[4:] or SIZES)
