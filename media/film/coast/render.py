"""Compile the Taiwan scene once, then render a shot or a contact sheet."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json
import os
import subprocess as sp
import sys
from time import monotonic

from PIL import Image


ROOT = Path(__file__).resolve().parent
FPS = 30


def sha(path):
    h = sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1048576), b''):
            h.update(block)
    return h.hexdigest()


def prepare(folder):
    folder.mkdir(exist_ok=True, parents=True)
    binary = folder / 'shore'
    build = folder / 'build.json'
    old = json.loads(build.read_text()) if build.exists() else {}
    inputs = {f: sha(ROOT / f) for f in ['shore.cpp', 'relief.py', 'assets/taiwan.xy']}
    if old.get('shore.cpp') != inputs['shore.cpp'] or not binary.exists():
        sp.run(['g++', '-O3', '-std=c++17', '-fopenmp', '-Wall', '-Wextra',
                ROOT / 'shore.cpp', '-o', binary], check=True)
    if any(old.get(f) != inputs[f] for f in ['relief.py', 'assets/taiwan.xy']) or not all(
            (folder / f).exists() for f in ('sea.bin', 'terrain.bin')):
        sp.run([sys.executable, ROOT / 'relief.py', folder], check=True)
    build.write_text(json.dumps(inputs, indent=2) + '\n')
    return binary, inputs


def sheet(options, render, out, w, h):
    vertical = w < h
    sheet = Image.new('RGB', (3*w, h) if vertical else (w, 3*h), '#fcf1da')
    for i, frame in enumerate((0, 60, 149)):
        data = sp.check_output([*render, str(frame), '1', str(options.take)])
        img = Image.frombytes('RGB', (w, h), data)
        sheet.paste(img, (i*w, 0) if vertical else (0, i*h))
    sheet.save(out)


def shot(options, render, out, w, h):
    n = options.count
    codec = ['-c:v', 'ffv1', '-pix_fmt', 'bgr0', '-level', '3',
             '-threads', '2', '-slicecrc', '1', '-g', '1', '-color_range', 'pc']
    if options.preview:
        codec = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'fast',
                 '-crf', '16', '-threads', '2', '-movflags', '+faststart']
    size = f'{w * options.ss}x{h * options.ss}'
    rescale = [] if options.ss == 1 else ['-vf', f'scale={w}:{h}:flags=area']
    ff = ['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-filter_threads', '1',
          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-video_size', size,
          '-framerate', str(FPS), '-i', 'pipe:0', '-an', *rescale, *codec, out]
    with sp.Popen([*render, str(options.first), str(n), str(options.take)],
                  stdout=sp.PIPE) as p:
        try:
            sp.run(ff, stdin=p.stdout, check=True)
        finally:
            p.stdout.close()
        if p.wait():
            raise RuntimeError('The 3D renderer did not complete.')
    media = json.loads(sp.check_output([
        'ffprobe', '-loglevel', 'error', '-select_streams', 'v:0', '-count_packets',
        '-show_entries', 'stream=width,height,codec_name,pix_fmt,r_frame_rate,nb_read_packets',
        '-of', 'json', out]))['streams'][0]
    assert (media['width'], media['height']) == (w, h)
    assert media['r_frame_rate'] == f'{FPS}/1' and int(media['nb_read_packets']) == n
    if not options.preview:
        assert media['codec_name'] == 'ffv1' and media['pix_fmt'] == 'bgr0'
    return media


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('out', type=Path, help='.mkv by default, .mp4 preview, .png sheet')
    cli.add_argument('--cache', type=Path, required=True)
    cli.add_argument('--aspect', choices=['landscape', 'portrait'], default='landscape')
    cli.add_argument('--take', type=int, choices=[1, 2], default=1)
    group = cli.add_mutually_exclusive_group()
    group.add_argument('--sheet', action='store_true')
    group.add_argument('--preview', action='store_true')
    cli.add_argument('--short', type=int, help='Short edge in pixels, a multiple of 18')
    cli.add_argument('--first', type=int, default=0)
    cli.add_argument('--count', type=int, default=150)
    cli.add_argument('--ss', type=int, default=1, choices=[1, 2], help='Supersample factor')
    cli.add_argument('--revision', default='pending', help='Product revision for the production receipt')
    cli.add_argument('--bible', default='look-test', help='Edit bible reference')
    options = cli.parse_args()
    short = options.short or (360 if options.preview or options.sheet else 1080)
    out = options.out
    ext = '.png' if options.sheet else '.mp4' if options.preview else '.mkv'
    if out.suffix != ext or short < 18 or short % 18 or short > 1080:
        cli.error(f'Expected {ext} and short side in 18–1080 px, divisible by 18.')
    if options.sheet and options.ss != 1:
        cli.error('Use --ss 1 for the look sheet.')
    if options.first < -12 or options.count < 1 or options.first + options.count > 180:
        cli.error('Use a frame span in [-12,180).')
    os.environ.setdefault('OMP_NUM_THREADS', '2')
    binary, inputs = prepare(options.cache)
    w, h = short*16//9, short
    if options.aspect == 'portrait':
        w,h = h,w
    out.parent.mkdir(exist_ok=True, parents=True)
    render = [binary, options.cache, str(w*options.ss), str(h*options.ss)]
    if options.sheet:
        sheet(options, render, out, w, h)
        return
    t0 = monotonic()
    media = shot(options, render, out, w, h)
    end = options.first + options.count
    receipt = {
        'shot_id': f'TW-{options.take:02d}-{options.aspect}',
        'owner': 'coast', 'creative_bible': options.bible,
        'source_commit': options.revision, 'source_files': inputs,
        'claim_ids': ['TW-COAST', 'TW-CONNECTIONS'],
        'branch': 'Taiwan context before the fictional order',
        'aspect': options.aspect, 'fps': FPS, 'frame_count': options.count,
        'ss': options.ss, 'first': options.first,
        'action_in_out_exclusive': [max(options.first, 0), min(150, end)],
        'handles_before_after': [max(0,-options.first), max(0,end-150)],
        'rights': 'coast/SOURCES.md', 'files': {out.name: sha(out)},
        'media': media, 'render_seconds': round(monotonic()-t0, 3)
    }
    out.with_suffix(out.suffix+'.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(receipt['shot_id'], media, receipt['files'])


if __name__ == '__main__':
    main()
