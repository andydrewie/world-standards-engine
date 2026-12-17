"""Check the selected private receipt set offline. No downloads, registration, or hardware access."""
import hashlib, json, re, subprocess, sys
from pathlib import Path
from lxml import etree, html

XML_PARTS=("748.5","748.9","748.10","748.11","Supplement No. 1 to Part 748","Supplement No. 3 to Part 748")
def digest(b): return hashlib.sha256(b).hexdigest()
def norm(x): return " ".join(x.split())
def extract(raw,kind):
    if kind=="pdf":
        text=subprocess.check_output(["pdftotext","-layout","-","-"],input=raw).decode()
        return {str(i): norm(t) for i,t in enumerate(text.split("\f"),1)}
    if kind=="html":
        t=html.fromstring(raw.decode())
        for v in t.xpath('//script|//style|//noscript'):v.drop_tree()
        return {"body":norm(t.text_content())}
    if kind=="xml":
        t=etree.fromstring(raw, parser=etree.XMLParser(resolve_entities=False, no_network=True))
        parts={}
        for n in XML_PARTS:
            item,=t.xpath('//*[@N=$n]',n=n)
            parts[n]=norm(" ".join(item.itertext()))
        return parts
    if kind=="json":
        title,=(i for i in json.loads(raw)["titles"] if i["number"]==15)
        if title['up_to_date_as_of']!='2026-12-15': raise ValueError('version')
        return {"title-15":json.dumps(title,sort_keys=True)}
    raise ValueError(kind)

def check(manifest,root):
    seen=set()
    checked=0
    sets=[]
    for row in manifest["receipts"]:
        key=row["key"]
        if not re.fullmatch('[a-z0-9]+',key) or key in seen:raise ValueError(key)
        seen.add(key)
        raw=(root/key).read_bytes()
        if digest(raw)!=row["sha256"] or len(raw)!=row["bytes"]:raise ValueError("source "+key)
        pages=extract(raw,row["kind"])
        for span in row["spans"]:
            p=pages[span["unit"]]
            i,j=span["start"],span["end"]
            if not 0<=i<j<=len(p) or digest(p[i:j].encode())!=span["sha256"]:raise ValueError("span "+key)
            checked+=1
        if row["kind"]=="xml":sets.append(tuple(pages[n] for n in XML_PARTS))
    if len(sets)!=7 or len(set(sets))!=1:raise ValueError("role and support-document text varied")
    print(f'{len(seen)} original bodies, {checked} fingerprints, {len(sets)} snapshots with matching text in {len(XML_PARTS)} sections or supplements')

if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit('python verify.py RECEIPT_DIRECTORY')
    check(json.loads(Path(__file__).with_name("sources.json").read_text()),Path(sys.argv[1]))
