"""Captioned GitHub previews. Select one locale/framing in a responsive picture."""
from hashlib import sha256
import json
import subprocess
from pathlib import Path
import sys

def render(movie, output, portrait):
    from PIL import Image
    size = (360,640) if portrait else (640,360)
    width, height = size
    fps = "10" if portrait else "25/3"
    subprocess.run(['ffmpeg','-v','error','-threads','1','-filter_threads','1','-nostdin','-i',movie,
                    '-vf',f'fps={fps},scale={width}:{height}:flags=lanczos','-an','-c:v','libwebp_anim',
                    '-compression_level','3','-quality','45','-loop','0',output],check=True)
    with Image.open(output) as im:
        assert im.size == size and im.is_animated
        duration = 0
        for i in range(im.n_frames):
            im.seek(i)
            im.load()
            duration += im.info["duration"]
        print(output, output.stat().st_size, duration, flush=True)
        assert duration == 59400

def manifest(src, out):
    from check_readmes import timing
    previews = {}
    for path in sorted(out.glob('*.webp')):
        movie = src / (path.stem + '.mp4')
        previews[path.name] = dict(sha256=timing(path, path.stem.startswith('portrait')),
                                   source=movie.name, sourceSha256=sha256(movie.read_bytes()).hexdigest())
    if len(previews) != 4:
        raise ValueError("Expected the four captioned releases")
    out.with_suffix(".json").write_text(json.dumps(previews, sort_keys=True, indent=2) + chr(10))


if __name__ == '__main__':
    src, out = map(Path, sys.argv[1:3])
    out.mkdir(exist_ok=True)
    for stem in sys.argv[3:] or ['landscape-en', 'portrait-cmn-zh-Hant', 'portrait-en', 'landscape-cmn-zh-Hant']:
        render(src/(stem+'.mp4'),out/(stem+'.webp'),stem.startswith('portrait'))
    if not sys.argv[3:]:
        manifest(src, out)
