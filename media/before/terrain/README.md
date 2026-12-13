# LINE-07 · the order opens

The terrain take runs from local 0 to 5.1 seconds. A camera matched to the opening pen watches the signature rule open into an accordion map. As the sheet flattens, a southern wave raises paper layers, a coastal power line and a miniature packaging plant. The order tab travels to the plant. The dolly into its open pickup stage sets up the macro cut to the operating model. The alternate hinges the map about a north–south seam and orbits from the other side.

## Geography and rights

Only the outline of Taiwan’s main island is geographic data. Elevations, scale of relief, structures, sites and utility routes are invented for the fictional proposal. There are no company locations, live measurements, political boundaries or surveyed terrain. The models, camera choreography and paper mechanics are original to this shot.

The outline in `taiwan.xy` is an unchanged copy of the 406 WGS84 pairs retained for *One Change* at `media/film/coast/assets/taiwan.xy`. Its SHA-256 is `5504a1c71f1f88a8b2ca42e761b4244a96d8619d19891db07ee5299e78f9a5af`. See `media/film/coast/SOURCES.md` for archive and retrieval receipts and `media/film/coast/extract.py` for extraction. The record is 205 in [Natural Earth 1:10m physical coastline](https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_coastline.zip), version 5.0.0-pre9. Natural Earth data are [public domain](https://www.naturalearthdata.com/about/terms-of-use/). Credit to Tom Patterson, Nathaniel Vaughn Kelso and the Natural Earth contributors.

## Bake and preview

From the studio directory, after the shared font and renderer setup, use Python with NumPy and SciPy. No network connection is needed for the bake.

```sh
python3 terrain/mesh.py terrain/island.bin
python3 look.py ./renderer terrain 0 0 153 270 0 0 1 /tmp/terrain.mp4
```

The bake checks the retained source digest, projects at 23.6° N, constrains the closed coastline and checks that the clipped mesh and source polygon have equal area. The little-endian binary is a local cache. Keep it out of Git. The preview command assumes the renderer binary is named `renderer`. Set the portrait switch after 270 to 1 for vertical framing, or the next switch to 1 for the alternate.
