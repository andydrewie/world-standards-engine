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
# Replace the original outer-row translation with the approved pinion motion.
for old, new in [('void history(double t,bool P,bool alt){',
                  'void history(double t,bool P,bool alt,bool base=true){'),
                 ('bed(t*.198+undo*.7);','if(base)bed(t*.198+undo*.7);'),
                 ('V p={0,-1.4,.16};','V p={0,-1.4,.16+.82*sin(PI*a)};'),
                 ('label(k?"TWD 793,284,250":"7,932,842,500,000",{0,-.27,.289},.567,snow);',
                  'amount(k+2,alt,{0,-.275,.289},7.96);'),
                 ('label(k?"0.01%   /   ASSUMPTION":"CONSOLIDATED ASSETS",{0,.494,.289},.227,ivory);',''),
                 ('void gate(double t,', '#include "pinions.hpp"\nvoid gate(double t,'),
                 (""" for(int i:{1,-1,0}){
  V p=Y*(i*1.82*(1+select*(P?5.42:1.94)))+X*(i*select*1.04)+Z*(i==0?.95*select:.016*select);
  if(i)tracks(p,i>0?"ONE CREW":"STAGED",i>0?"750 > 720 MIN":"16 FEB / LATE",-1);
  else {
   double high=out-enter;
   double flight=9*(enter>0?enter-1:out);
   tracks(p,"PARTNER",enter>0?"REV  C":"REV  B",dock>.85?1:0,1-dock,high*4.38,flight);

  }
 }
""", """ archiveRows(t,select);
 double high=out-enter;
 double flight=9*(enter>0?enter-1:out);
 tracks(Z*(.95*select),"PARTNER",enter>0?"REV  C":"REV  B",dock>.85?1:0,1-dock,high*4.38,flight);
"""),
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
  GATE) shots=(GATE) ;;
  *) echo "Pass A, B or GATE for the edit" >&2; exit 2 ;;
esac
g++ "${flags[@]}" -O3 -march=native -std=c++17 -ffast-math -fopenmp -I"$work" -I"$here" "$here/restore.cpp" -o "${WSE_CAMERA_OUT:-$work/camera}"
python3 "$before/edit/rush.py" "${WSE_CAMERA_OUT:-$work/camera}" "$work/negative" "$short" 1 --both --shot "${shots[@]}"
if [[ ${3:-A} == GATE ]]; then exit 0; fi
# The alternate here changes just the currency inscription on each drum.
python3 "$before/edit/rush.py" "${WSE_CAMERA_OUT:-$work/camera}" "$work/translated" "$short" 1 --alternate --both --shot PRICE FACT
