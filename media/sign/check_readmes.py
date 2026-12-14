"""Check the inline film in both README languages without a browser or a decoder.

This reads the animation container. preview.py separately decodes every frame.
Run against a repository checkout, not the downloadable production archive.
"""
from pathlib import Path
from hashlib import sha256
import json

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def require(value, reason):
    if not value:
        raise ValueError(reason)


def timing(path, tall):
    data = path.read_bytes()
    integer = lambda i, n: int.from_bytes(data[i:i+n], "little")
    require(data[:4] == b"RIFF" and data[8:12] == b"WEBP" and integer(4, 4) + 8 == len(data),
            f"Invalid WebP {path}")
    i, size, durations = 12, None, []
    while i < len(data):
        tag, length = data[i:i+4], integer(i+4, 4)
        i += 8
        if tag == b"VP8X":
            size = (integer(i+4, 3)+1, integer(i+7, 3)+1)
        if tag == b"ANMF":
            durations.append(integer(i+12, 3))
        i += length + length % 2
    frames, period = (594, 100) if tall else (495, 120)
    require(i == len(data) and size == ((360, 640) if tall else (640, 360)), f"Framing {path}")
    # WebP coalesces identical title frames in the vertical share. At 56 s
    # the still end card holds for 3.1 s, then captions clear for 0.3 s.
    # Keep the exact frame clock through the pen stroke in both encodings.
    permitted = [[period] * frames]
    if tall:
        permitted.append([100] * 560 + [3100, 300])
    require(durations in permitted and sum(durations) == 59400, f"Timing {path}")
    return sha256(data).hexdigest()


def main():
    exports = json.loads((ROOT/"dist.json").read_bytes())
    expected = json.loads((ROOT/"previews.json").read_bytes())
    seen = {}
    for name, dub, query in (("README.md", "en", ""), ("README.zh-Hant.md", "cmn-zh-Hant", "?lang=zh-Hant")):
        page = (REPO/name).read_text()
        before = page[:page.index("</picture>")]
        require("## " not in before and 'href="https://andydrewie.github.io/world-standards-engine/before/'
                + query + '"' in before, f"Missing opening film {name}")
        require('(prefers-reduced-motion: reduce)' in before and
                'media/before/posters/landscape.jpg' in before and
                (ROOT.parent/'before/posters/landscape.jpg').is_file(), f"Missing poster {name}")
        media = '(max-width: 560px) and (orientation: portrait) and (pointer: coarse) and (hover: none)'
        require(f'<source media="{media}" srcset="media/sign/previews/portrait-{dub}.webp">' in before
                and f'<img width="100%" src="media/sign/previews/landscape-{dub}.webp"' in before,
                f"Keep landscape as the fallback and restrict portrait to upright touch devices in {name}")
        for shape in ("portrait", "landscape"):
            stem = shape + "-" + dub
            path = ROOT/"previews"/(stem+".webp")
            require(str(path.relative_to(REPO)) in before, f"Missing preview {name} {shape}")
            seen[path.name] = dict(sha256=timing(path, shape == "portrait"),
                                   source=stem+".mp4", sourceSha256=exports[stem+".mp4"])
    require(seen == expected, "Regenerate README cuts from this release's captioned sharing files")
    print("Both READMEs link the film and carry 59.400 s portrait and landscape previews")


if __name__ == "__main__":
    main()
