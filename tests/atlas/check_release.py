"""Check the public Pages release against this checkout. Requires network access."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen

from media.sign.distribution import EXPORTS, PIN, ROOT, verify
from operations.treasury_site import assets
from wse.records import canonical, decode_json, digest


def targets(manifest, film=False):
    files = manifest["files"]
    if digest(canonical(files)) != manifest["artifactId"]:
        raise ValueError("Inconsistent site inventory")
    if manifest["distribution"] != PIN or manifest["distributionFiles"] != EXPORTS:
        raise ValueError("The public release identifies a different film")
    checks = {}
    for name, content in assets().items():
        expected = digest(content)
        if files.get(name) != expected:
            raise ValueError(f"Deployed inventory differs from the checkout for {name}")
        checks[ROOT + name] = expected
    for name in ("mark.svg", "before/twin-pinions.html", "before/player.js", "before/release.json",
                 "before/portrait.jpg", "before/landscape.jpg", "reviews/zh-Hant.html",
                 "reviews/reviews.css", "reviews/questions.js"):
        checks[ROOT + name] = files[name]
    for path in ("", "atlas/", "treasury/", "reviews/", "advance/"):
        checks[ROOT + path] = files[path + "index.html"]
    for name, sha in EXPORTS.items():
        if files["before/" + name] != sha:
            raise ValueError(f"Film manifest mismatch for {name}")
        if name.endswith(".vtt"):
            checks[ROOT + "before/" + name] = sha
        if film and name.endswith(("-en.mp4", "-cmn-zh-Hant.mp4")):
            checks[PIN + name] = sha
    return checks


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--film", action="store_true", help="Stream all four README films (about 224 MB).")
    args = parser.parse_args()
    with urlopen(ROOT + "site-manifest.json", timeout=60) as response:
        release = decode_json(response.read())
    urls = targets(release, args.film)
    with ThreadPoolExecutor(max_workers=4) as workers:
        jobs = [workers.submit(verify, url, sha) for url, sha in urls.items()]
        errors = [str(job.exception()) for job in jobs if job.exception()]
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Verified {len(urls)} URLs for {release['artifactId']}.")
