"""Measure the two settled rulers, the lift and both stamp impressions on decoded media."""
from pathlib import Path
import json
import subprocess as sp
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent


def ruler(movie, first):
    tall = movie.name.startswith("portrait")
    w, h = (1080, 1920) if tall else (1920, 1080)
    rw = round(w * (.91 if tall else (.635 if first else .365)))
    left = round((.13 if rw < 750 else .115) * rw)
    origin = (w-rw)//2 if tall or first else w-rw-round(.05*w)
    days = [origin + round(left+(rw-2*left)*i/10) for i in range(11)]
    axis = 1517 if tall else (879 if first else 77)
    offset, count = (492, 78) if first else (1194, 68)
    raw = sp.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-ss", str(offset/30), "-i", movie,
        "-filter_threads", "1", "-an", "-vf", f"crop={w}:42:0:{axis-21},extractplanes=y",
        "-frames:v", str(count), "-pix_fmt", "gray", "-f", "rawvideo", "-"
    ])
    # Avoid the wipe-on and fade. Sample all ten intervals clear of the ticks.
    im = np.frombuffer(raw, "uint8").reshape(count, 42, w)[24:-5].astype(float)
    rows = np.arange(-21, 21)
    for x0, x1 in zip(days, days[1:]):
        profile = np.median(im[:, :, x0+19:x1-18], axis=2)
        background = np.median(profile[:, [1, 2, 39, 40]], axis=1)
        bright = profile > ((profile[:, 21]+background)/2)[:, None]
        if not (bright == (np.abs(rows) <= 4)).all():
            raise ValueError(f"{movie} uneven ruler at x={x0} y={axis}")
    for i, x in enumerate(days):
        threshold = 96 if i in (0, 4) or (i == 10 and not first) else 67
        # Two of three pixels must belong to the mark. Averaging a lone white
        # diamond tip with two dark neighbours makes the centre codec-dependent.
        points = (im[:, :, x-1:x+2] > threshold).sum(axis=2) >= 2
        if not points.any(axis=1).all() or (points*rows).sum(axis=1).any():
            raise ValueError(f"{movie} off-axis marker {i}")
    return {"centerRow": axis, "strokePixels": 9, "steadyFrames": len(im)}


def travel(movie):
    # Track the top of the ivory WATER key on an 800x450 or 360x640 image.
    tall = movie.name.startswith("portrait")
    w, h = (360, 640) if tall else (800, 450)
    raw = sp.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-threads", "1", "-ss", "39.8", "-i", movie,
        "-filter_threads", "1", "-an", "-vf", f"scale={w}:{h},format=gray",
        "-frames:v", "30", "-f", "rawvideo", "-"
    ])
    im = np.frombuffer(raw, "uint8").reshape(30, h, w)
    top = int(h*(.25 if tall else .15))
    strip = im[:, top:int(h*.79), round(w*.26):round(w*.29)]
    visible = np.median(strip, axis=2) > 202
    # Ignore thin brass rails and glints. The key has a continuous ivory margin.
    visible = np.lib.stride_tricks.sliding_window_view(visible, 7, axis=1).all(axis=2)
    if not visible.any(axis=1).all():
        raise ValueError(f"{movie} lost top edge")
    y = visible.argmax(axis=1) + top
    peak, rest = int(y.argmin()), int(np.median(y[-10:]))
    if not (3 <= peak <= 7 and (np.diff(y[:peak+1]) <= 0).all()
            and rest-y[peak] >= w*.017 and y[0]-rest > w*.05
            and np.max(abs(y[16:]-rest)) <= 1 and y.max() == y[0]):
        raise ValueError(f"{movie} lift trajectory {y}")
    return {"sampleWidth": w, "startFrame": 1194, "topEdgePx": y.tolist(), "restPx": rest}


def seals(movie):
    sys.path.insert(0, str(ROOT/"sound"))
    from stamp import CONTACTS, rubber
    raw = sp.check_output(["ffmpeg", "-v", "error", "-i", movie, "-vn", "-ar", "48000",
                           "-ac", "1", "-f", "f32le", "-"])
    mono = np.frombuffer(raw, "<f4")
    measures = []
    for i, frame in enumerate(CONTACTS):
        cue = rubber(bool(i))[:4800]
        index = frame*1600
        win = mono[index:index+len(cue)]
        value = float(np.corrcoef(cue, win)[0, 1])
        if not .40 < value <= 1:
            raise ValueError(f"{movie} stamp at {frame} correlation {value}")
        measures.append(round(value, 4))
    return measures


def check(movie):
    return {"rulers": [ruler(movie, True), ruler(movie, False)],
            "lift": travel(movie), "sealCorrelations": seals(movie)}


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    movies = sorted(folder.glob("*.mp4"))
    if len(movies) != 10:
        raise ValueError("Expected all ten exports")
    print(json.dumps({p.name: check(p) for p in movies}, indent=2))
