"""Optional online reinspection of the specified public primary links. No full originals retained."""
from inspect_primary import retrieve
from pathlib import Path
import csv,json,sys
capture='--first' in sys.argv
path=Path("sources.json")
if capture and path.exists():
    raise ValueError('Refusing to overwrite original metadata')
prior={} if capture else json.loads(path.read_text())
result={}
failed=False
for r in csv.DictReader(open('authorities.csv')):
    key=r['id']
    rec={}
    try:
        text=retrieve(key,rec)
        rec["termFound"]=any(r['pin'].lower() in t.lower() for t in text)
        if key.startswith("far"):
            rec["facChecked"]='2026-01' in text[0][:100] and '03/13/2026' in text[0][:100]
        if not rec["termFound"] or not rec.get("facChecked",True):
            print(key,'pin or date missing')
            failed=True
        result[key]=rec
        if not capture:
            if rec['normalized']!=prior[key]['normalized']:
                print(key,'changed text. Inspect original authority before use.')
                failed=True
            elif rec['sha256']!=prior[key]['sha256']:
                print(key,'dynamic bytes. Normalized main text matches')
    except Exception as e:
        failed=True
        print(key,'Failed',str(e))
if capture and not failed:
    path.write_text(json.dumps(result,indent=2)+'\n')
if failed:
    raise SystemExit(1)
