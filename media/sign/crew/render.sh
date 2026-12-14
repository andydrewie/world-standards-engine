#!/usr/bin/env bash
# Reuse the studio's miniature power station in isolation. Nothing in the
# older studio or an existing negative is modified by this shoot.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
studio=$(realpath "$here/../../before")
work=$(realpath -m "${1:?Pass a fresh work directory}")
short=${2:-1080}
mkdir -p "$work"
mkdir "$work/negative"
mkdir -p "$work"/{edit,fonts}
cp "$studio/edit/atlas.py" "$work/edit/"
cp "$studio/fonts/NotoSans-Bold.ttf" "$work/fonts/"
cd "$work"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python3 edit/atlas.py
python3 - "$studio/foundry/scene.hpp" <<'PY'
from pathlib import Path
import sys
src = Path(sys.argv[1]).read_text()
start = src.index('    operatorModel({-3.128,')
end = src.index('\n  }', start)
assert src[start:end].count('operatorModel(') == 2
src = src[:start] + '    crew::shift(time);' + src[end:]
# The truck in the original wide frame would obscure the foreground hands
# on this closer lens. Keep the loading lane clear during this insert.
src = src.replace('    tug(x,-2.937,-.073);','    if(focus!=1)tug(x,-2.937,-.073);')
# The foreground shift docket carries the order identifier on this take.
src = src.replace('    stripe({-3.066,-1.621,.758},.491,.111);',
                  '    cube(-3.066,-1.621,.719,.471,.024,.034,copper);')
Path('station.hpp').write_text(src)
PY
g++ -O3 -march=native -std=c++17 -ffast-math -fopenmp -I"$work" "$here/crew.cpp" -o camera
python3 "$studio/edit/rush.py" "$work/camera" "$work/negative" "$short" 1 --both --shot GRID
