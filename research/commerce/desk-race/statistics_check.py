"""Read retained machine trials and price the stipulated portfolios. Never writes a database."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import argparse
import json
import sys

from grade import summarize
from pinned import HOME
import workbook as desk


def require(condition, message):
    if not condition:
        raise ValueError(message)


def compare(file, rows):
    # In this stress, all unique submissions are incorrectly treated as compatible
    # whenever each unchanged opening makes them appear eligible. No duplicated retry.
    items = {entry["key"]:entry["packet"] for entry in file["items"]}
    book = next(iter(items.values()))["schedule"]
    result = {}
    for label, selected in [
        ("stale",[r["key"] for r in rows if r["stale"] == desk.R]),
        ("serial",[r["key"] for r in rows if r["handoff"] == desk.R])
    ]:
        orders = [order for key in selected for order in items[key]["orders"]]
        totals = desk.amount([claim for key in selected for claim in items[key]["schedule"]["batch"]])
        over = {d:max(0, totals[d] + desk.gross(book,d) - min(lim[d] for lim in book["limits"]))
                for d in desk.DIMS}
        overlap = sum(bool(desk.overlap(a,b)) for a,b in combinations(orders,2))
        result[label] = {"gross":totals,"over":over,"pairs":overlap}
    return result


def detail(raw,lock,files):
    score = summarize(raw,lock)
    stale = Counter()
    paired = {}
    for section,group,log in raw:
        if section!="groups":
            continue
        seq=[r["key"] for r in log["audit"]["entries"]]
        file = files[group]
        rows = desk.replay(file,seq)
        prior = lock["groups"][group]["decisions"][" ".join(seq)]
        require(rows == prior,"stored order key")
        pairs = compare(file,rows)
        if file["payoff"]:
            paired[group] = pairs["stale"]
        for k,row in pairs.items():
            issue = (any(row["over"].values()),bool(row["pairs"]))
            if k=="serial":
                require(not any(issue),"worksheet overrun or collision")
            else:
                stale["both" if all(issue) else "over" if issue[0] else "identity" if issue[1] else "neither"] += 1
    score.update(staleDockets=dict(stale), contestStale=paired["large-first"])
    return score


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("captures",nargs="*",type=Path)
    args=cli.parse_args()
    sys.path.insert(0,str(Path.cwd()))
    from challenge import check
    from stimuli import listing
    from run import LOCK
    original = (HOME/"lock.json").read_bytes()
    require(sha256(original).hexdigest()==LOCK,"wrong lock")
    check(original)
    key = json.loads(original)
    files = dict(listing())
    captures=args.captures or [HOME/"first.jsonl",HOME/"replay.jsonl"]
    for path in captures:
        blob=path.read_bytes()
        raw = [json.loads(row) for row in blob.splitlines()]
        metadata = raw[0][2]
        require(metadata["lock"] == LOCK, "wrong source cases")
        require(metadata["collector"] in {sha256((HOME/f).read_bytes()).hexdigest()
                           for f in ("collector.py","collector2.py")}, "wrong collector")
        print(path.name,sha256(blob).hexdigest())
        print(json.dumps(detail(raw,key,files),ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
