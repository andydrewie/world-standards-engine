"""Optional reserve recheck using day-by-day calendar queries and the local Lean-backed target."""
from collections import Counter
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FLOOR = 3_000_000
SEED = 86_321


def simple_sum(values):
    return sum(values) if None not in values else None


def visible(packet):
    start = min(packet["asOf"], packet["actionDate"])
    end = (date.fromisoformat(packet["actionDate"]) + timedelta(days=30)).isoformat()
    return [r for r in packet["finance"]["ladder"]
            if r["recordedOn"] <= packet["asOf"] and start <= r["on"] < end]


def fees(packet, through):
    f = packet["finance"]
    costs = [f["stressMinor"], f["committedMinor"]]
    if packet["action"] == "acquire" and through >= packet["actionDate"]:
        costs.append(packet["terms"]["integrateMinor"])
    costs.extend(r["amountMinor"] for r in visible(packet) if r["kind"] == "outflow" and r["on"] <= through)
    return costs


def known_cost(values):
    return sum(v for v in values if v is not None)


def calendar(packet):
    """Re-query the entire visible file for each date. No running totals."""
    known = date.fromisoformat(packet["asOf"])
    action = date.fromisoformat(packet["actionDate"])
    principal = packet["proposal"]["amountMinor"]
    entries = visible(packet)
    cash = packet["finance"]["cashMinor"]
    rows = []
    for day in range(min((known-action).days, 0), 30):
        through = (action + timedelta(days=day)).isoformat()
        current = [r for r in entries if r["on"] == through]
        if day != 0 and not current:
            continue
        costs = fees(packet, through)
        upper = None if cash is None else cash - known_cost(costs) - (principal if day >= 0 else 0)
        balance = upper if None not in costs else None
        prior = [r["amountMinor"] for r in entries
                 if r["kind"] == "receipt" and r["basis"] == "committed" and r["on"] < through]
        rows.append(dict(
            day=day, knownCostMinor=known_cost(costs), complete=None not in costs,
            exactAfterMinor=balance, atMostAfterMinor=upper, ifPriorReceiptsSettleMinor=simple_sum([balance, *prior]),
            excludedReceiptsMinor=simple_sum([r["amountMinor"] for r in current if r["kind"] == "receipt"]),
            refs=sorted(r["id"] for r in current),
        ))
    # All included outflows are nonnegative and no receipt restores hard headroom.
    cap = None if cash is None else cash - FLOOR - rows[-1]["knownCostMinor"]
    maximum = cap if rows[-1]["complete"] else None
    breached = any(row["atMostAfterMinor"] is not None and row["atMostAfterMinor"] < FLOOR for row in rows)
    state = "block" if breached else "open" if maximum is None else "supported"
    return dict(state=state, reserveUpperBoundMinor=cap, reserveCeilingMinor=maximum, ladder=rows)


def generate():
    rng = Random(SEED)

    def coin():
        return bool(rng.randint(0, 1))

    def amount():
        return None if rng.randrange(11) == 0 else rng.randint(0, 200_000)

    known = date(2026, 12, 15)
    for i in range(512):
        action = "acquire" if coin() else "advance"
        proposed = known + timedelta(days=rng.randint(-3, 8))
        integration = amount()
        f = dict(stressMinor=amount(), committedMinor=amount(), ladder=[])
        for j in range(rng.randint(0, 25)):
            due = proposed + timedelta(days=rng.randint(-9, 36))
            entered = known + timedelta(days=rng.randint(-10, 2))
            f["ladder"].append(dict(
                id=f"e{j}", kind="outflow" if coin() else "receipt",
                basis="committed" if coin() else "forecast", amountMinor=amount(), source="test",
                on=due.isoformat(), recordedOn=entered.isoformat(),
            ))
        request = rng.randint(1, 3_500_000)
        body = dict(action=action, actionDate=proposed.isoformat(), asOf=known.isoformat(), finance=f,
                    terms=dict(integrateMinor=integration), proposal=dict(amountMinor=request))
        target = FLOOR + known_cost(fees(body, date.max.isoformat())) + request
        f["cashMinor"] = None if rng.randrange(8) == 0 else target + rng.randint(-1, 1)
        yield dict(id=f"calendar-{i:03d}", inputs=body, expected=calendar(body))


def encoded(row):
    return json.dumps(row, allow_nan=False, sort_keys=True, separators=(",", ":")).encode("ascii")


def inventory(rows):
    h, counts = sha256(), Counter()
    dates = 0
    for row in rows:
        h.update(encoded(row) + b"\n")
        counts[row["expected"]["state"]] += 1
        dates += len(row["expected"]["ladder"])
    return dict(seed=SEED, cases=len(rows), eventDays=dates, expectedReserveStates=counts, controlsSha256=h.hexdigest())


def run(control_only=False):
    rows = list(generate())
    controls = inventory(rows)
    if control_only:
        return controls
    if encoded(controls) != encoded(json.loads((HERE / "calendar-controls.json").read_text())):
        raise ValueError("calendar control digest or counts changed")
    sys.path.insert(0, str(ROOT))
    from wse.commerce import economics, kernel
    path = ROOT / "wse" / "commerce" / "economics.py"
    if Path(economics.__file__).resolve() != path:
        raise ValueError("unexpected economics source")
    digest = sha256(path.read_bytes()).hexdigest()
    for row in rows:
        state, actual = economics._cash(row["inputs"])
        observed = dict(state=state, ladder=actual["ladder"], reserveUpperBoundMinor=actual["reserveUpperBoundMinor"],
                        reserveCeilingMinor=actual["reserveCeilingMinor"])
        if encoded(observed) != encoded(row["expected"]):
            raise ValueError(f'{row["id"]} expected {row["expected"]!r}, received {observed!r}')
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("economics source changed during replay")
    return dict(status="pass", python=sys.version.split()[0], economicsSha256=digest,
                kernelLock=kernel.PIN, **controls)


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--controls"]):
        raise SystemExit("usage: python3 -B calendar_check.py [--controls]")
    print(json.dumps(run(bool(sys.argv[1:])), indent=2, sort_keys=True))
