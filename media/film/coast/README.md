# The island · opening scene

A camera rises above the west side of a cut-paper Taiwan and settles into a north-up high oblique. Copper threads emerge over dark water. The next shot begins a fictional order. See [the geography and illustration record](SOURCES.md) for the exact coastline and interpretation.

## Render

Run these commands from this directory. Use a writable scratch directory outside the checkout for the cache and camera renders. Use one process at a time per cache. Replace `PRODUCT_SHA` and `BIBLE_ID` with the revision and art direction from the edit record.

```bash
work=/tmp/wse-island
python3 render.py "$work/look.png" --cache "$work" --sheet --short 540
python3 render.py "$work/vertical.png" --cache "$work" --aspect portrait --sheet --short 540
python3 render.py "$work/motion.mp4" --cache "$work" --preview
python3 render.py "$work/wide.mkv" --cache "$work" --aspect landscape --revision PRODUCT_SHA --bible BIBLE_ID
python3 render.py "$work/tall.mkv" --cache "$work" --aspect portrait --revision PRODUCT_SHA --bible BIBLE_ID
```

The master inputs are 150 frames at 30 fps, 1920×1080 or 1080×1920. Portrait has its own camera and framing. The default take is 1. Try `--take 2` for an alternate higher camera. `--first` and `--count` support pickups within frames −12 through 179 inclusive. The opening uses frames 0 through 149. Set `--ss 2` for optional supersampling. Look sheets sample frames 0, 60 and 149. All text and audio enter during editing.

The camera files use FFV1 in Matroska with full-range BGR pixels. The optional small preview is H.264. Each clip comes with a JSON receipt including the exact file SHA-256. A newly muxed container can differ in metadata. To check decoded RGB frames, use `ffmpeg -loglevel error -i "$work/wide.mkv" -pix_fmt rgb24 -f rawvideo - | sha256sum`.

## Tools and editable geometry

Tested on Linux x86-64 with Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0, GCC 14.2.0 with OpenMP, and FFmpeg/ffprobe 7.1.5. The software renderer uses two worker threads unless `OMP_NUM_THREADS` is set. No GPU, Blender, fonts or network are required.

- `relief.py` converts the coastline into a signed distance field, generates a stepped height mesh, and bakes sunlight, shadows, material grain and water highlights. Both relief and sea tiles are cached by source digest.
- `shore.cpp` projects the 3D terrain triangles through a moving perspective camera. It intersects the sea, draws depth-tested cubic curves, and adds a depth-dependent focus pass. Edit `camera` for framing and timing or `filaments` for the copper curves.
- `render.py` compiles the C++ scene, selects the camera and aspect, streams RGB frames to the encoder, checks the resulting stream and writes the clip receipt. Delete nothing to switch takes. Use a fresh cache when changing compilers or library versions.

A 12-frame 480×270 probe decoded to the same raw RGB SHA-256 as the direct camera feed, `deeaaec2f7ada1518377583d4fc43287e61e3cc57d875675ac2b95a63be7e756`. A separate portrait probe checked the FFV1 and preview paths. These are scene checks. Final film verification belongs to the edit record.
