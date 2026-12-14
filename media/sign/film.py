"""Render the signed decision from the same camera, ten exports over two stereo mixes."""
from functools import partial
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / 'before/edit'))
import conform
import share
from titles import overlay

CUES = json.loads((ROOT / 'cues.json').read_text())
SIZES = {**share.spec, **{name+'-cmn': size for name, size in share.spec.items()}}
EN = {0:'spot ', 2:'Laws. ', 4:'approved B. ', 5:'needs ', 6:'drops. ', 7:'keeps ',
      8:'aren’t ', 9:'properties ', 10:'accepts C. ', 11:'evidence ', 12:'confirms ', 16:'trace. '}
TC = {4:'B 版，', 5:'測試，', 6:'降低了，', 10:'C 版。', 11:'佐證，', 16:'憑據，'}


def words(i, zh):
    return share.split(CUES[i][3 if zh else 2], (TC if zh else EN).get(i))


share.lines, share.words, share.spec = CUES, words, SIZES


def subtitles(out):
    share.sidecars(out)
    for ext in ['srt', 'vtt']:
        (out/f'cmn.{ext}').write_bytes((out/f'zh-Hant.{ext}').read_bytes())


def master(cache, mixes, dest, name):
    w,h = SIZES[name]
    cmn = name.endswith('-cmn')
    if cmn:
        cache = cache.with_name('translated')
    conform.overlay = partial(overlay, zh=cmn)
    conform.conform(cache, 1, mixes/('cmn.wav' if cmn else 'en.wav'), dest/(name+'.mp4'), 1080, h>w)
    for language in (['zh-Hant'] if cmn else ['en', 'zh-Hant']):
        share.burn(dest, name, language)


if __name__=='__main__':
    if len(sys.argv) == 2:
        subtitles(Path(sys.argv[1]))
    else:
        cache, mixes, dest = map(Path, sys.argv[1:4])
        subtitles(dest)
        for name in sys.argv[4:] or SIZES:
            master(cache, mixes, dest, name)
