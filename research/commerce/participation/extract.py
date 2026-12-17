"""Private receipt verification helpers. No source texts are bundled."""
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from unicodedata import normalize
import gzip, json, subprocess

def fold(text):
    return ' '.join(normalize('NFKC', text).split())

class Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.chunks = []
        self.ignored = set()
    def handle_starttag(self, tag, attrs):
        if tag in {'script','style','noscript'}:
            self.ignored.add(tag)
    def handle_endtag(self, tag):
        self.ignored.discard(tag)
    def handle_data(self, data):
        if not self.ignored:
            self.chunks.append(data)

def digest(data):
    if isinstance(data, str):
        data = data.encode('utf-8')
    return sha256(data).hexdigest()

def body(folder,key):
    path=Path(folder)/key
    if path.is_file():
        return path.read_bytes()
    return gzip.decompress(path.with_name(key+'.gz').read_bytes())

def pages(data,fmt):
    if fmt=='pdf':
        raw=subprocess.run(['pdftotext','-enc','UTF-8','-','-'],input=data,stdout=subprocess.PIPE,check=True).stdout
        return [fold(x) for x in raw.decode('utf-8').split('\f') if x.strip()]
    raw=data.decode('utf-8-sig')
    if fmt in ('html','xml'):
        parser=Text()
        parser.feed(raw)
        parser.close()
        return [fold(' '.join(parser.chunks))]
    if fmt=='json':
        return [fold(json.dumps(json.loads(raw),ensure_ascii=False,sort_keys=True))]
    raise ValueError(fmt)
