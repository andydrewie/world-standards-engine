"""Replay LINE-07 and check the authored edition without a video encoder or filing download."""
from hashlib import sha256
from pathlib import Path
import json
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1] / 'before'


def read(path):
    return json.loads((ROOT / path).read_bytes())


def main():
    subprocess.run([sys.executable, ROOT / 'truth/replay.py'], check=True)
    subprocess.run([sys.executable, ROOT / 'edit/share.py', '--check'], check=True)
    cut = read('edit/cut.json')
    assert cut[0][1] == 0 and cut[-1][2] == 1782
    assert all(a[2] == b[1] for a, b in zip(cut, cut[1:]))
    cues = read('edit/voice.json')
    assert all(a[1] <= b[0] for a, b in zip(cues, cues[1:]))
    assert len(cues) == len(read('audio/read-times.json'))
    for i, start, end in read('audio/read-times.json'):
        a, b = cues[i][:2]
        assert 0 <= a <= start / 48000 < end / 48000 <= b <= 59.4
    page = (ROOT.parent / 'premiere/index.html').read_text()
    assert f'data-commit="{read("truth/receipt.json")["source"]}"' in page
    for col, lang in enumerate(('en', 'zh-Hant'), 2):
        text, = re.findall(fr'<div class="script" lang="{lang}">(.*?)</div>', page, re.S)
        assert ''.join(re.sub('<[^>]+>', '', text).split()) == ''.join(''.join(r[col].split()) for r in cues)
    exports = read('records/dist.json')
    audit = read('records/decoded.json')
    assert audit['ok'] and len(exports) == 12
    assert len([f for f in audit['files'] if f.endswith('.mp4')]) == 6
    for name, digest in exports.items():
        if name.endswith('.mp4'):
            row = audit['files'][name]
            assert (row['sha256'], row['frames'], row['fps'], row['seconds']) == (digest, cut[-1][2], 30, 59.4)
        else:
            folder = 'posters' if name.endswith('.jpg') else 'captions'
            assert sha256((ROOT / folder / name).read_bytes()).hexdigest() == digest
    print('Before You Say Yes · native decisions, script, player, sidecars and release receipts agree')


if __name__ == '__main__':
    main()
