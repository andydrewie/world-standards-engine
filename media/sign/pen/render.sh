#!/usr/bin/env bash
# Render the matching opening, paper fold and signed ending without changing
# the archived film or its bakes.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
before=$(realpath "$here/../../before")
work=$(realpath -m "${1:?Pass a fresh work directory}")
short=${2:-1080}
mkdir -p "$work"
# rush.py ordinarily reuses old shots. Require a fresh negative directory
# so an existing unsigned or HOLD ending cannot be reused by accident.
mkdir "$work"/{negative,edit,fonts,nib,terrain}
cp "$before/edit/atlas.py" "$work/edit/"
cp "$before/fonts/NotoSans-Bold.ttf" "$work/fonts/"
cp "$before/render.cpp" "$work/"
cd "$work"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=${OMP_NUM_THREADS:-2}
# The original NIB and FOLD cameras share a printed form. Change its one
# heading in a scratch copy, failing if the original plate has changed.
python3 - "$before/nib/scene.hpp" <<'PY'
from pathlib import Path
import sys
plate = Path(sys.argv[1]).read_text()
old = '''string ask="APPROVE BUDGET?";
    label(ask,a,.322,4.52/width(ask,1),ink);'''
if plate.count(old) != 1:
    raise ValueError("Recheck the original budget heading")
Path("nib/scene.hpp").write_text(plate.replace(old, "opening(a);"))
PY
python3 edit/atlas.py
python3 "$here/seals.py"
python3 "$before/terrain/mesh.py" terrain/island.bin
g++ -O3 -march=native -std=c++17 -ffast-math -fopenmp -I "$work" -I "$before" "$here/return.cpp" -o camera
python3 "$before/edit/rush.py" "$work/camera" "$work/negative" "$short" 1 --both --shot NIB FOLD RETURN
