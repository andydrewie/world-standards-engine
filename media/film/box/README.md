# The carton and the sample

These two editable 3D shots illustrate a change to the adhesive in a fictional retail package. A lid lifts off an ivory carton. A close view shows an applicator laying down a bead on an **A2 test coupon**. Pulling back reveals **A1** beside it. The comparison addresses a formulation change. It shows no factory changeover, chemical analysis, verified device route, buyer correspondence or decision to manufacture.

## Run the shoot

Use a CPU, Python 3, a C++17 compiler named `g++` with OpenMP, FFmpeg with libx264, and ffprobe. The build uses the standard library and needs no downloaded scene files. Run these commands from this directory, using separate destinations for each setup.

```sh
python3 box.py --short 360 --out /tmp/carton-preview
python3 box.py --short 1080 --out /tmp/carton-final
```

The default cut produces `box-landscape.mp4` and `box-portrait.mp4` sequentially, each 390 frames at 30 fps with a cut at frame 120. The two angles have different camera paths, frame sizes and lid travel. These are silent H.264 4:4:4 editing files with BT.709 color metadata. Use the finished film for browser playback, narration, score, captions and the on-screen fictional-order label.

The renderer writes a receipt beside each file, after checking dimensions, frame count, rate and pixel format. Each receipt gives the local frame range, supersampling, renderer sources and file digests. Native CPU vectorization and codec versions may change individual pixels or binary hashes on a rebuild.

| Insert | Local frames, end excluded | Master placement | Motion |
| --- | ---: | ---: | --- |
| `phone` | 0–120 | 5–9 s | Lift-off lid, phone and pull tab |
| `glue` | 120–390 | 9–18 s | Deposit, withdrawal of applicator, A1 and A2 comparison |

To recut independently, render a shot with one second of preceding and following material. The handles use the same camera curves, easing to rest where the shot is already settled. The local frame range in the table stays the same, so a shot with 30-frame handles starts its action at frame 30 of that file.

```sh
python3 box.py --scene phone --handles 30 --out /tmp/phone
python3 box.py --scene glue --handles 30 --out /tmp/glue
python3 box.py --aspect portrait --scene glue --still 30 --short 540 --out /tmp/nozzle
python3 box.py --alt --short 360 --out /tmp/wide-angle
```

`--still` is zero-based within the selected scene. `--alt` gives a more horizontal hero and a wider view of the applicator. The primary camera stays close to the glue for an earlier reveal of the new formulation. The comparison settles about 4.3 seconds into `glue`. Keep the left third clear for explanatory type in landscape. In portrait, use the area above the samples. Reserve captions below.

## Materials and rights

All meshes, bevels, camera paths, procedural paper, lid artwork, screen wallpaper, three custom lettering shapes, light reflections and modeled soft shadows are original work for this production in `package.cpp`. The studio dimensions and lighting are illustrative. There are no third-party fonts, logos, photos, scanned materials, device models or recordings in these inserts. The controller in `box.py` builds the renderer in a temporary directory and pipes its RGB frames into FFmpeg.

The order identities and A1/A2 distinction come from `research/chain/scenarios.py`, specifically the original order, proposed glue change and tested branch. The coupon colors, liquid appearance and device geometry are artistic choices. The final product capture and claim ledger establish the reviewed state separately. The code here performs no decision evaluation.
