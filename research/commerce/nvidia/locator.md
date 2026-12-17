# The correct bytes can point to the wrong answer

The link in the text already points to the relevant exchange. [Teter’s interview](https://chinaselectcommittee.house.gov/sites/evo-subsites/selectcommitteeontheccp.house.gov/files/evo-media-document/teter-ti_r.pdf) records possible additional diligence on a cloud partner, limitations on monitoring that customer's customers, and a duty the witness described when information suggests diversion. Read page 16 lines 6–25 and page 17 lines 1–11 together. This testimony cannot establish any particular sale, oversight procedure in operation, control failure or legal conclusion.

A second reader caught a passage mismatch after the original byte checks. The PDF text reader strips empty pages. The records below identify this particular document and the two competing passages. Another retrieval by the integration reviewer confirmed the published PDF bytes and both printed pages. The earlier observation was made at commit `734ffeef638eb6044c360cf51206ade02dc88a18`. Original comparisons are preserved.

| Identity | SHA-256 |
| --- | --- |
| Public 1,974,101-byte PDF on 17 December 2026 | `3e5d80f308033052c78d14124cb55d63c456ae2c3cecda0bb2070b92d8c1e442` |
| Former anchors.json | `af950fa11cbc4a566c643c8e4dd29e0699a075c202a788cf7214592ecd5a345d` |
| Former units 16–17, printed 25–26 | `7cbeaa2ea351fdea1d29555ff6d3f0da948b53eb6fb41b00a541d07ebca740eb` |
| Correct units 7–8, printed 16–17 | `58e3b7bea29532e151749fa5f2fe6d8666e0d78fe7e8f15a7bddfb77d77581d3` |

To check an authorized local copy, run `python research/commerce/nvidia/evidence.py TETERT file.pdf`. Also open the printed pages and compare the actual words to [the proposition](timeline.json). A passing digest alone would have missed this error.
