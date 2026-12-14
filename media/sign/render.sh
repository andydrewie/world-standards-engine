#!/usr/bin/env bash
# From a checkout or the extracted bilingual production archive.
set -euo pipefail
cd "$(dirname "$0")"
work=$(realpath -m "${1:?Pass a fresh external work directory}")
mkdir "$work"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
for lang in en cmn; do
  python3 sound/mix.py "$lang.flac" sound/music.flac sound/foley.flac "$work/$lang.wav" "$work/$lang.json"
done
mkdir "$work/negative"
if [[ -n ${2:-} ]]; then
  # Reuse first-cut negatives, replacing the commitment, shift, financial and evidence scenes.
  for movie in "$(realpath "$2")"/*.mkv; do
    case "$(basename "$movie")" in
      NIB*|FOLD*|RETURN*|REOPEN*|PRICE*|FACT*|GATE*|GRID*) continue ;;
      *) ln -s "$movie" "$work/negative/" ;;
    esac
  done
else
  (
    cd ../before
    python3 edit/atlas.py
    python3 terrain/mesh.py terrain/island.bin
    bash build.sh "$work/camera" -DPOSTER
    python3 edit/rush.py "$work/camera" "$work/negative" 1080 1 --both --shot \
      WAFER PORT BREAK WATER END
  )
fi
bash crew/render.sh "$work/crew"
bash pen/render.sh "$work/pen"
bash restore_scene/render.sh "$work/reopen"
ln -s "$work"/crew/negative/*.mkv "$work"/pen/negative/*.mkv "$work"/reopen/negative/*.mkv "$work/negative/"
mkdir "$work/translated"
for movie in "$work"/negative/*.mkv; do
  case "$(basename "$movie")" in PRICE*|FACT*) continue ;; esac
  ln -s "$movie" "$work/translated/"
done
ln -s "$work"/reopen/translated/*.mkv "$work/translated/"
# Cut A supplies the shared shots. Replace only the two financial shots for cut B.
python3 film.py "$work/negative" "$work" "$work/full-view"
python3 check.py "$work/full-view" > "$work/full-view.json"
bash restore_scene/render.sh "$work/signal" 1080 B
python3 alternate.py "$work/full-view" "$work/signal"
mv "$work/signal/out" "$work/output"
python3 check.py "$work/output" > "$work/decoded.json"
python3 compare.py "$work/full-view.json" "$work/decoded.json" "$work/full-view" "$work/output"
python3 inspect_motion.py "$work/output" > "$work/motion.json"
echo "Verified ten cuts and six subtitle files under $work/output"
