"""Build a portable static collection. One unmodified Lean result per case and cutoff."""
import argparse
from datetime import date, timedelta
from pathlib import Path
from apps.published import pin_reader

from wse.distributions import distributions
from wse.records import ROOT, canonical, digest
from wse.replay_xbrl import zip_bytes
from wse.retrospective import BASE, LOSS, cases, economics, incidents, power, read_pinned, replay

HERE = Path(__file__).parent


def snapshots(c):
    dates = {r["known"] for r in c["records"] if r["known"]} | {c["cutoff"]}
    dates.add((date.fromisoformat(min(dates))-timedelta(days=1)).isoformat())
    return sorted(dates)


def electricity():
    factors = read_pinned(BASE/"grid/factors.json")["factors"]
    umc = read_pinned(BASE/"value/sources.json")["sources"]
    tsmc = read_pinned(BASE/"power/sources.json")
    group = umc["fy25"]["foundryGroup"]
    return dict(umc=umc, tsmc=tsmc, factors=factors,
                procured=group["renewableMWh"], demand=group["renewableMWh"]+group["purchasedExcludingRenewablesMWh"],
                reference=power(100000, factors["2023"]["kgCO2ePerKWh"],
                                110000, factors["2024"]["kgCO2ePerKWh"]),
                xbrl="umc-parent-xbrl.zip")


def build(output):
    target = Path(output)
    target.mkdir(parents=True, exist_ok=True)
    files = {}

    def put(name, content):
        binary = content if isinstance(content, bytes) else canonical(content)
        (target/name).write_bytes(binary)
        files[name] = digest(binary)

    for name in ("index.html","app.js","style.css","mark.svg"):
        put(name,(HERE/name).read_bytes())
    index = []
    catalog = cases()
    debriefs = read_pinned(ROOT/"cases/replay/debriefs.json")
    for c in catalog.values():
        put(c["id"]+"-review.json",debriefs[c["id"]])
        dates = snapshots(c)
        for d in dates:
            put(f"{c['id']}-{d}.json", replay(c,d))
        index.append(dict(id=c["id"], company=c["company"], title=c["title"], entry=c["cutoff"], dates=dates))
    put("index.json", index)
    put("dividends.json", distributions())
    put("power.json", electricity())
    put("umc-parent-xbrl.zip", zip_bytes())
    report = next(r for r in catalog["tsmc-recovery"]["records"] if r["ref"]=="continuity/tsmc-loss")
    put("cost.json",dict(report=report, loss=LOSS, incidents=list(incidents().values()),
                         reference=economics(LOSS,"0.01","0.05",100000000)))
    pin_reader(target, [name for name in files if name.endswith((".json", ".zip"))])
    for name in ("index.html", "published.js"):
        files[name] = digest((target/name).read_bytes())
    (target/"sha256.json").write_bytes(canonical(files))
    print(f"{len(index)} cases · {sum(len(c['dates']) for c in index)} dated replays · {len(files)} checked files")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",required=True)
    build(parser.parse_args().output)
