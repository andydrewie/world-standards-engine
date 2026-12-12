"""Check every dated output, primary arithmetic and separation of the two views."""
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import sys

from apps.replay.build import snapshots
from wse.replay_xbrl import zip_bytes
from wse.records import digest, load
from wse.retrospective import cases, incidents, replay, power, economics, LOSS


def verify(path):
    manifest = load(path/"sha256.json")
    assert {x.name for x in path.iterdir()}==set(manifest)|{"sha256.json"}
    for key,sha in manifest.items():
        assert digest((path/key).read_bytes())==sha
    assert (path/"umc-parent-xbrl.zip").read_bytes()==zip_bytes()
    inputs = cases()
    n = 0
    catalog = load(path/"index.json")
    assert [c["id"] for c in catalog]==list(inputs)
    for entry in catalog:
        name = entry["id"]
        case = inputs[name]
        assert entry["dates"]==snapshots(case)
        for cutoff in entry["dates"]:
            doc = load(path/f"{name}-{cutoff}.json")
            stripped = deepcopy(case)
            stripped["records"]=[r for r in stripped["records"] if r["known"] and r["known"]<=cutoff]
            assert replay(stripped,cutoff)==doc
            assert len(doc["visible"])==len(stripped["records"])
            assert not doc["executionAuthorized"] and doc["wseSavings"] is None
            assert len(doc["alternatives"])==len(case["options"])
            n+=1
    assert n==38 and len(inputs)==6
    assert len(incidents())==17
    loss = load(path/"cost.json")
    assert LOSS==loss["loss"]==2596046000
    assert loss["reference"]==economics(LOSS,"0.01","0.05",100000000)
    assert loss["reference"]["netLow"]=="-74039540" and loss["reference"]["netHigh"]=="29802300"
    def at(key,date):
        return load(path/f"{key}-{date}.json")
    assert at("tsmc-recovery","2018-08-06")["claims"]["estimate"]["currentIds"]==["continuity/tsmc-revision/estimate"]
    assert at("tsmc-recovery","2018-10-18")["claims"]["loss"]["state"]=="unknown"
    assert at("tsmc-recovery","2018-11-13")["claims"]["loss"]["state"]=="yes"
    assert at("mailiao","2024-09-10")["claims"]["approval"]["state"]=="unknown"
    assert at("mailiao","2025-06-23")["claims"]["approval"]["state"]=="no"
    assert at("mailiao","2026-09-22")["claims"]["meter"]["state"]=="conflict"
    assert at("tsmc-power","2026-12-11")["claims"]["meter"]["state"]=="unknown"
    assert at("fubon","2007-12-31")["claims"]["rule"]["state"]=="yes"
    assert at("fubon","2007-12-31")["claims"]["approval"]["state"]=="unknown"
    assert at("umc-growth","2024-12-31")["claims"]["contract"]["state"]=="unknown"
    assert at("umc-growth","2026-08-06")["claims"]["matched"]["state"]=="unknown"
    electricity = load(path/"power.json")
    assert electricity["reference"]==power(100000,"0.494",110000,"0.474")
    assert electricity["factors"]["2025"]["kgCO2ePerKWh"] is None
    def mwh(group):
        return group["purchasedExcludingRenewablesMWh"]+group["renewableMWh"]
    u= electricity["umc"]
    assert [mwh(u[y]["parent"]) for y in ("fy24","fy25")]==[2904007,3116704]
    assert [mwh(u[y]["foundryGroup"]) for y in ("fy23","fy24","fy25")]==[3812052,3883548,4139226]
    assert [mwh(v["foundryGroup"])//4-v["foundryGroup"]["renewableMWh"]
            for v in (u["fy23"],u["fy24"])]==[531571,305633]
    assert electricity["demand"]*Fraction(11,40)-electricity["procured"]==Fraction("98392.15")
    assert u["fy25"]["parent"]["scope2MarketTonnesCO2e"]=={"2024":1334802,"2025":1280964}
    both = electricity["tsmc"]["data"]
    assert both["ark"]["ownAnnualGWh"]*1000000//10==50000000
    for v in both["years"].values():
        assert v["scope2T"]==v["scope2TaiwanT"]+v["scope2SubsidiariesT"]
        assert v["electricityGWh"]==v["nonrenewableGWh"]+v["renewableGWh"]
    print(f"{n} replays preserved after deleting later observations, {len(manifest)} payload hashes, dated case and reporting checks passed.")


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    verify(Path(sys.argv[1]))
