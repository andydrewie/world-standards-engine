"""Decode and audit the six Before You Say Yes MP4s and four sidecars.

Run /usr/bin/python3 tests/media.py DIST > report.json (NumPy, FFmpeg/ffprobe).
Caption deltas measure visibility and timing. Check text placement, glyphs and
the intentional closing hold by eye when reviewing the actual exports.
"""
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import subprocess as sp
import sys

import numpy as np


FPS, N, RATE = 30, 1782, 48000
SECONDS = N / FPS
SIZES = {"landscape": (1920, 1080), "portrait": (1080, 1920)}
LANGS = ("en", "zh-Hant")
VOICE = Path(__file__).resolve().parents[1] / "edit/voice.json"
FF = ["ffmpeg", "-hide_banner", "-nostdin", "-xerror", "-threads", "2", "-filter_threads", "1"]


def check(ok, why):
    if not ok:
        raise ValueError(why)


def file_info(path):
    with path.open("rb") as f:
        return {"sha256": hashlib.file_digest(f, "sha256").hexdigest(), "bytes": path.stat().st_size}


def captions(path, script, col):
    blocks = re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig").strip())
    vtt = path.suffix == ".vtt"
    if vtt:
        check(blocks.pop(0) == "WEBVTT", "VTT header")
    check(len(blocks) == len(script), "cue count")
    for i, (block, row) in enumerate(zip(blocks, script), 1):
        lines = block.splitlines()
        if not vtt or lines[0].isdigit():
            check(lines.pop(0) == str(i), f"cue {i} number")
        def stamp(t):
            ms = round(1000 * t)
            return f"00:00:{ms//1000:02d}" + ("." if vtt else ",") + f"{ms%1000:03d}"
        check(lines.pop(0) == f"{stamp(row[0])} --> {stamp(row[1])}", f"cue {i} clock")
        check("".join(" ".join(lines).split()) == "".join(row[col].split()), f"cue {i} text")
    return dict(file_info(path), cues=len(script))


def probe(path, size):
    d = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                                    "-show_packets", "-show_entries", "packet=stream_index,pts,duration",
                                    "-of", "json", path]))
    v, a = sorted(d["streams"], key=lambda s: s["codec_type"], reverse=True)
    check((v["width"], v["height"]) == size, "wrong dimensions")
    check((v["codec_name"], v["pix_fmt"]) == ("h264", "yuv420p"), "delivery codec")
    check(all(v.get(key) == "bt709" for key in ("color_space", "color_transfer", "color_primaries")), "BT.709 tags")
    check(v.get("sample_aspect_ratio", "1:1") == "1:1" and
          all(not row.get("rotation") for row in v.get("side_data_list", [])), "display geometry")
    check(v["r_frame_rate"] == v["avg_frame_rate"] == "30/1" and int(v["nb_frames"]) == N, "frame rate/count")
    check((a["codec_name"], int(a["sample_rate"]), a["channels"]) == ("aac", RATE, 2), "audio codec")
    check(all(float(x["start_time"]) == 0 and float(x["duration"]) == SECONDS
              for x in (v, a, d["format"])), "start or duration")
    for stream in (v, a):
        packets = sorted((p["pts"], p["duration"]) for p in d["packets"] if p["stream_index"] == stream["index"])
        tick = Fraction(stream["time_base"])
        if stream is v:
            step = 1 / (tick * FPS)
            check(packets == [(i * step, step) for i in range(N)], "missing or mistimed picture")
        else:
            # AAC packets may begin before 0 for encoder priming.
            check(packets[0][0] <= 0 and sum(packets[-1]) * tick == Fraction(N, FPS)
                  and all(t + n == u for (t, n), (u, _) in zip(packets, packets[1:])), "audio discontinuity")
    return dict(width=size[0], height=size[1], fps=FPS, seconds=SECONDS, video="H.264 yuv420p BT.709")


def audio(path, prior):
    cmd = FF + ["-v", "error", "-i", path, "-map", "0:a:0"]
    stream = sp.check_output(cmd + ["-c", "copy", "-f", "adts", "-"])
    sha = hashlib.sha256(stream).hexdigest()
    if prior:
        check(sha == prior["audioADTS"], "AAC payload differs from landscape master")
        return prior
    pcm = np.frombuffer(sp.check_output(cmd + ["-f", "f32le", "-"]), "<f4").reshape(-1, 2)
    samples = N * RATE // FPS
    check(samples <= len(pcm) < samples + 1024, "AAC sample count (including possible frame padding)")
    pcm = pcm[:samples]
    peak = float(np.abs(pcm).max())
    tail = float(np.abs(pcm[-RATE//50:]).max())
    check(peak < 1 and tail < .0032 and np.abs(pcm[-RATE:]).max() > .01, "clip, abrupt cut or silent final second")
    log = sp.run(FF + ["-nostats", "-i", path, "-vn", "-af", "loudnorm=print_format=json",
                       "-f", "null", "-"], check=True, text=True, stderr=sp.PIPE).stderr
    levels = json.loads(log[log.rindex("{"):log.rindex("}")+1])
    loud, tp = float(levels["input_i"]), float(levels["input_tp"])
    check(abs(loud + 16) <= 1 and tp <= -1, f"mix {loud} LUFS, {tp} dBTP")
    return dict(audio="stereo AAC 48000 Hz", audioADTS=sha, lufs=loud, truePeakDb=tp,
                samplePeak=peak, last20msPeak=tail)


def runs(mask):
    edges = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    return edges.reshape(-1, 2).tolist()


def picture(path, size):
    # Decode every full-size frame and retain a fifth-size luma proxy. No FPS
    # conversion or CFR duplication can repair a dropped frame during the test.
    w, h = (i // 5 for i in size)
    raw = sp.check_output(FF + ["-v", "error", "-i", path, "-an", "-vf",
                               f"extractplanes=y,scale={w}:{h}:flags=fast_bilinear",
                               "-fps_mode", "passthrough", "-threads:v", "1", "-f", "rawvideo", "-"])
    check(len(raw) == N*w*h, f"decoded {len(raw)/(w*h)} frames")
    y = np.frombuffer(raw, np.uint8).reshape(N, h, w)
    black = runs(np.count_nonzero(y > 25, axis=(1, 2)) < .002*w*h)
    check(not black, f"black frames {black}")
    # A stationary brand lockup is intentional after the final assembly.
    motion = np.array([np.abs(np.subtract(b, a, dtype=np.int16)).mean() for a, b in zip(y, y[1:])])
    frozen = [[a, b+1] for a, b in runs(motion < .035) if b-a >= FPS]
    check(all(a >= 55.8*FPS for a, _ in frozen), f"frozen frames {frozen}")
    longest = max([b-a+1 for a, b in runs(motion == 0)] + [1])
    return y, dict(frames=len(y), blackFrames=black, holdFrames=frozen, longestRepeatedFrameRun=longest)


def burn(clean, share, script):
    # Large luma changes in the lower third survive compression. Outside the
    # caption band the shared picture should match, allowing encoder noise.
    split = clean.shape[1] * 2 // 3
    delta = []
    for i, (a, b) in enumerate(zip(clean, share)):
        changed = np.abs(np.subtract(a, b, dtype=np.int16)) > 45
        check(changed[:split].mean() < .005, f"picture changed outside caption band at frame {i}")
        delta.append(np.count_nonzero(changed[split:]))
    delta = np.asarray(delta)
    expected = np.zeros(N, bool)
    for a, b, *_ in script:
        expected[round(a*FPS):round(b*FPS)] = True
    # Rounding to a video sample may move either edge one frame.
    boundaries = np.flatnonzero(np.diff(expected))
    inside = np.ones(N, bool)
    inside[boundaries] = inside[boundaries + 1] = False
    on = int(delta[inside & expected].min())
    off = int(delta[inside & ~expected].max())
    check(on >= 32 and off < on * .5,
          f"burn timing mismatch, min on {on}, max off {off}, frames "
          f"{runs(inside & (((delta < 32) & expected) | ((delta >= 32) & ~expected)))[:12]}")
    return dict(cues=len(script), minCaptionPixels=on, maxGapPixels=off)


def verify(dist, report):
    script = json.loads(VOICE.read_text(encoding="utf-8"))
    check(script and all(0 <= a < b <= SECONDS and en and zh for a, b, en, zh in script)
          and all(x[1] < y[0] for x, y in zip(script, script[1:])), "script cues")
    for col, tag in enumerate(LANGS, 2):
        for ext in ("vtt", "srt"):
            name = report["checking"] = f"{tag}.{ext}"
            report["files"][name] = captions(dist/name, script, col)
    mix = None
    for aspect, size in SIZES.items():
        for suffix in ("", "-en", "-zh-Hant"):
            name = report["checking"] = aspect + suffix + ".mp4"
            path = dist/name
            meta = probe(path, size)
            mix = audio(path, mix)
            y, stats = picture(path, size)
            row = report["files"][name] = file_info(path) | meta | mix | stats
            if not suffix:
                clean = y
            else:
                row["burn"] = burn(clean, y, script)
                if suffix == "-en":
                    english = y
                else:
                    # The two burn-ins must also differ from each other at each cue.
                    row["vsEnglish"] = burn(english, y, script)
        del clean, english, y
    del report["checking"]
    report["ok"] = True


if __name__ == "__main__":
    result = {"ok": False, "files": {}}
    try:
        verify(Path(sys.argv[1]), result)
    except Exception as e:
        result["error"] = f"{type(e).__name__}: {e}"
    print(json.dumps(result, indent=2, allow_nan=False))
    sys.exit(0 if result["ok"] else 1)
