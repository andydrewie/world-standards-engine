"""Post hoc sensitivity of the separate fictional daily journals to decision date and pause rights."""
from argparse import ArgumentParser
from datetime import date, timedelta
from hashlib import sha256
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))
from wse.commerce import ledger, scenarios
from wse.commerce.wire import need, sha

PUBLICATION = ROOT / "research" / "commerce" / "experiments" / "observations.json"
OBSERVED = "aa5f32d27bd72f75f701b000dfe5e3b255b3d11f215725e7ee93f9e725d92a8a"
JOURNAL = "9cd663d1b6a3aed90eb93da92aba5d985262ebd093244f664ceb928752a49e35"
ADVERSE = ("receipt", "equal", "unreported", "withdrawal", "tenant")
LEGITIMATE = ("clerical", "clean", "missing", "circular")
LABELS = {"hold-proposal": "H", "human-review": "R", "seek-evidence": "Q"}


def sensitivity():
    raw = PUBLICATION.read_bytes()
    need(sha256(raw).hexdigest() == OBSERVED, "observation file changed")
    need(sha256(scenarios.PIN.read_bytes()).hexdigest() == JOURNAL, "original journal lock changed")
    desk = json.loads(raw)["daily"]["scenes"]
    pins = json.loads(scenarios.PIN.read_bytes())["materials"]
    table = []
    for name in ADVERSE + LEGITIMATE:
        need(sha(scenarios.synthetic(name)) == pins[name], "journal changed")

    def route(name, arm, days):
        when = (date.fromisoformat(scenarios.SCENES[name][2]) - timedelta(days=days)).isoformat()
        moves = desk[name]["exporter"][arm]["movements"]
        item = next(r for r in reversed(moves) if r["on"] <= when)
        return LABELS[item["handoff"]]

    for offset in range(6, -1, -1):
        sample = {"daysBeforeDeadline": offset}
        for arm in "ABCD":
            sample[arm] = ["".join(route(s, arm, offset) for s in order) for order in (ADVERSE, LEGITIMATE)]
        table.append(sample)
    # Alternative synthetic journals only. Never repin a real submitted record.
    probes = {}
    for kind in ("original", "withoutPause", "withoutDiscrepancy", "neither", "bilateralPause"):
        book = scenarios.synthetic("withdrawal")
        if kind in ("withoutPause", "neither"):
            book["entries"] = [e for e in book["entries"] if e["id"] != "pending-review"]
        if kind in ("withoutDiscrepancy", "neither"):
            book["entries"] = [e for e in book["entries"] if e["id"] != "adverse"]
        if kind == "bilateralPause":
            next(e for e in book["entries"] if e["id"] == "pending-review")["grants"][0]["channel"] = "shared"
        probes[kind] = {"bookSha256": sha(book)}
        for when in ("2025-06-04", "2025-06-05", "2025-06-06", "2025-06-08"):
            pair = {}
            for arm in "CD":
                answer = ledger.run(book, sha(book), when, "exporter", arm)
                report = answer["report"]
                need(answer["matched"] and not any(report["permissions"].values()), "mismatch or authority")
                pair[arm] = {"route": LABELS[report["handoff"]], "holds": report["blocking"]}
            probes[kind][when] = pair
    return dict(classification="exploratory synthetic check only", observations=OBSERVED,
                studyLock=JOURNAL, rowOrder=[ADVERSE, LEGITIMATE], daily=table, withdrawal=probes)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    encoded = json.dumps(sensitivity(), indent=2, sort_keys=True) + "\n"
    if args.check:
        need((HERE / "pause.json").read_text() == encoded, "pause sensitivity changed")
        print("Matched saved timing and withdrawal checks.")
    else:
        print(encoded, end="")
