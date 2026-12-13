"""Render the WSE product insert into silent editing intermediates (no third-party artwork)."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
from subprocess import Popen, check_call, check_output
from tempfile import TemporaryDirectory
from time import monotonic

HERE = Path(__file__).resolve().parent
SCENES = {
    'cut': (0, 0, 390),
    'phone': (1, 0, 120),
    'glue': (2, 120, 270)
}
FPS = 30


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def render(args, binary, aspect):
    scene, first, length = SCENES[args.scene]
    start = first - args.handles
    count = length + 2 * args.handles
    if args.still is not None:
        if not 0 <= args.still < length:
            raise ValueError(f'still index outside scene [0, {length})')
        start, count = first + args.still, 1
    w, h = args.short * 16 // 9, args.short
    if aspect == 'portrait':
        w, h = h, w
    output = args.out / ('box-' + aspect + (f'-{args.scene}' if scene else '')
                          + ('-alt' if args.alt else '')
                          + (f'-{args.still}.png' if args.still is not None else '.mp4'))
    tmp = output.with_name('work-' + output.name)
    aa = args.aa or (2 if args.short >= 540 else 1)
    raster = [str(binary), str(w), str(h), str(aa), str(int(args.alt)), str(start),
              str(start + count - 1), str(scene)]
    ffmpeg = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pixel_format', 'rgb24',
              '-video_size', f'{w}x{h}', '-framerate', str(FPS), '-i', 'pipe:0', '-an']
    if args.still is None:
        ffmpeg.extend(['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv444p',
                       '-c:v', 'libx264', '-crf', '12', '-threads', '2', '-preset', 'veryfast',
                       '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                       '-movflags', '+faststart'])
    else:
        ffmpeg.extend(['-frames:v', '1'])
    print(f'Rendering {output.name} · {count} frames · AA {aa} × {aa}', flush=True)
    begin = monotonic()
    with Popen(raster, stdout=-1, env=dict(os.environ, OMP_NUM_THREADS=str(args.threads))) as p:
        try:
            check_call(ffmpeg + [str(tmp)], stdin=p.stdout)
        finally:
            p.stdout.close()
        if p.wait() != 0:
            raise RuntimeError('Geometry renderer failed')
    if args.still is None:
        info = json.loads(check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json',
                                        str(tmp)]))
        stream, = info['streams']
        if (int(stream['nb_frames']), stream['width'], stream['height'], stream['r_frame_rate'],
                stream['pix_fmt']) != (count, w, h, '30/1', 'yuv444p'):
            raise RuntimeError('Intermediate frame count, format or dimensions differ')
    tmp.replace(output)
    receipt = {
        'shot_id': args.scene, 'owner': 'WSE product geometry', 'aspect': aspect, 'fps': FPS,
        'size': [w, h], 'start_frame': start, 'frame_count': count,
        'action': [first, first + length], 'handles_each': args.handles, 'variant': args.alt,
        'renderer': 'original C++17 perspective rasterizer, layered stock and ink, modeled penumbras',
        'source_sha256': {f: sha(HERE / f) for f in ('package.cpp', 'box.py')},
        'rights': 'Original procedural geometry, textures, type and lighting. See README.md.',
        'file': output.name, 'sha256': sha(output), 'aa': aa
    }
    output.with_suffix('.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(f'{output} · {(monotonic()-begin):.2f}s · {receipt["sha256"]}', flush=True)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--aspect', choices=('landscape', 'portrait', 'both'), default='both')
    p.add_argument('--scene', choices=tuple(SCENES), default='cut')
    p.add_argument('--alt', action='store_true', help='Alternative angles with a wider material shot')
    p.add_argument('--short', type=int, default=360, help='Short edge in pixels, a multiple of 9')
    p.add_argument('--aa', type=int, choices=(1, 2), help='Object samples per axis')
    p.add_argument('--still', type=int, help='Single frame number, relative to chosen scene')
    p.add_argument('--threads', type=int, choices=range(1, 9), default=3)
    p.add_argument('--handles', type=int, choices=range(31), default=0,
                   help='Additional frames on both ends of a shot')
    args = p.parse_args()
    if args.short % 9 or not 90 <= args.short <= 1080:
        p.error('choose a multiple of 9 between 90 and 1080')
    if args.still is not None and args.handles:
        p.error('handles require a movie')
    args.out.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory() as folder:
        binary = Path(folder) / 'wse-package'
        check_call(['g++', '-std=c++17', '-O3', '-ffast-math', '-fopenmp', '-march=native',
                    str(HERE / 'package.cpp'), '-o', str(binary)])
        aspects = ('landscape', 'portrait') if args.aspect == 'both' else (args.aspect,)
        for aspect in aspects:
            render(args, binary, aspect)


if __name__ == '__main__':
    main()
