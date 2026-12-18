"""Additional descriptive narrowing after observing the paired result. No causal labels."""
from collections import defaultdict
from datetime import date
from pathlib import Path
import json
import sys

sys.dont_write_bytecode = True
from challenge import TRIAL, digest, name, read_originals, require


def classify(changed, records):
    eligible = defaultdict(list)
    expired, other = [], []
    for i in changed:
        code = name(i, 'D')
        q, when, actor, arm = records[code]
        require(arm == 'D', 'condition')
        option = q['optionThrough']
        require(option is not None, 'classify missing date separately')
        if actor != 'exporter':
            other.append(code)
        elif when > option:
            expired.append(code)
        else:
            margin = (date.fromisoformat(option) - date.fromisoformat(when)).days
            eligible[digest(q)].append((code, margin))
    return dict(allChanged=len(changed), otherActor=other, exporterAfterOpportunity=expired,
                exporterAppearances=sum(map(len, eligible.values())),
                distinctExporterPackets=len(eligible),
                earlierThanLastDay=sum(any(m > 0 for _, m in group) for group in eligible.values()),
                observations=[dict(packet=k, cases=[n for n, _ in z], daysLeft=[m for _, m in z])
                              for k, z in eligible.items()])


def run(paired):
    rows, _ = read_originals()
    sys.path.insert(0, str(TRIAL))
    import deck
    records = {r['id']: r['input'] for r in deck.cases()}
    for key, args in records.items():
        require(digest(args) == rows[key]['inputSha256'], 'packet changed')
    return {str(case['calendarDays']): classify(case['changedRoutesVsC'], records)
            for case in paired['additional']['networkDelay']}


if __name__ == '__main__':
    data = run(json.loads(Path(__file__).with_name('paired.json').read_bytes()))
    print(json.dumps(data, indent=2))
