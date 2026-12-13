#!/usr/bin/env bash
# Production run in a NEW directory. Avoid overwriting another editor's masters.
set -euo pipefail
cd "$(dirname "$0")"
work=$(realpath -m "${1:?Supply the name of a NEW work directory outside the source folder}")
mkdir "$work"
mkdir "$work/output"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 edit/atlas.py
python3 terrain/mesh.py terrain/island.bin
python3 edit/share.py --check
python3 tests/type.py
python3 sound/mix.py sound/voice.flac sound/music.flac sound/foley.flac "$work/mix.wav" "$work/levels.json"
bash build.sh "$work/camera" -DPOSTER
for p in 0 1; do
    python3 look.py "$work/camera" cover 0 0 1 1080 "$p" 0 1 "$work/cover$p.png"
done
python3 edit/poster.py "$work" "$work/output"
python3 edit/rush.py "$work/camera" "$work/negative" 1080 1 --both
python3 edit/conform.py "$work/negative" 1 "$work/mix.wav" "$work/output/landscape.mp4" 1080
python3 edit/conform.py "$work/negative" 1 "$work/mix.wav" "$work/output/portrait.mp4" 1080 --portrait
python3 edit/share.py "$work/output"
python3 tests/media.py "$work/output" > "$work/decoded.json"
echo "Media verified in $work/output"
