"""Holding total timely replies constant, challenge the conditional-access assumption."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json

FILE = Path("research/commerce/experiments/observations.json")
RAW = FILE.read_bytes()
if sha256(RAW).hexdigest() != "aa5f32d27bd72f75f701b000dfe5e3b255b3d11f215725e7ee93f9e725d92a8a":
    raise ValueError("check the changed assumptions")
reference = json.loads(RAW)["thresholds"]["reference"]
cfg = reference["assumed"]
requests = 100_000
adverse = requests // 100
timely = requests * cfg["access_bps"] // 10_000
gain = Fraction(cfg["downside"] * cfg["effectiveness_bps"] * (10_000 - cfg["preserved_bps"]), 10_000**2)
cost = Fraction(cfg["days"] * cfg["per_day"] * cfg["false_bps"], 10_000)


def net_cents(early_adverse):
    early_ordinary = timely - early_adverse
    if not (0 <= early_adverse <= adverse and 0 <= early_ordinary <= requests - adverse):
        raise ValueError("impossible assignment")
    return (early_adverse * gain - early_ordinary * cost) / requests - cfg["fee"]


common = Fraction(timely * adverse, requests)
if net_cents(common) != Fraction(reference["derived"]["expectedChangeAtOnePctMinor"]):
    raise ValueError("published example changed")
threshold = -net_cents(0) / (net_cents(adverse) - net_cents(0))
if net_cents(threshold * adverse) != 0:
    raise ValueError("break-even failed")

print("Illustrative requests", requests, "adverse", adverse, "timely", timely)
print("Timely adverse | Timely legitimate | Expected net USD per request")
for affected in (0, 500, 800, 1000):
    print(f"{affected:14} | {timely - affected:17} | {float(net_cents(affected) / 100):+.2f}")
print("Break-even share within adverse files", threshold, f"({float(threshold):.2%})")
print("No prevalence, access rate or saving was measured.")
