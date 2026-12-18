"""Seal the independent cases and expected decisions before candidate execution."""
from hashlib import sha256
from pathlib import Path
import json
import sys

from pinned import HOME, SPEC, snapshot


def prepare():
    import stimuli
    import workbook

    groups = {}
    for name, file in stimuli.listing():
        assert name not in groups
        cases = {i["key"]:i for i in file["items"]}
        assert set(sum(file["plan"], [])) == cases.keys()
        orders = {}
        for seq in workbook.feasible_sequences(file):
            rows = workbook.replay(file,seq)
            if any(r["debit"]["units"] != 0 and r["handoff"] != workbook.R for r in rows):
                raise ValueError("bad key")
            orders[" ".join(seq)] = rows
        groups[name] = dict(source=stimuli.stamp(file), decisions=orders, plan=file["plan"],
                            simultaneous=workbook.opportunity(file) if file["payoff"] else None)
    bad = {label:stimuli.stamp(requests) for label,requests in stimuli.defects()}
    frozen = ("pinned.py","challenge.py","stimuli.py","workbook.py","protocol.md")
    hashes = {f:sha256((HOME/f).read_bytes()).hexdigest() for f in frozen}
    return dict(specification=SPEC, sources=hashes, groups=groups, invalid=bad)


def snapshot_bytes():
    return (json.dumps(prepare(),ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode("utf-8")


def check(existing):
    if existing != snapshot_bytes():
        raise ValueError("Changed trial inputs, register, answer key or protocol")


if __name__ == "__main__":
    with snapshot(SPEC,Path.cwd(),"allocations") as root:
        sys.path.insert(0,str(root))
        b = snapshot_bytes()
        path = HOME/"lock.json"
        if sys.argv[1:] == ["--seal"]:
            with path.open("xb") as handle:
                handle.write(b)
        elif sys.argv[1:]:
            raise SystemExit("Run without flags for verification")
        if b != path.read_bytes():
            raise ValueError("lock mismatch")
        key = json.loads(b)
        groups = key["groups"]
        print(sha256(b).hexdigest(),len(groups),"groups",len(key["invalid"]),"invalid manifests",
              sum(len(g["decisions"]) for g in groups.values()),"possible sequences")
        for name,g in groups.items():
            rows = next(iter(g["decisions"].values()))
            print(name,len(g["decisions"]),[r["handoff"][0:2] for r in rows])
