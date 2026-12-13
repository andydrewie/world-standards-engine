#!/usr/bin/env bash
# Rebuild the level comparison shots and evidence history from the older
# studio in a fresh cache, without editing its geometry or camera source.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
before=$(realpath "$here/../../before")
work=$(realpath -m "${1:?Pass a fresh work directory}")
short=${2:-1080}
mkdir -p "$work"
mkdir "$work"/{edit,fonts}
cp "$before/edit/atlas.py" "$work/edit/"
cp "$before/fonts/NotoSans-Bold.ttf" "$work/fonts/"
cd "$work"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python3 edit/atlas.py
python3 "$here/../amounts.py"
python3 - "$before/edit/scene.hpp" <<'PY'
from pathlib import Path
import sys
scene = Path(sys.argv[1]).read_text()
# Keep the displacement and height of the retiring record while taking
# the bank out of the card itself. The original three keys and rotating drum stay.
# Engrave amounts once, with currency and magnitude physically attached.
# In the portrait gate, carry the rejected plans an extra 0.48 stage
# units so the last strip clears the lower edge on a level lens.
for old, new in [('void history(double t,bool P,bool alt){',
                  'void history(double t,bool P,bool alt,bool base=true){'),
                 ('bed(t*.198+undo*.7);','if(base)bed(t*.198+undo*.7);'),
                 ('V p={0,-1.4,.16};','V p={0,-1.4,.16+.82*sin(PI*a)};'),
                 ('label(k?"TWD 793,284,250":"7,932,842,500,000",{0,-.27,.289},.567,snow);',
                  'amount(k+2,alt,{0,-.275,.289},7.96);'),
                 ('label(k?"0.01%   /   ASSUMPTION":"CONSOLIDATED ASSETS",{0,.494,.289},.227,ivory);',''),
                 ('select*(P?5.42:1.94)', 'select*(P?5.9:1.94)'),
                 ('stage(i,e,1,-undo*.11,.246*undo);', 'stage(i,e);'),
                 ('stage(j,p,1,(old?.035:-.025)*reveal);','stage(j,p);')]:
    if scene.count(old) != 1:
        raise ValueError('Comparison geometry changed. Check the camera before rendering.')
    scene = scene.replace(old, new)
Path('plates.hpp').write_text(scene)
PY
flags=()
shots=(PRICE FACT)
case ${3:-A} in
  A) shots+=(GATE REOPEN) ;;
  B) flags+=(-DWSE_SIGNAL_CUT) ;;
  *) echo "Pass A or B for the edit" >&2; exit 2 ;;
esac
g++ "${flags[@]}" -O3 -march=native -std=c++17 -ffast-math -fopenmp -I"$work" "$here/restore.cpp" -o camera
python3 "$before/edit/rush.py" "$work/camera" "$work/negative" "$short" 1 --both --shot "${shots[@]}"
# The alternate here changes just the currency inscription on each drum.
python3 "$before/edit/rush.py" "$work/camera" "$work/translated" "$short" 1 --alternate --both --shot PRICE FACT
