"""Optional read-only public retrieval and inspection aids, outside offline verification."""
from datetime import datetime, timezone
from hashlib import sha256
import gzip
import json
import os
from pathlib import Path
import re
import time
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

BASE = Path(os.environ.get("NVRAW", "."))
MAX = 45_000_000


def now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def get(key, url):
    if not re.fullmatch(r"[a-z0-9-]{1,40}", key) or urlsplit(url).scheme != "https":
        raise ValueError("expected a source key and a public https URL")
    metadata = BASE / (key + ".json")
    if metadata.exists():
        previous = json.loads(metadata.read_bytes())
        if previous["url"] != url:
            raise ValueError("changed URL " + key)
        if previous.get("status") == 200:
            return
    data = dict(id=key, attemptedUtc=now(), url=url)
    try:
        req = Request(url, headers={"User-Agent": "WSE public filing research"})
        with urlopen(req, timeout=50) as f:
            raw = f.read(MAX+1)
            if len(raw) > MAX:
                raise ValueError("download exceeded observation limit")
            data.update(finalUrl=f.geturl(), bytes=len(raw), retrievedUtc=now(), status=f.status,
                        contentType=f.headers.get("Content-Type"), modified=f.headers.get("Last-Modified"),
                        sha256=sha256(raw).hexdigest())
            (BASE / (key + ".gz")).write_bytes(gzip.compress(raw, compresslevel=4))
        print(key, data["status"], len(raw), flush=True)
    except Exception as exc:
        data["error"] = str(exc)
        print(key, str(exc), flush=True)
    metadata.write_text(json.dumps(data, indent=2) + "\n")
    time.sleep(.5)


def read(key):
    return gzip.decompress((BASE / (key + ".gz")).read_bytes())


def meta(key):
    return json.loads((BASE / (key + ".json")).read_text())


def page(key):
    from lxml.html import fromstring, HTMLParser
    x = fromstring(read(key), parser=HTMLParser(encoding="utf-8"))
    for e in x.xpath("//script|//style|//noscript|//ix-header|//*[name()='ix:header']"):
        e.drop_tree()
    return x


def txt(key):
    return " ".join(" ".join(page(key).itertext()).split())


def pdf(key):
    import subprocess
    p = subprocess.run(["pdftotext", "-layout", "-", "-"], input=read(key), capture_output=True)
    return p.stdout.decode().split("\f")


def snippets(key, expr, before=90, after=160, maximum=10):
    text = txt(key)
    for i, m in enumerate(re.finditer(expr, text, re.I)):
        if i >= maximum:
            break
        print(key, m.start(), text[max(0,m.start()-before):m.end()+after])


def filings(k, categories=("10-K", "20-F")):
    obj = json.loads(read(k))
    recent = obj["filings"]["recent"]
    for idx, form in enumerate(recent["form"]):
        if form in categories:
            acc = recent["accessionNumber"][idx].replace("-", "")
            url = ("https://www.sec.gov/Archives/edgar/data/" + str(int(obj["cik"])) + "/"
                   + acc + "/" + recent["primaryDocument"][idx])
            yield form, recent["filingDate"][idx], recent["reportDate"][idx], url


def fetch(table):
    for row in table.strip().splitlines():
        if row.strip():
            key, url = row.split()
            get(key, url)
