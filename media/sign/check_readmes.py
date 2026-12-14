"""Check the full-resolution film links and preserved animation receipts in both README languages without a browser or a decoder.

This reads the animation container. preview.py separately decodes every frame.
Run against a repository checkout, not the downloadable production archive.
"""
from pathlib import Path
from hashlib import sha256
import json
import re

from distribution import ENTRY, PIN, PORTRAIT
from stage_playback import theater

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
    require(sha256((ROOT / "dist.json").read_bytes()).hexdigest() ==
            "f1d961127b40fad86edb39b9c475c523271cf286f8f5d25b5b617ec543b8a516",
            "Review the new export hashes and verify the distribution before updating the README")
    player = theater()
    require("@@" not in player and PIN in player and PORTRAIT in player, "Incomplete player")
    require(sha256(player.encode()).hexdigest() == "4b7c6a4a7b4cce884172ae8b7d1f017b906c06ea0158677c27d93a8c52806215",
            "Verify and publish this version of the player before changing the link")
    links = re.findall(r"^\[\w+\]: (https://\S+\.mp4)$", (ROOT/"README.md").read_text(), re.M)
    require(sorted(links) == sorted(PIN + f for f in exports if f.endswith(".mp4")),
            "All ten film downloads must use the immutable distribution")
    for name, dub, suffix in (("README.md", "en", ""),
                              ("README.zh-Hant.md", "cmn-zh-Hant", "?lang=zh-Hant")):
        page = (REPO / name).read_text()
        before = page[:page.index("</picture>")]
        entry = ENTRY + suffix
        require("## " not in before and f'<a href="{entry}">\n  <picture>' in before
                and f"]({entry})" in before, f"Missing automatic orientation for {name}")
        require(f'<source media="{PORTRAIT}" srcset="media/before/posters/portrait.jpg">' in before
                and '<img width="100%" src="media/before/posters/landscape.jpg"' in before
                and '.webp' not in before, f"Missing full-resolution fallback in {name}")
        downloads = re.findall(r"\]\((https://[^)]+\.mp4)\)", page)
        require("<video" not in before and downloads ==
                [PIN + f"{shape}-{dub}.mp4" for shape in ("landscape", "portrait")],
                f"Unexpected movie links in {name}")
        for shape, pin in (("portrait", "d0785aa29a63c66e75d15f0a9bb0de9e9bed613f25db6a876e084c89dc831c5f"),
                           ("landscape", "d905c0b7fb1b4faac36900399f1da07fce2c2bc7cd13a5583f9e1bb509939d06")):
            require(sha256((ROOT.parent / "before/posters" / (shape + ".jpg")).read_bytes()).hexdigest() == pin,
                    f"Poster changed for {shape}")
        # The earlier animated edition is still independently reproducible.
        for shape in ("portrait", "landscape"):
            stem = shape + "-" + dub
            path = ROOT/"previews"/(stem+".webp")
            seen[path.name] = dict(sha256=timing(path, shape == "portrait"),
                                   source=stem+".mp4", sourceSha256=exports[stem+".mp4"])
    require(seen == expected, "Regenerate README cuts from this release's captioned sharing files")
    print("Both READMEs link the film with full-size posters. Preserved 59.400 s previews match their receipts.")


if __name__ == "__main__":
    main()
