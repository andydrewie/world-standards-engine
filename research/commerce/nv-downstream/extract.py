"""Offline, deterministic source extraction used for short passage fingerprints."""
from html.parser import HTMLParser
import unicodedata


class Visible(HTMLParser):
    hidden = {"script", "style", "ix:hidden", "ix:header", "noscript", "template"}

    def __init__(self):
        super().__init__()
        self.skip = []
        self.segments = []

    def handle_starttag(self, tag, attrs):
        if tag in self.hidden:
            self.skip.append(tag)

    def handle_endtag(self, tag):
        if self.skip and self.skip[-1] == tag:
            self.skip.pop()

    def handle_data(self, data):
        if not self.skip:
            self.segments.append(data)


def normalize(text):
    return " ".join(unicodedata.normalize("NFKC", text).split())


def read(raw, kind="html"):
    if kind != "html":
        raise ValueError("unsupported document type")
    tree = Visible()
    tree.feed(raw.decode("utf-8-sig"))
    tree.close()
    return normalize(" ".join(tree.segments))
