"""Verify the immutable media branch or deployed Pages MP4s against the approved export bytes."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
REV = "2f3acec92609f35d71dc8c80beb7361215cf70f0"
ROOT = "https://andydrewie.github.io/world-standards-engine/"
PIN = f"https://raw.githubusercontent.com/andydrewie/world-standards-engine/{REV}/before/"
EXPORTS = json.loads((HERE/"dist.json").read_bytes())
ENTRY = ROOT + "before/twin-pinions.html"
PORTRAIT = "(max-width: 560px) and (orientation: portrait) and (pointer: coarse) and (hover: none)"


def verify(url, expected):
    with urlopen(url, timeout=110) as response:
        h = sha256()
        size = 0
        for block in iter(lambda: response.read(1024*1024), b""):
            size += len(block)
            h.update(block)
    if not size or h.hexdigest() != expected:
        raise ValueError(f"Wrong release at {url} ({size} bytes, {h.hexdigest()})")
    print(f"Verified {url.split('/')[-1]} {size} {expected}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", action="store_true", help="Audit the unversioned legacy URLs separately.")
    args = parser.parse_args()
    base = ROOT + "before/" if args.pages else PIN
    with ThreadPoolExecutor(max_workers=2) as workers:
        jobs = [workers.submit(verify, base + name, expected) for name, expected in EXPORTS.items()]
        errors = [str(job.exception()) for job in jobs if job.exception()]
    if errors:
        raise SystemExit("\n".join(errors))
