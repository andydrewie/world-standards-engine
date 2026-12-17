"""Offline reader of local EDGAR originals. No downloads, external entities or filings written.

Only the inline-XBRL decimal facts and contexts used by this study are supported.
Ordinal means one-based ix:nonFraction start-tag order, including hidden facts.
"""
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from html.parser import HTMLParser


def digest(data):
    return sha256(data).hexdigest()


def dense(text):
    return ''.join(text.split())


@dataclass
class Context:
    dates: list = field(default_factory=list)
    dimensions: list = field(default_factory=list)


@dataclass
class Observation:
    ordinal: int
    tag: str
    context: str
    unit: str
    scale: int
    decimals: str
    sign: str
    text: str = ''

    def amount(self, unit):
        """Convert USD to USD millions, pure fractions to percentage points."""
        if unit == 'USDm' and self.unit.lower() == 'usd':
            shift = -6
        elif unit == 'pct' and self.unit.lower() in ('number', 'pure'):
            shift = 2
        else:
            raise ValueError((self.ordinal, self.unit, unit))
        try:
            v = Decimal(self.sign + dense(self.text).replace(',', '').replace('—', '0'))
        except InvalidOperation as err:
            raise ValueError((self.ordinal, self.text)) from err
        return v.scaleb(self.scale + shift)


class Document(HTMLParser):
    """Concatenate visible text nodes in source order. Ignore script/style/noscript and ix:header."""
    skips = frozenset(('script', 'style', 'noscript', 'ix:header'))
    dates = frozenset(('xbrli:instant', 'xbrli:startdate', 'xbrli:enddate'))
    members = frozenset(('xbrldi:explicitmember', 'xbrldi:typedmember'))

    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.facts = []
        self.contexts = {}
        self.visible = []
        self.ignored = []
        self.context = self.slot = None
        self.open_facts = []
        self.feed(raw.decode('utf-8-sig'))
        self.close()
        self.text = dense(''.join(self.visible))
        del self.visible

    def handle_starttag(self, tag, attrs):
        if tag in self.skips:
            self.ignored.append(tag)
        if tag == 'xbrli:context':
            cid = dict(attrs)['id']
            self.context = self.contexts[cid] = Context()
        elif tag in self.dates | self.members and self.context is not None:
            self.slot = (tag, dict(attrs).get('dimension'), [])
        elif tag == 'ix:nonfraction':
            a = dict(attrs)
            item = Observation(len(self.facts) + 1, a['name'], a['contextref'],
                                       a['unitref'], int(a.get('scale', 0)), a.get('decimals'),
                                       a.get('sign', ''))
            self.facts.append(item)
            self.open_facts.append(item)

    def handle_endtag(self, tag):
        if self.ignored and self.ignored[-1] == tag:
            self.ignored.pop()
        if tag == 'ix:nonfraction':
            self.open_facts.pop()
        elif tag == 'xbrli:context':
            self.context = None
        elif self.slot and tag == self.slot[0]:
            fieldname, axis, parts = self.slot
            value = ''.join(parts).strip()
            if fieldname in self.dates:
                self.context.dates.append(value)
            else:
                self.context.dimensions.append((axis, value))
            self.slot = None

    def handle_data(self, data):
        if not self.ignored:
            self.visible.append(data)
        for item in self.open_facts:
            item.text += data
        if self.slot:
            self.slot[2].append(data)

    def at(self, ordinal):
        if not 1 <= ordinal <= len(self.facts):
            raise IndexError(ordinal)
        item = self.facts[ordinal - 1]
        return item, self.contexts[item.context]

    def span_hash(self, start, stop):
        if not 0 <= start < stop <= len(self.text):
            raise IndexError((start, stop, len(self.text)))
        return digest(self.text[start:stop].encode('utf-8'))
