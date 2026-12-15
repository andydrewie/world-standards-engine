"""Record synthetic originals, counterfactuals and dated comparisons. No site or external service."""
from pathlib import Path
import sys
from copy import deepcopy
from hashlib import sha256
import json

from apps.treasury import lab
from wse import treasury as t, treasury_recheck as compare, transfer_review
from wse.records import ROOT, canonical, load
from wse.treasury_examples import example

BASE = None

def save(name, data):
    path=BASE/f"{name}.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)+'\n')

def capture(key, data):
    before = canonical(data)
    record=t.evaluate(data)
    assert record == t.evaluate(deepcopy(data))
    assert canonical(data)==before
    assert record['requestSha256']==sha256(before).hexdigest()
    assert not any(record['permissions'].values()) and not any(record['base']['permissions'].values())
    assert record['digest']==t.sha({k:v for k,v in record.items() if k!='digest'})
    assert record['followUp']['historicalOnly']==record['historicalOnly']
    save(key+'.request', data)
    save(key+'.result', record)
    return record

def main():
    all_views={}
    for key in t.SAMPLES:
        all_views[key]=capture(key, example(key))
    launch=lab.present(example('limit'))
    for option in launch['alternatives']:
        key=option['id']
        new=lab.request(dict(op="terms",input=launch["input"],digest=launch["result"]["digest"],fields=option["fields"]))
        all_views[key]=capture(key,new["input"])
        assert all_views[key]==new['result']
    past=example('limit')
    past['request']['cutoff']='2026-12-14'
    all_views['history']=capture('history', past)
    assert all_views['history']['status']=='human-review' and all_views['history']['handoff']=='reassess'
    assert all_views['limit']==load(ROOT/'runs/treasury/limit.json')
    keys=['initial','change','limit','cap','original-amount','seller','renewed','conflict','withdrawn','history']
    assert set(all_views)==set(keys)
    print('Cutoff   Hand off                  Open  Hold Task')
    for k in keys:
        r=all_views[k]
        a=r["base"]["native"]
        print(r["cutoff"],k.ljust(16),r["handoff"].ljust(14),len(r['open']),len(r['blocking']),len(r['followUp']['matters']))
        assert len(r['checks'])==12==len(a['findings'])
        assert not r['manualSources']
    s=load(ROOT/'cases/treasury/register.json')
    save('register',s)
    for day in ['16','17']:
        r=compare.recheck(launch['input'],launch['result'],'2026-12-'+day,s)
        assert r['handoff']==('hold-proposal' if day=='16' else 'reassess')
        save('receipt.'+day, r)
    for kind in ['lot','capacity']:
        folder=ROOT/'research/treasury/transfer'
        items=[load(folder/(kind+f"-{i}.json")) for i in [15,16,17]]
        for i in [0,1]:
            result=transfer_review.compare(items[i],items[i+1])
            assert not any(result['current']['permissions'].values())
            save(f"{kind}.{15+i}-{16+i}",result)
    files=sorted(BASE.glob('*.json'))
    assert len(files)==27
    (BASE/'SHA256SUMS').write_text(''.join(sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in files))

if __name__=='__main__':
    if not __debug__ or len(sys.argv)!=2:
        raise SystemExit('Run with assertions enabled. Provide a new output directory.')
    BASE=Path(sys.argv[1]).resolve()
    if BASE.is_relative_to(ROOT):
        raise SystemExit('Choose a new output outside the repository.')
    BASE.mkdir(parents=True,exist_ok=False)
    main()
