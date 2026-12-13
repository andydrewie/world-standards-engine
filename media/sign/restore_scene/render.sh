#!/usr/bin/env bash
# Generate the two water-evidence negatives with a private font cache.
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
g++ -O3 -march=native -std=c++17 -ffast-math -fopenmp "$here/restore.cpp" -o camera
python3 "$before/edit/rush.py" "$work/camera" "$work/negative" "$short" 1 --both --shot REOPEN
