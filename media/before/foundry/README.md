# Physical inserts · LINE-07

The production cell, incoming power and water recovery equipment share one stage. Follow the pickup head from the belt to the die grid and watch a single tile lift free. Shift to the workers under the power lines, then to an outbound ship. The orange LINE-07 plates follow the proposal. Return to the rotating recovery basins when the test date becomes important.

## Editing

`scene.hpp` exports `foundry::shot(id, t, portrait, alternate)` and `foundry::world(t)`. Time is local seconds. `world` draws the whole 10 × 6.79 miniature without changing the lens, for use in other scenes. The primary shots have separate portrait compositions including an overhead bow track at the port.

| ID | Insert | Primary lens | Alternate |
|---|---|---|---|
| 0 | WAFER | Dive from the map angle to the die grid | Low right-hand arc |
| 1 | GRID | Follow the tower to the two operators | Approach from the side |
| 2 | PORT | Outbound track | Low reverse arc from the stern |
| 3 | WATER | Follow the pipework to the recovery truss | Closer reverse angle |
| 4 | Full plant insert | Right-to-left drift | Reverse drift |

From the studio directory, after the shared font atlas is built, preview the uninterrupted port move at 30 fps with

```sh
bash build.sh /tmp/wse-port -DNO_NIB -DNO_TERRAIN -DNO_EDIT
python3 look.py /tmp/wse-port foundry 2 0 48 270 0 0 1 /tmp/port.mp4
```

The last three numbers select portrait, alternate take and frame step. Use `1 0 1` for the primary phone take. The shared edit sets the final cut lengths, overlays, score and captions.

## Scope and rights

Scale is editorial. The port illustrates international commitments. Geometry, colors, worker gestures, container movement, timing of the machinery and plant layout are art direction. None represent measurements, live monitoring, observed shipments or the layout of a named site. The design does not specify a real manufacturing process or infer how an order was transported. See the film's evidence ledger for what the engine actually checks.

All scene geometry, wafer patterns, material assignments, people and movements are original C++ constructions for this production. No logos, third-party models, stock footage or photos are used. The shared renderer supplies the light, shadows, surface response and camera.
