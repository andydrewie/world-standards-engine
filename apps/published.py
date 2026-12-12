"""Pin public-reader payloads to their HTML without exposing a local API."""
from base64 import b64encode
import hashlib
from pathlib import Path
import shutil

from wse.records import canonical, digest


def pin_reader(out: Path, payloads):
    """Only include build-owned filenames. The publishing origin remains trusted."""
    pins = {name: digest((out / name).read_bytes()) for name in payloads}
    helper = Path(__file__).with_name("published.js")
    shutil.copyfile(helper, out / helper.name)
    integrity = b64encode(hashlib.sha256(helper.read_bytes()).digest()).decode()
    index = out / "index.html"
    html = index.read_text(encoding="utf-8")
    tag = '<meta charset="utf-8">'
    if not pins or tag not in html or 'id="wse-packets"' in html:
        raise ValueError("Expected an unbound HTML reader and its payloads")
    data = canonical(pins).decode().replace("<", "\\u003c")
    scripts = (f'\n<script type="application/json" id="wse-packets">{data}</script>'
               f'\n<script defer src="published.js" integrity="sha256-{integrity}"></script>')
    index.write_text(html.replace(tag, tag + scripts, 1), encoding="utf-8")
