"""Prepare and verify a private overlay on the retained Pages tree. Never deploy.

The approved media must be supplied locally. The downloadable overlay only
contains the nine reviewed text files plus the new manifest. No authentication,
network access, arbitrary tree import, proposed case or confidential input.
"""
from __future__ import annotations

import argparse
from base64 import b64encode
from hashlib import file_digest
from pathlib import Path
import gzip
import json
import shutil

from apps.commerce.presentation import page
from wse.records import canonical, decode_json, digest

REPO = Path(__file__).resolve().parents[1]
BASE = "742873c92f72c16935ff8c1ca4f59574d3b219d9"
STAMP = "217f4601f9d8118d80810512279108407107802a1e24fd6f2a2468d68b3f2010"
MANIFEST = "site-manifest.json"
LANG = ("index.html", "zh-Hant.html")
EDITED = {"index.html"} | {f"{p}/{lang}" for p in ("treasury","atlas","reviews") for lang in LANG}
NEW = {"commerce/"+name for name in LANG}
PRIVATE = EDITED | NEW
EDITION = REPO / "research/commerce/record/edition.json"


def check(test, message):
    if not test:
        raise ValueError(message)


def once(s, old, new):
    check(s.count(old)==1, f"Expected a unique reviewed insertion point {old[:45]}")
    return s.replace(old, new)


def landing(s):
    intro = ('A supplier changes the part or the payee. Does yesterday’s approval still count? '
             'World Standards Engine is a decision model. It checks your proposal against the rules '
             'and records you supply, then shows what still holds and who needs to act.')
    s=once(s,intro,
        'The buyer has changed who will use the equipment. Can you still ship it? '
        'World Standards Engine checks a proposed decision against the rules and records you supply. '
        'See what still holds, what must pause and who can decide.')
    s=once(s,'供應商換了零件或收款人，原先的核准還有效嗎？World Standards Engine 是決策模型，依據你提供的規則與紀錄，列出仍然有效的佐證、待補的資料和下一位負責人。',
           '買方換了設備的最終使用者，還能出貨嗎？World Standards Engine 是決策模型，依據你提供的規則與紀錄，指出哪些結論仍然有效、哪些行動須暫停，以及誰有權決定。')
    s=once(s,'<div class="first-steps">','''<div class="first-steps">
        <a id="chip-study" href="commerce/" data-zh="輝達出口研究">NVIDIA study</a>
        <a id="funding-review" href="commerce/#finance" data-zh="融資審查">Financing</a>''')
    s=once(s,'<a data-review="capacity"','''<a id="issuer-case" href="commerce/#lease" data-zh="只差一天，首期還本日會變嗎？">Can a single day move the first repayment?</a>
    <a data-review="capacity"''')
    s=once(s,'$("#payee-review").href =','''const researchFile = "commerce/" + t("", "zh-Hant.html");
    $("#chip-study").href = researchFile;
    $("#funding-review").href = researchFile + "#finance";
    $("#issuer-case").href = researchFile + "#lease";
    $("#payee-review").href =''')
    return s


def secondary(name,s):
    section,lang=name.split("/")
    zh=lang==LANG[1]
    route="../commerce/"+(lang if zh else "")
    def link(anchor,en,tc):
        return f'<a href="{route}{anchor}">{tc if zh else en}</a>'
    if section=="atlas":
        start='<div class="jump">'
        entry=link("#ecosystem","Commerce diagrams","商務圖解")
    elif section=="reviews":
        start='<div class="start">'
        entry=link("","NVIDIA export study →","輝達出口研究 →")+"\n        "+link("#review","Check an order →","覆核一筆訂單 →")
    elif section=="treasury":
        start='<footer>'
        a,b=s.split(start)
        token='<div class="actions">'
        return a+start+once(b,token,token+"\n      "+link("#finance","Check two loans together","合併覆核兩筆融資"))
    else:
        raise ValueError("Unexpected landing page")
    return once(s,start,start+"\n      "+entry)


def file_hash(path):
    check(path.is_file() and not path.is_symlink(),"Expected regular file "+str(path))
    with path.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()


def inventory(root):
    files=set()
    for f in root.rglob("*"):
        check(not f.is_symlink(),"No links in a prepared tree")
        if f.is_dir():
            continue
        check(f.is_file(),"Unsupported filesystem object")
        files.add(f.relative_to(root).as_posix())
    return files


def verify(folder, original=False, overlay=False):
    check(not folder.is_symlink(),"Expected a directory")
    p=folder/MANIFEST
    actual=file_hash(p)
    if original:
        check(actual==STAMP,"Unrecognized Pages snapshot")
    doc=decode_json(p.read_bytes())
    items=doc["files"]
    wanted=PRIVATE if overlay else set(items)
    check(wanted|{MANIFEST}==inventory(folder),"Unexpected website inventory")
    check(doc["artifactId"]==digest(canonical(items)),"Unexpected website identifier")
    if not original:
        check(doc.get("privateStudy",{}).get("networkDeployment") is False,"Missing private label")
    for k in sorted(wanted):
        check(file_hash(folder/k)==items[k],"Content changed "+k)
    return doc


def render(base,book):
    pin=json.loads(EDITION.read_text())
    check(len(book)<3_000_000 and digest(book)==pin["gzipSha256"],"Unrecognized precomputed cases")
    raw=gzip.decompress(book)
    check(digest(raw)==pin["jsonSha256"],"Archive content differs")
    b=json.loads(raw)
    check(b["counts"]==pin["counts"] and len(b["index"])==sum(b["counts"].values()),"Incomplete case archive")
    patch={}
    for name in sorted(EDITED):
        source=(base/name).read_text(encoding="utf-8")
        revised=landing(source) if name=="index.html" else secondary(name,source)
        patch[name]=revised.encode("utf-8")
    for lang,name in zip(("en","zh"),LANG,strict=True):
        patch["commerce/"+name]=page(book=b64encode(book).decode("ascii"),lang=lang,site=True)
    check(set(patch)==PRIVATE,"Only review the declared local pages")
    return patch


def stage(base,out,book,*,full=False):
    check(not out.exists() and not out.is_symlink() and not out.resolve().is_relative_to(base.resolve()),
          "Use a fresh, separate output directory")
    site=verify(base,original=True)
    old=site["files"].copy()
    files=render(base,book)
    check(not NEW.intersection(old) and EDITED.issubset(old),"Unexpected collision")
    site["privateStudy"]=dict(base=BASE,applicationSource=site["sourceCommit"],
        priorArtifact=site["artifactId"],networkDeployment=False,priorManifest=STAMP,
        archive=digest(book),edited=sorted(EDITED),added=sorted(NEW))
    site["routes"].append("/commerce/")
    hashes=site["files"]
    hashes.update({k:digest(v) for k,v in files.items()})
    site["artifactId"]=digest(canonical(hashes))
    check({k for k in old if hashes.get(k)!=old[k]}==EDITED,"Preservation failure")
    out.mkdir(parents=True)
    for name in sorted(hashes if full else files):
        target=out/name
        target.parent.mkdir(exist_ok=True,parents=True)
        if name in files:
            target.write_bytes(files[name])
        else:
            shutil.copyfile(base/name,target)
    (out/MANIFEST).write_bytes(canonical(site))
    check(verify(out,overlay=not full)==site,"Mismatch in prepared output")
    return dict(base=BASE,original=len(old),edition=len(hashes),unchanged=len(old)-len(EDITED),
                changed=sorted(EDITED),added=sorted(NEW),artifact=site["artifactId"],manifest=file_hash(out/MANIFEST),
                mode="private copy" if full else "private overlay")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base",type=Path)
    parser.add_argument("out",type=Path)
    parser.add_argument("--book",type=Path,required=True)
    parser.add_argument("--full",action="store_true")
    a=parser.parse_args()
    print(json.dumps(stage(a.base,a.out,a.book.read_bytes(),full=a.full),indent=2))


if __name__=="__main__":
    main()
