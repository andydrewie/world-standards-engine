"""Compare a later score semantically, preserving the full frozen first run."""
import argparse
import json
from pathlib import Path
import score

HERE=Path(__file__).resolve().parent
PIN='a84e3f437a2b52eefd014e87008d11384b54399fa83e6f7e47d1fdb078ba704d'


def compare(new):
    manifest=HERE/'first.sha256'
    score.require(score.digest(manifest.read_bytes())==PIN,'first-run lock')
    for row in manifest.read_text().splitlines():
        pin,name=row.split('  ')
        score.require(score.digest((HERE/name).read_bytes())==pin,'first-run data changed')
    old=json.loads((HERE/'first.json').read_text())
    result={}
    for name in ('worksheet','prior','candidate'):
        old_raw=old[name].pop('captures')
        new_raw=new[name].pop('captures')
        score.require(set(old_raw)==set(new_raw),'changed file population')
        result[name]=sum(new_raw[k]!=v for k,v in old_raw.items())
    for obj in (old,new):
        obj.pop('differentPriorFiles')
    if not score.equal(old,new):
        for name in ('worksheet','prior','candidate'):
            print(name,new[name]['overall'],new[name]['issues'])
        raise ValueError('graded results changed, retain the later run separately')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument('--root',type=Path)
    group.add_argument('--later',type=Path)
    args=p.parse_args()
    data=score.study(args.root.resolve()) if args.root else json.loads(args.later.read_text())
    print('Source differences from original protocol and prior procedure',data['differentPriorFiles'])
    print('Same scored fields and failures. File response changes by method',compare(data))
