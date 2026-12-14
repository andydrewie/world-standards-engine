"""Check the two private camera edits from decoded reports and, optionally, exports.

Default to the archived A/B pair with identical audio. Supply both new reports
for a fresh build, as render.sh does. The new seals change the sound on both cuts.
"""
from pathlib import Path
import sys

import verify


def compare(a, b, directories=()):
    for report in (a, b):
        verify.require(report["ok"] is True, "Incomplete decode")
        verify.check_decoded(report)
    first, second = a["files"], b["files"]
    hashes = {report[n]["sha256"] for report in (first, second) for n in verify.MOVIES}
    verify.require(len(hashes) == 2 * len(verify.MOVIES), "Expected twenty distinct encodes")
    for name in verify.MOVIES:
        verify.require(first[name]["audioADTS"] == second[name]["audioADTS"], f"Sound changed in {name}")
    for name in verify.SUBS:
        verify.require(first[name] == second[name], f"Caption change in {name}")
    if not directories:
        return
    from alternate import inspect, START, END, LENGTH
    for folder, report in zip(directories, (first, second), strict=True):
        for name, row in report.items():
            verify.require(verify.digest(folder / name) == row["sha256"], f"File changed in {folder / name}")
    for name in sorted(verify.MOVIES):
        (profile, x), (other, y) = (inspect(folder / name, LENGTH) for folder in directories)
        verify.require(profile == other and x[:START] == y[:START] and x[END:] == y[END:],
                       f"Picture changed outside the two shots in {name}")
        verify.require(x[START:END] != y[START:END], f"Identical camera edits in {name}")
        print(name, LENGTH - (END - START), "identical surrounding packets")


if __name__ == "__main__":
    if len(sys.argv) not in (1, 3, 5):
        raise SystemExit("compare.py [A-report B-report [A-folder B-folder]]")
    reports = sys.argv[1:3] or ["full-view.json", "selected-b.json"]
    compare(*(verify.load(Path(path).resolve() if len(sys.argv) > 1 else path) for path in reports),
            directories=tuple(map(Path, sys.argv[3:])))
    print("A and B · 20 different movies, 10 matched soundtracks and 6 shared sidecars")
