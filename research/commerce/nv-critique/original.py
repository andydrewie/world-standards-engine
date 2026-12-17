"""Optional comparison of an authorized, locally saved publisher response. No downloads."""
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def units(raw, mode):
    if mode == 'pdf-page':
        # Page address is physical, including blank pages. Do not shift after an empty page.
        proc = subprocess.run(['pdftotext', '-layout', '-enc', 'UTF-8', '-', '-'], input=raw,
                              stdout=subprocess.PIPE, check=True, timeout=45)
        pages = proc.stdout.decode('utf-8').split('\f')
        if pages[-1] == '':
            pages.pop()
        return [' '.join(t.split()) for t in pages]
    if mode == 'json':
        json.loads(raw)
        return [raw.decode('utf-8')]
    require(mode == 'html-block', 'unknown text unit')
    from lxml import html
    doc = html.fromstring(raw, parser=html.HTMLParser(encoding='utf-8'))
    for el in doc.xpath('//script|//style|//head|//template|//nav|//*[local-name()="ix:header"]'):
        el.drop_tree()
    rows = []
    for el in doc.xpath('//div|//tr|//p|//h1|//h2|//h3|//h4|//li|//h5|//h6|//section|//body|//time|//blockquote'):
        if el.tag in ('div', 'li', 'section', 'body', 'blockquote') and el.xpath('.//div|.//p|.//tr|.//section'):
            continue
        if el.tag != 'tr' and el.xpath('ancestor::tr'):
            continue
        text = ' '.join(el.text_content().split())
        if text:
            rows.append(text)
    return rows


def scan(text):
    # A textual diagnostic. Counts can include repeated headings, statements and table labels.
    def hits(pattern):
        return [[i, n] for i, row in enumerate(text, 1)
                if (n := len(re.findall(pattern, row, flags=re.IGNORECASE)))]
    return {'substring': hits('H20'), 'token': hits(r'\bH20\b'),
            'H200orGH200': hits(r'\bG?H200\b')}


def passage(text, first, last):
    require(1 <= first <= last <= len(text), 'passage outside file')
    return sha256('\n'.join(text[first - 1:last]).encode()).hexdigest()


def compare(raw, record):
    require(len(raw) == record['bytes'] and sha256(raw).hexdigest() == record['sha256'],
            'whole body changed, retain separately for review')
    if 'publisherMetadata' in record:
        from lxml import html
        doc = html.fromstring(raw)
        for key, marker in record['publisherMetadata'].items():
            require(doc.xpath('//meta[@property=$key]/@content', key=key) == [marker], key)
    out = units(raw, record['mode'])
    for p in record['passages']:
        require(passage(out, p['first'], p['last']) == p['sha256'], p['locator'])
    if 'search' in record:
        require(scan(out) == record['search'], 'token diagnostic differs')
    return {'source': record['id'], 'wholeBodyMatched': True, 'passages': len(record['passages']),
            'tokenDiagnosticMatched': True if 'search' in record else None}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', help='record ID from sources.json')
    parser.add_argument('file', help='local original HTTP body or - for standard input')
    args = parser.parse_args()
    try:
        catalog = json.loads((HERE / 'sources.json').read_bytes())
        entry = next(i for i in catalog['records'] if i['id'] == args.source)
        if args.file == '-':
            data = sys.stdin.buffer.read(entry['bytes'] + 1)
        else:
            with open(args.file, 'rb') as stream:
                data = stream.read(entry['bytes'] + 1)
        print(json.dumps(compare(data, entry)))
    except (StopIteration, ImportError, ValueError, OSError, subprocess.SubprocessError) as exc:
        parser.error(f'no match for {args.source} ({exc})')
