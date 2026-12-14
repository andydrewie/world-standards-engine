"""Human-scale denominations for four LINE-07 panels. Derive each inscription from full-precision inputs."""
from decimal import Decimal
from pathlib import Path
import json

START = 19
REPRICE = 21.30       # quote change, buyer contact still open
FILING = 24.50
ASSUMPTION = 28.63    # the drum turns from reported to assumed
END = 31.50
TIMES = (START, REPRICE, FILING, ASSUMPTION)


def captions(receipt):
    first, second = (row['partnerHighTWD'] for row in receipt['versions'][:2])
    assets = int(receipt['assets']['value'])
    cap = receipt['preferenceTWD']
    if (first, second, assets, cap) != (760000000, 710000000, 7932842500000, 793284250):
        raise ValueError("Recheck the engraved figures against the LINE-07 record")
    if receipt['preferenceBps'] != 1 or cap * 10000 != assets:
        raise ValueError('Check 0.01% against unrounded consolidated assets')
    # Prefix, digits, unit. Round each inscription independently from the exact
    # amount. The assumption uses the unrounded reported value.
    def values(value, en_power, zh_power, en_places, zh_places, approx):
        def number(power, places):
            return f'{Decimal(value).scaleb(-power):.{places}f}'
        en_unit, zh_unit = ('TRILLION', '兆元') if en_power == 12 else ('MILLION', '億元')
        return (('≈ NT$' if approx else 'NT$', number(en_power, en_places), en_unit),
                ('約新臺幣' if approx else '新臺幣', number(zh_power, zh_places), zh_unit))
    return (values(first, 6, 8, 0, 1, False),
            values(second, 6, 8, 0, 1, False),
            values(assets, 12, 12, 2, 2, True),
            values(cap, 6, 8, 1, 3, True))


AMOUNTS = captions(json.loads(Path(__file__).with_name('restore.json').read_bytes()))


LEGENDS = (
    ("UPPER COST ESTIMATE", "預估成本上限"),
    ("UPPER COST ESTIMATE", "預估成本上限"),
    ("XBRL   /   GROUP ASSETS", "XBRL   /   合併資產"),
    ("ASSUMED CAP   /   0.01%", "假設成本上限   /   0.01%"),
)


def prepare():
    """Generate the four pairs of camera inscriptions, including CJK type."""
    from PIL import Image, ImageDraw, ImageFont
    import struct

    atlas = Path('fonts/atlas.bin')
    if atlas.stat().st_size != 256*8 + 128*192*160:
        raise ValueError('Unexpected camera glyph atlas size')
    face = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 149, index=3)
    symbols = '≈約新臺幣兆億元預估成本上限合併資產假設'
    with atlas.open('r+b') as out:
        for slot,char in enumerate(symbols, 4):
            page = Image.new('L', (192,160))
            pen = ImageDraw.Draw(page)
            l,t,r,b = pen.textbbox((0,0), char, font=face)
            pen.text((96-(l+r)//2,80-(t+b)//2), char, 255, font=face)
            out.seek(slot*8)
            out.write(struct.pack('d',1.12))
            out.seek(256*8 + slot*192*160)
            out.write(page.tobytes())

    def literal(text):
        return '"' + ''.join(chr(92) + f'{4+symbols.index(c):03o}' if c in symbols else c
                             for c in text) + '"'
    def cell(triple):
        return '{' + ','.join(map(literal, triple)) + '}'
    rows = []
    for (en, zh), (left, right) in zip(AMOUNTS, LEGENDS, strict=True):
        rows.append('{' + cell((*en, left)) + ',' + cell((*zh, right)) + '}')
    table = ',\n'.join(rows)
    Path('prices.hpp').write_text('struct Inscription {string prefix,digits,unit,legend;};\n'
                                  'const Inscription prices[4][2]={\n' + table + '\n};\n')


if __name__ == '__main__':
    prepare()
