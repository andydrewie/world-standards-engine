"""Run python3 check_media.py DIST > decoded.json with NumPy and FFmpeg.

Use each Mandarin master as the picture baseline for its own captioned cut.
Pixel differences check subtitle visibility and timing. Inspect the actual
lettering, spoken language, and translated scene labels during editorial review.
"""

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
BEFORE = ROOT.parent / "before"


def verify(dist, report):
    spec = spec_from_file_location("before_checks", BEFORE / "tests/media.py")
    media = module_from_spec(spec)
    spec.loader.exec_module(media)
    script = json.loads((ROOT / "cues.json").read_text(encoding="utf-8"))
    media.check(len(script) == 17 and
                all(0 <= start < end <= media.SECONDS and en.strip() and tc.strip()
                    for start, end, en, tc in script) and
                all(a[1] <= b[0] for a, b in zip(script, script[1:])), "Mandarin cue schedule")
    for name in ("cmn.vtt", "cmn.srt"):
        report["checking"] = name
        report["files"][name] = media.captions(dist / name, script, 3)

    original = json.loads((BEFORE / "records/decoded.json").read_text(encoding="utf-8"))
    mix = None
    for shape, size in media.SIZES.items():
        for suffix in ("", "-zh-Hant"):
            name = report["checking"] = f"{shape}-cmn{suffix}.mp4"
            path = dist / name
            meta = media.probe(path, size)
            mix = media.audio(path, mix)
            media.check(mix["audioADTS"] != original["files"]["landscape.mp4"]["audioADTS"],
                        "The original English AAC stream is still present")
            picture, stats = media.picture(path, size)
            row = report["files"][name] = media.file_info(path) | meta | mix | stats
            if suffix:
                row["burn"] = media.burn(clean, picture, script)
            else:
                clean = picture
        del clean, picture
    del report["checking"]
    report["ok"] = True


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    result = {"ok": False, "files": {}}
    try:
        if len(sys.argv) != 2:
            raise ValueError("Usage: python3 check_media.py DIST")
        verify(Path(sys.argv[1]), result)
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
    print(json.dumps(result, indent=2, allow_nan=False))
    sys.exit(0 if result["ok"] else 1)
