"""Offline replay of the reference plus exact byte and cached workbook checks. No external packages."""
import csv,hashlib,json,sys,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
from reference import inputs,comparisons,replay,probes

def check(flag,text):
    if not flag: raise ValueError(text)

def load(file):
    return json.loads(Path(file).read_text())

def sheet(file,index):
    with zipfile.ZipFile(file) as z:
        check(not any(s.startswith("xl/externalLinks/") or s.endswith('vbaProject.bin') for s in z.namelist()),'External or macro content')
        page=ET.fromstring(z.read(f'xl/worksheets/sheet{index}.xml'))
        check(page.find('{*}sheetProtection') is not None, 'Expected protected formulas')
        strings=[''.join(el.itertext()) for el in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        out={}
        for x in page.findall('.//{*}c'):
            value=x.findtext('{*}v')
            if value is not None:
                if x.get('t')=='s': value=strings[int(value)]
                out[x.get('r')]=value
        return out,len(page.findall('.//{*}f'))

def main():
    for file in ['manifest.sha256','design.sha256','handoff.sha256','desk.sha256']:
        for line in Path(file).read_text().splitlines():
            digest,name=line.split()
            check(hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest,'Hash drift '+name)
    es,rs,labels=inputs()
    base,data=comparisons(es,rs,labels)
    result=load('summary.json')
    for key,val in base.items(): check(result[key]==val,key)
    ledger,n=sheet("Register.xlsx",2)
    reviewed,m=sheet("Register.xlsx",3)
    check(n+m==result['formula_cells']==1216,'Unexpected formula count')
    for i,row in enumerate(es,2):
        check(tuple(ledger[c+str(i)] for c in 'ABCDEFGHIJ')==tuple(map(str,row)),'Event '+str(i))
    with open('outcomes.csv',newline='') as log:
        saved=list(csv.DictReader(log))
    check(len(saved)==len(data)==len(rs)==29,'Review count')
    for i,(r,original,expected) in enumerate(zip(rs,data,saved),2):
        check(tuple(reviewed[c+str(i)] for c in 'ABCDEFGHI')==tuple(map(str,r)),'Review '+r.id)
        actual=replay(es,r)[0]
        check(tuple(reviewed[c+str(i)] for c in 'KLMNOPQRT')==tuple(map(str,actual)),'Cached state '+r.id)
        check(actual.code==labels[r.id],'Label '+r.id)
        check(dict({k:str(v) for k,v in original.items()},sheet=actual.code)==expected,'Outcome '+r.id)
    checks=list(probes(es,rs))
    check(len(checks)==len(result['probes'])==12,'Probes')
    for i,(name,altered,r,want) in enumerate(checks):
        closed=sheet('Probes.xlsx',3+2*i)[0]['T2']
        check(closed==replay(altered,r)[0].code==want==result['probes'][i]['review'],name)
    for i,test in enumerate(load('desk.json')):
        tab=sheet('Intake.xlsx',6+i)[0]
        check([tab['K31'],tab['K32']]==test['b10_b11']==test['want'],test['scenario'])
        check(all(tab['K'+str(j)]==labels[r.id] for j,r in enumerate(rs,2)),'Prior intake')
    check([(p['sheet'],p['direct']) for p in load('handoff.json')[:-1]]==[(c,c) for c in ['OK','OK','N','OK','STOP']], 'Known workflow failures')
    with open('authorities.csv',newline='') as stream:
        sources={r['id'] for r in csv.DictReader(stream)}
    raw=load('sources.json')
    check(sources==set(raw) and len(sources)==15 and all(r['status']==200 and r['termFound'] and len(r['sha256'])==64 for r in raw.values()),'Source ledger')
    check(124*29==3596 and 125*29==3625,'Overhead illustration')
    print('Source metadata and pins OK. 29 handwritten reviews, 232 state values, 12 probes and five queue variants matched saved outputs.')
    print('Two deliberate incorrect referrals from missing handoff preserved. Offline checks neither refresh sources nor recalculate the XLSX files.')
if __name__=='__main__':
    main()
