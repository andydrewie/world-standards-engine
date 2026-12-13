#!/usr/bin/env bash
# Run from a checkout or the unzipped Mandarin source package.
set -euo pipefail
cd "$(dirname "$0")"
work=$(realpath -m "${1:?Give a new working directory outside the source tree}")
mkdir "$work"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
python3 ../before/sound/mix.py voice.flac ../before/sound/music.flac \
  ../before/sound/foley.flac "$work/mix.wav" "$work/levels.json"
if [[ -n ${2:-} ]]; then
    negative=$(realpath "$2")
else
    negative="$work/negative"
    (
        cd ../before
        python3 edit/atlas.py
        python3 terrain/mesh.py terrain/island.bin
        bash build.sh "$work/camera" -DPOSTER
        python3 edit/rush.py "$work/camera" "$negative" 1080 1 --both
    )
fi
python3 film.py "$negative" "$work/mix.wav" "$work/output"
python3 check_media.py "$work/output" > "$work/decoded.json"
echo "Verified four Mandarin cuts and two subtitle files in $work/output"
