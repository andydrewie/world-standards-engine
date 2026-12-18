"""Local replay of EDGAR receipts. No requests, credentials or document copies."""
from hashlib import sha256
from html.parser import HTMLParser


def digest(data):
    return sha256(data).hexdigest()


class _Text(HTMLParser):
    hidden = frozenset(('ix:header', 'noscript', 'style', 'script'))

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.invisible = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.hidden:
            self.invisible += 1

    def handle_endtag(self, tag):
        if tag in self.hidden:
            self.invisible -= 1

    def handle_data(self, data):
        if not self.invisible:
            self.out.append(data)


def normalized(raw):
    parser = _Text()
    parser.feed(raw.decode('utf-8'))
    parser.close()
    if parser.invisible:
        raise ValueError('unclosed exclusions')
    return ' '.join(' '.join(parser.out).split())
