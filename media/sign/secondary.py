"""Refresh the six secondary readers in a verified copy of the prior Pages site.

The parent stager writes the outer site manifest. This step preserves the original
decision payloads, document links, hashes and download paths. Only the replay
reader also has a separate checksum file covering its presentation.
"""

from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
import re
from runpy import run_path
from tempfile import NamedTemporaryFile


ROOT = Path(__file__).resolve().parents[2]
# Six subtrees of Pages 4905f3f871513f091c53ccf5a96badf6bf586e03.
PRIOR = "35b82f3c08d0a00a6ce8dceba0e649c57984a27bfab9cb4d63638db4187f0c56"
PRODUCT = "4bf05a06ff82df5204fcf3781b820f62c4074ca1"
SCRIPTS = {
    "board/main.js": "apps/board/main.js",
    "prepare/room.js": "apps/commitment/room.js",
    "portfolio/app.js": "apps/portfolio/app.js",
    "replay/app.js": "apps/replay/app.js",
    "scope/app.js": "apps/scope/ui/app.js",
}
READERS = ("board", "prepare", "portfolio", "replay", "scope")
ALL_REVIEWS = """<span id="all-reviews"><a class="en" href="../reviews/">All reviews</a>
      <a class="zh" href="../reviews/zh-Hant.html">所有審查</a></span>"""


def digest(data):
    return sha256(data).hexdigest()


def canonical(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Unexpected reader template near " + old[:60])
    return text.replace(old, new, 1)


def review_index(zh, page):
    html = page(zh, False, PRODUCT).decode()
    labels = ("短片《在你答應之前》", "《一項變更》") if zh else ("Watch Before You Say Yes", "One Change")
    films = "".join(
        f'<a href="../{route}/{("?lang=zh-Hant" if zh else "")}">{label}</a>'
        for route, label in zip(("before", "film"), labels)
    )
    links = f'<div style="display:flex;flex-wrap:wrap;gap:0 1.25rem">{films}</div>'
    return once(html, "</a></div>\n<section>", f"</a>{links}</div>\n<section>").encode()


def verify(files):
    """Keep payload and download bindings independent of the copy edits."""
    def check(name, sha):
        if digest(files[name]) != sha:
            raise ValueError("Mixed secondary reader payload " + name)

    for route in READERS:
        html = files[route + "/index.html"].decode()
        if route == "scope":
            data = files["scope/review.json"]
            if f'data-digest="{digest(data)}"' not in html:
                raise ValueError("Scope 1 review binding changed")
            review = json.loads(data)
            for path, sha in review["files"].items():
                check("scope/" + path, sha)
            if canonical(review["packet"]) != files["scope/3.json"]:
                raise ValueError("Scope 1 final revision differs from packet")
            continue
        sri = b64encode(sha256(files[route + "/published.js"]).digest()).decode()
        if f'src="published.js" integrity="sha256-{sri}"' not in html:
            raise ValueError("Reader integrity mismatch in " + route)
        pins = re.findall(r'<script type="application/json" id="wse-packets">([^<]+)</script>', html)
        if len(pins) != 1 or not json.loads(pins[0]):
            raise ValueError("Missing reader pins in " + route)
        for path, sha in json.loads(pins[0]).items():
            check(route + "/" + path, sha)
    for key, sha in json.loads(files["board/library.json"])["packets"].items():
        check("board/" + key + ".json", sha)
    for item in json.loads(files["portfolio/index.json"])["items"]:
        check("portfolio/" + item["path"], item["sha256"])
    for path, sha in json.loads(files["replay/sha256.json"]).items():
        check("replay/" + path, sha)


def refresh(output, read_source):
    """Read committed bytes via read_source(repo_path), return touched site paths."""
    output = Path(output)
    old = {}
    for route in (*READERS, "reviews"):
        folder = output / route
        if folder.is_symlink():
            raise ValueError("Unexpected reader symlink")
        for path in folder.rglob("*"):
            if path.is_symlink():
                raise ValueError("Unexpected reader asset symlink")
            if path.is_file():
                old[path.relative_to(output).as_posix()] = path.read_bytes()
    if digest(canonical({k: digest(v) for k, v in old.items()})) != PRIOR:
        raise ValueError("Use the unmodified secondary readers from the prior Pages artifact")
    verify(old)
    changes = {name: read_source(path) for name, path in SCRIPTS.items()}
    # Rebase the two links exactly as in operations.decision_site.navigation.
    js = once(changes["scope/app.js"].decode(), ' : "./";', ' : "../";')
    changes["scope/app.js"] = once(js, 'location.replace("./portfolio/', 'location.replace("../portfolio/').encode()
    for route in READERS:
        key = route + "/index.html"
        html = old[key].decode()
        if route != "scope":
            html = once(html, "← Scope 1 evidence review", "← Scope 1")
            html = once(html, ">Prepared example</span>", ">Prepared case</span>")
            html = once(html, "← 範疇一排放佐證審查", "← 範疇一審查")
        back = "← 審查供應訂單</a>" if route == "scope" else "← 範疇一審查</a>"
        changes[key] = once(html, back, back + "\n      " + ALL_REVIEWS).encode()

    chooser = "apps/scope/chooser.py"
    if (ROOT / chooser).read_bytes() != read_source(chooser):
        raise ValueError("Use the matching checkout of the task index")
    page = run_path(str(ROOT / chooser))["page"]
    changes["reviews/index.html"] = review_index(False, page)
    changes["reviews/zh-Hant.html"] = review_index(True, page)

    checks = json.loads(old["replay/sha256.json"])
    for name in ("app.js", "index.html"):
        checks[name] = digest(changes["replay/" + name])
    changes["replay/sha256.json"] = canonical(checks)
    verify({**old, **changes})
    changed = sorted(key for key, data in changes.items() if data != old[key])
    for key in changed:
        path = output / key
        # The staging directory may share hard links with the preserved site.
        with NamedTemporaryFile(dir=path.parent, delete=False) as temp:
            temp.write(changes[key])
        Path(temp.name).chmod(0o644)
        Path(temp.name).replace(path)
    return changed
