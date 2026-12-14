"""Historical audio-only recut for 1fa6b71. Use ../render.sh for current picture and sound."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys

BASE = "9de8a10b84917b11c632d5005617db8968f317aa"
ROOT = Path(__file__).resolve().parents[1]


def picture(movie):
    result = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", movie, "-map", "0:v:0", "-c:v", "copy",
        "-f", "hash", "-hash", "sha256", "-"
    ])
    return result.decode().strip().split("=")[1]


def recut(previous, mixes, out):
    prior = json.loads(subprocess.check_output(["git", "-C", ROOT, "show", BASE + ":media/sign/dist.json"]))
    hashes = {}
    out.mkdir(exist_ok=True)
    for name, digest in prior.items():
        source, target = previous/name, out/name
        if sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError("Expected the original partner-budget cut: " + name)
        if target.exists():
            raise ValueError("Use a fresh destination")
        if source.suffix != ".mp4":
            shutil.copyfile(source, target)
            continue
        voice = "cmn" if "-cmn" in name else "en"
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-n", "-i", source,
                        "-i", mixes/(voice+".wav"), "-map", "0:v:0", "-map", "1:a:0",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "224k", "-ar", "48000",
                        "-movflags", "+faststart", target], check=True)
        hashes[name] = picture(source)
        if hashes[name] != picture(target):
            raise ValueError("Picture changed: " + name)
    if len(hashes) != 10:
        raise ValueError("Expected ten unchanged pictures")
    print(json.dumps(dict(source=BASE, videoSHA256=hashes), indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("Pass previous export directory, new WAV directory and fresh destination")
    recut(*(Path(p).resolve() for p in sys.argv[1:]))
