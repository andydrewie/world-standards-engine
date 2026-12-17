"""Offline check of the source inventory or one newly obtained public document.

No network. A matching provision does not authenticate the publisher, in-force
status, translation or adequacy of the stated interpretation.
"""
from datetime import date, datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import urlsplit, parse_qs

HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


class Visible(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0
        self.editions = set()

    def handle_starttag(self, tag, attrs):
        if tag in ("head", "style", "script", "noscript"):
            self.skip += 1
        if tag == "a":
            a = dict(attrs)
            if a.get("data-date") and a.get("href"):
                valid = parse_qs(urlsplit(a["href"]).query).get("ValidDate", [])
                for start in valid:
                    if re.fullmatch("[0-9]{8}", start):
                        self.editions.add(a["data-date"] + "/" + start)

    def handle_endtag(self, tag):
        if tag in ("head", "style", "script", "noscript") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def measure(url, raw):
    require(0 < len(raw) <= 1_900_000, "check response size")
    rec = dict(bytes=len(raw), sha256=sha256(raw).hexdigest())
    host = urlsplit(url).hostname
    if host not in {"sso.agc.gov.sg", "law.moj.gov.tw"}:
        return rec
    doc = Visible()
    doc.feed(raw.decode("utf-8-sig"))
    doc.close()
    body = "".join(unicodedata.normalize("NFKC", "".join(doc.parts)).split())
    if host == "sso.agc.gov.sg":
        left, right = "SearchResultsProvision", "SingaporeStatutesOnlineFAQsFeedback"
        require(doc.editions, "missing SSO legislative timeline")
        rec["publishedAndValid"] = sorted(doc.editions)
    else:
        left, right = "法規名稱:", ":::最新訊息中央法規"
    start = body.rindex(left) + len(left)
    stop = body.index(right, start)
    fragment = body[start:stop]
    require(len(fragment) >= 250, "short legal text")
    rec["selection"] = dict(characters=len(fragment), sha256=sha256(fragment.encode()).hexdigest())
    return rec


def catalog():
    refs = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    require(refs["professionalReview"] == "pending", "review status changed")
    out = {}
    for row in refs["records"]:
        key = row["id"]
        require(key not in out and row["url"].startswith("https://"), "source collision or URL error")
        require(all(row[k] for k in ("issuer", "edition", "locator", "use", "timing")), key)
        require(datetime.fromisoformat(row["observed"]).date() == date(2026, 12, 17), "acquisition day")
        require(row["status"] == 200 and re.fullmatch("[a-f0-9]{64}", row["sha256"]), key)
        out[key] = row
    return out


def check(key, data):
    row = catalog()[key]
    got = measure(row["url"], data)
    if got["sha256"] == row["sha256"]:
        require(all(row[k] == v for k, v in got.items()), "selection changed despite identical bytes")
        return "identical response"
    require("selection" in got and all(got.get(k) == row.get(k) for k in ("selection", "publishedAndValid")),
            "changed or unavailable source, suspend reliance")
    return "different response, same selected provision and checked timeline if present"


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print(len(catalog()), "metadata records checked, no publisher response compared")
    elif len(sys.argv) == 2:
        print(sys.argv[1], check(sys.argv[1], sys.stdin.buffer.read(1_900_001)))
    else:
        raise SystemExit("usage: references.py [source-id < publisher-response]")
