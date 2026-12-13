#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
out=$1
mkdir -p "$out"
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1
for aspect in landscape portrait; do
  python3 "$here/coast/render.py" "$out/coast-$aspect.mkv" --cache "$out/cache" --aspect "$aspect" --revision 4bf05a06ff82df5204fcf3781b820f62c4074ca1 --bible WSE-paper-1
done
python3 "$here/box/box.py" --out "$out" --short 1080
