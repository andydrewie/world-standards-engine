"""Post hoc, reproduce the original two audit fingerprints in the recorded sequence."""
from hashlib import sha256
from pathlib import Path
import json
import os
import sys
import tempfile

from pinned import HOME,snapshot
from run import LOCK
from challenge import check


def main():
    key = (HOME/"lock.json").read_bytes()
    if sha256(key).hexdigest() != LOCK:
        raise ValueError("wrong cases")
    logs = [json.loads(line) for line in (HOME/"first.jsonl").read_bytes().splitlines()]
    rev = logs[0][-1]["revision"]
    with snapshot(rev,Path.cwd()) as source:
        sys.path.insert(0,str(source))
        os.environ["PYTHONPATH"] = str(source)
        os.chdir(source)
        check(key)
        from stimuli import listing, stamp
        from wse.commerce import pending
        from collector import receipt
        cases = dict(listing())
        results = {}
        for section,name,first in logs:
            if section != "groups":
                continue
            items = cases[name]["items"]
            lookup = {row["key"]:row for row in items}
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp)/"independent-copy"
                anchor = pending.create(path,items)
                regenerated = [receipt(pending.submit(path,anchor,lookup[item["key"]]))
                               for item in first["audit"]["entries"]]
                raw = pending.audit(path,anchor)
                checked = pending.audit(path,anchor,expected_head=first["audit"]["head"])
                differences = sorted(k for k in set(raw)|set(checked) if raw.get(k)!=checked.get(k))
                results[name] = dict(exactReplay=(anchor==first["anchor"] and
                                   regenerated==first["audit"]["entries"] and
                                   stamp(raw)==first["audit"]["whole"] and stamp(checked)==first["rechecked"]),
                                   changes=differences, flags=[raw.get("externallyCompared"),
                                                            checked.get("externallyCompared")])
                print(name,results[name],file=sys.stderr,flush=True)
    print(json.dumps(results,sort_keys=True,separators=(",",":")))


if __name__=="__main__":
    main()
