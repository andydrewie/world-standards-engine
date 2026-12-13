"""Decode ten films, verify their sidecars and test sound across the revision break.

Run python3 check.py DIST > decoded.json with NumPy, FFmpeg and ffprobe.
Each language uses its own clean picture. The two English-language burns
must also differ from one another. Check words and glyphs on screen separately.
"""

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    sys.dont_write_bytecode = True
if __package__:
    from . import verify
else:
    import verify


def continuity(path, media):
    """Measure 100 ms stereo RMS windows every 50 ms, including the old 12.3 s gap."""
    import numpy as np

    samples = subprocess.check_output(media.FF + ["-v", "error", "-i", path, "-map", "0:a:0",
                                      "-ss", "11", "-t", "2", "-f", "f32le", "-"])
    rate = media.RATE
    audio = np.frombuffer(samples, "<f4")
    verify.require(audio.size == 2 * rate * 2, f"{path.name} short or non-stereo interval")
    # Pair adjacent 50 ms blocks. Direct mean square avoids cancelling stereo phase.
    blocks = np.square(audio.reshape(40, -1), dtype=np.float64).mean(axis=1)
    windows = (blocks[:-1] + blocks[1:]) / 2
    index = int(windows.argmin())
    quietest = 11 + index / 20
    level = float(10 * np.log10(max(windows[index], 1e-18)))
    verify.require(verify.FLOOR_DB <= level <= 0,
                   f"{path.name} gap at {quietest:.2f}s ({level:.2f} dBFS over 100 ms)")
    return dict(start=11, end=13, windowMs=100, stepMs=50, windows=len(windows),
                minRmsDbFS=round(level, 3), quietestAt=quietest)


def speech(path, language, script, media):
    """Match each dialogue cue to its authored mono stem at the original sample offset.

    A second AAC hash alone could still be a different encode of the same language.
    This signal comparison checks stem placement, not pronunciation or translation.
    """
    import numpy as np

    def mono(source):
        raw = subprocess.check_output(media.FF + ["-v", "error", "-i", source, "-map", "0:a:0",
                                                  "-ac", "1", "-f", "f32le", "-"])
        return np.frombuffer(raw, "<f4")

    stem = verify.ROOT / (language + ".flac")
    voice, mix = mono(stem), mono(path)
    verify.require(len(voice) == media.N * media.RATE // media.FPS <= len(mix), f"{language} speech duration")
    scores = []
    for start, end, *_ in script:
        window = slice(round(start * media.RATE), round(end * media.RATE))
        x, y = voice[window], mix[window]
        norm = np.sqrt((x*x).sum() * (y*y).sum())
        score = float((x*y).sum() / norm) if norm > 0 else 0
        verify.require(score >= verify.SPEECH_FLOOR, f"{language} speech mismatch at {start}s ({score:.3f})")
        scores.append(round(score, 4))
    return dict(language=language, stemSha256=verify.digest(stem), cueCorrelations=scores)


def decode(dist, report):
    root = verify.ROOT
    spec = spec_from_file_location("before_checks", root.parent / "before/tests/media.py")
    media = module_from_spec(spec)
    spec.loader.exec_module(media)
    script = verify.cues()
    verify.check_labels(script)
    verify.check_story()
    report["cueSha256"] = verify.digest(root / "cues.json")
    verify.check_sidecars(dist, script)
    for name, column in verify.SUBS.items():
        report["checking"] = name
        report["files"][name] = media.captions(dist / name, script, column)
    report["checking"] = "sound/music.flac"
    music = root / report["checking"]
    report["music"] = media.file_info(music) | {"continuity": continuity(music, media)}
    for language, (dub, editions) in verify.EDITIONS.items():
        mix = None
        for shape, size in verify.SIZES.items():
            images = {}
            for variant in editions:
                name = report["checking"] = shape + dub + variant + ".mp4"
                path = dist / name
                meta = media.probe(path, size)
                mix = media.audio(path, mix)
                # The decoder verifies byte-identical AAC for each subsequent file in this group.
                if "continuity" not in mix:
                    mix["continuity"] = continuity(path, media)
                    mix["dialogue"] = speech(path, language, script, media)
                images[variant], stats = media.picture(path, size)
                row = report["files"][name] = media.file_info(path) | meta | mix | stats
                if variant:
                    row["burn"] = media.burn(images[""], images[variant], script)
                    if not dub and variant == "-zh-Hant":
                        row["vsEnglish"] = media.burn(images["-en"], images[variant], script)
            del images
    del report["checking"]
    verify.check_decoded(report)
    report["ok"] = True


if __name__ == "__main__":
    result = {"ok": False, "files": {}}
    try:
        if len(sys.argv) != 2:
            raise ValueError("Usage: python3 check.py DIST")
        decode(Path(sys.argv[1]), result)
    except Exception as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
    print(json.dumps(result, indent=2, allow_nan=False))
    sys.exit(0 if result["ok"] else 1)
