"""Inspect static paths, mobile reflow, responsive vector assets and printable text.

Reading pages are script-free. Only allow files in the generated library.
Interactive player logic and its JSON are independently tested by browser.py.
"""
from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from urllib.parse import urlsplit,unquote

from lxml import html

from operations.commerce_library import (
    LANG, PAPER, PROHIBITED, base, chapter, chapters, html_path, require, ATLAS,
)

WORKBENCH={"history","service","continuation","objection","companies","wire","trial"}


def inspect(out):
    out=out.resolve()
    links=[]
    counts=Counter()
    ids={}
    for path in sorted(out.rglob("*")):
        require(not path.is_symlink(),str(path))
        if path.suffix!=".html":
            continue
        if path.parent==out and path.name.startswith("workbench-"):
            counts["players"]+=1
            ids[path]=WORKBENCH
            continue
        standalone=path.name.startswith("reading-")
        parsed=html.fromstring(path.read_bytes())
        require(parsed.xpath("//head/meta[@http-equiv='Content-Security-Policy']"),str(path))
        require(parsed.xpath("//main/article/h1"),str(path))
        require(not parsed.xpath("//picture[not(.//img) or not(.//source)]"),str(path))
        names=parsed.xpath("//@id")
        require(len(names)==len(set(names)),str(path))
        ids[path]=set(names)
        counts["html"]+=1
        for tag in parsed.iter():
            if not isinstance(tag.tag,str):
                continue
            require(tag.tag not in PROHIBITED-{"meta","link","style"},str(path)+":"+tag.tag)
            for key in tag.attrib:
                require(not key.lower().startswith("on"),str(path))
            for key in ("href","src","srcset"):
                u=tag.get(key)
                if not u:
                    continue
                if u.startswith("data:"):
                    require((tag.tag=="link" and u=="data:,") or
                            (tag.tag in {"img","source"} and u.startswith("data:image/svg+xml;base64,")),str(path))
                    counts["embedded"]+=tag.tag!="link"
                    continue
                bits=urlsplit(u)
                if bits.scheme:
                    require(tag.tag=="a" and bits.scheme in {"https","http"} and bits.netloc,tag.tag+u)
                    counts["references"]+=1
                    continue
                require(not bits.netloc and not bits.query and not bits.path.startswith("/"),u)
                if standalone:
                    require(not bits.path,path.name+": "+u)
                target=(path.parent/unquote(bits.path)).resolve() if bits.path else path
                require(target.is_relative_to(out) and target.is_file(),f"{path}: {u}")
                counts["paths"]+=1
                if bits.fragment:
                    links.append((path,target,unquote(bits.fragment)))
    for path,t,frag in links:
        require(frag in ids.get(t,()),f"{path}: {t}#{frag}")
    counts["fragments"]=len(links)
    require(counts["players"]==2 and counts["embedded"]>24,dict(counts))
    return dict(counts)


SCREEN=r"""async function(){
 await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
 await document.fonts.ready;
 await Promise.all(Array.from(document.querySelectorAll("img")).map(im=>im.decode()));
 const wide=document.documentElement.scrollWidth-innerWidth;
 const fail=[];
 if(wide>1)fail.push("body +"+wide);
 const byTag=tag=>Array.from(document.querySelectorAll(tag));
 for(const e of byTag("pre,h1,h2,h3,h4,article,table,th,td,p,li,summary,main,.bar,aside")){
    const b=e.getBoundingClientRect();
    if(!b.width)continue;
    const x=e.scrollWidth-e.clientWidth;
    if(b.left<-1||b.right>innerWidth+1||x>2)
     fail.push(e.tagName+":"+Math.round(b.width)+"+"+Math.round(x)+":"+e.textContent.slice(0,30));
 }
 for(const el of byTag("picture")){
   const im=el.querySelector("img");
   const src=el.querySelector("source");
   const chosen=matchMedia(src.media).matches ? src.srcset : im.src;
   if(!im.naturalWidth || im.currentSrc!==new URL(chosen,location.href).href || !im.alt)
      fail.push("art "+im.alt.slice(0,50));
 }
 if(innerWidth<=680){
   for(const el of byTag("table.stack")){
     if(getComputedStyle(el.querySelector("thead")).display!=="none")fail.push("table heading");
     for(const td of el.querySelectorAll("td")){
       if(!td.querySelector(".cell-label")?.offsetWidth)fail.push("empty label "+td.textContent.slice(0,45));
     }
   }
 }
 return {fail: fail.slice(0,5), images:document.images.length, tables:byTag("table").length};
}"""


def launch(pw):
    opts={}
    if path:=os.environ.get("WSE_CHROMIUM_BIN"):
        opts["executable_path"]=path
    return pw.chromium.launch(headless=True,**opts)


def targets(full=False):
    paths={}
    for tw,lang in LANG.items():
        paths[base(tw)]="start-"+lang
        paths[Path("reading-"+lang+".html")]="single-"+lang
        for topic in (*PAPER,"README","VERIFY"):
            doc=chapter(topic,tw and topic!="VERIFY")
            paths[html_path(doc)]=doc.stem
        doc=ATLAS/("README.zh-Hant.md" if tw else "README.md")
        paths[html_path(doc)]="atlas-"+lang
    for path in chapters():
        if full or path.name.startswith("COMMERCE"):
            paths.setdefault(html_path(path),"")
    return paths


ORIGIN="http://127.0.0.1:9871/"


def confined(ctx,out,failed):
    # Playwright supplies these private files from memory. No server, sockets
    # or browser file-system permissions. Reject every other URL.
    def local(route):
        url=route.request.url
        path=(out/unquote(urlsplit(url).path.lstrip("/"))).resolve()
        if not url.startswith(ORIGIN) or not path.is_relative_to(out) or not path.is_file():
            failed.append(url)
            route.abort()
            return
        route.fulfill(path=str(path))
    ctx.route("**/*",local)


def render(out,full,images):
    from playwright.sync_api import sync_playwright
    counts=Counter()
    failures=[]
    offline=[]
    if images:
        images.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw:
        b=launch(pw)
        ctx=b.new_context(viewport={"width":320,"height":844})
        confined(ctx,out,offline)
        pg=ctx.new_page()
        pg.on("pageerror",lambda err:failures.append(str(err)))
        pg.on("console",lambda m:failures.append(m.text[:125]) if m.type=="error" else None)
        for path,key in targets(full).items():
            pg.goto(ORIGIN+str(path))
            for width in ((320,390,680,681,768,941,1120,1440) if key else (320,681,1440)):
                pg.set_viewport_size(dict(width=width,height=844))
                result=pg.evaluate("("+SCREEN+")()")
                counts["views"]+=1
                counts["tables"]+=result["tables"]
                counts["pictures"]+=result["images"]
                if result["fail"]:
                    failures.append([str(path),width,result["fail"]])
                if images and key and width in (390,1440):
                    pg.screenshot(path=images/f"{key}-{width}.png")
            if key:
                pg.set_viewport_size(dict(width=320,height=844))
                for idx in pg.locator("details.mobile-index").all():
                    idx.locator("summary").click()
                    a=idx.locator("a").first
                    fragment=a.get_attribute("href")
                    if fragment:
                        a.click()
                        require(unquote(pg.evaluate("location.hash"))==unquote(fragment),f"{path} toc")
                        counts["toc"]+=1
                pg.locator("footer a").last.click()
                require(pg.evaluate("location.hash")=="#top",f"{path} back")
            counts["pages"]+=1
        b.close()
    require(not offline,offline)
    require(not failures,(len(failures),failures[:20]))
    return dict(counts)


PRINT=r"""async id=>{
 const all=(selector,el=document)=>Array.from(el.querySelectorAll(selector));
 const art=document.getElementById(id);
 const refs=document.getElementById("references");
 const kept=new Set();
 const extra=new Map();
 const locators=refs.querySelector("ol");
 for(const a of all("a[href^='#']",art)){
   const target=document.getElementById(decodeURIComponent(a.hash.slice(1)));
   if(!target)throw new Error("unknown "+a.href);
   if(art.contains(target))continue;
   if(refs.contains(target)){
     kept.add(target.id);
   }else{
     const other=target.closest("article");
     if(!extra.has(other.id)){
       const li=document.createElement("li");
       li.id="see-"+other.id;
       li.append(other.querySelector("h1").textContent,document.createElement("br"),
                 other.querySelector(".source-note code").cloneNode(true));
       extra.set(other.id,li);
     }
     a.href="#"+extra.get(other.id).id;
   }
 }
 for(const li of all("li",locators))if(!kept.has(li.id))li.remove();
 for(const li of extra.values())locators.append(li);
 const stamp=art.querySelector(".print-stamp");
 stamp.textContent+="    /    2026.12.17";
 all("article").forEach(el=>{if(el!==art&&el!==refs)el.remove()});
 all("header,aside,footer,.source-note,.mobile-index").forEach(el=>el.remove());
 art.classList.remove("page-break");
 document.title=art.querySelector("h1").textContent+" · WSE";
 await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
 await document.fonts.ready;
 await Promise.all(all("img").map(im=>im.decode()));
 return {title:document.title,figures:document.images.length,
   segments: all("h1,h2,h3,p,li,th,td,pre").filter(el=>el.getClientRects().length &&
     !el.querySelector("li,p,pre")).map(el=>el.innerText).filter(Boolean),
   links:all("a[href^='http']").map(a=>a.href)};
}"""


def simplified(txt):
    import unicodedata
    return re.sub(r'[\s\u200b\u00ad\ufeff\u200d]+','',unicodedata.normalize("NFKC",txt))


def examine(path,meta):
    import pymupdf
    with pymupdf.open(path) as pdf:
        links=[]
        sizes=[]
        lengths=[]
        text=""
        drawing=0
        images=0
        small=[]
        for page in pdf:
            data=page.get_text("dict")
            images+=len(page.get_images())
            drawing+=len(page.get_drawings())
            for blk in data['blocks']:
                for line in blk.get('lines',[]):
                    for span in line['spans']:
                        if span['text'].strip():
                            require(page.rect.contains(span["bbox"]),(path.name,page.number,span))
                            require("\ufffd" not in span['text'] and "\0" not in span["text"],str(path))
                            sizes.append(round(span['size'],2))
                            if span["size"]<8:
                                small.append(span["text"][:18])
            for link in page.get_links():
                where=link.get("uri","")
                require(not where.startswith(("file:","http://127.","http://localhost")),(path,where))
                if where:
                    links.append(where)
            # Footers enter the text stream between the two halves of a split
            # paragraph. The CSS @page annotation is below the content region.
            value=simplified(page.get_text(clip=pymupdf.Rect(0,0,page.rect.width,page.rect.height-39)))
            lengths.append(len(value))
            text+=value
        misses=[]
        for item in meta["segments"]:
            norm=simplified(item)
            if norm not in text:
                misses.append(norm[:36])
        return dict(pages=len(pdf),symbols=len(text),bitmaps=images,vectors=drawing,
                    pagesWithFewCharacters=[i+1 for i,k in enumerate(lengths) if k<240],
                    bookmarks=len(pdf.get_toc()),minimumPoints=min(sizes),small=small[:6],
                    links=len(links),sought=len(meta["links"]),segments=len(meta["segments"]),
                    missingCount=len(misses),**({"missing":misses[:8]} if misses else {}),
                    sha256=sha256(path.read_bytes()).hexdigest())


def publish(out,pdfs):
    from playwright.sync_api import sync_playwright
    pdfs.mkdir(parents=True,exist_ok=False)
    checks={}
    failed=[]
    with sync_playwright() as pw:
        b=launch(pw)
        ctx=b.new_context(viewport={"width":1100,"height":980})
        confined(ctx,out,failed)
        pg=ctx.new_page()
        pg.emulate_media(media="print")
        for tw,lang in LANG.items():
            for i,stem in enumerate(["Executive","NVIDIA","Judgment"]):
                key=stem+"-"+lang
                path=pdfs/(key+".pdf")
                pg.goto(ORIGIN+f"reading-{lang}.html")
                meta=pg.evaluate("("+PRINT+")",f"part{i+1}")
                text=("內部研究" if tw else "Private research")
                name=(["決策摘要","輝達研究","制度判斷"] if tw else ["Executive assessment","NVIDIA study","Institutional judgment"])[i]
                footer=('<div style="width:100%;margin:0 18mm 6px;padding-top:7px;font-family:Arial,'
                        'sans-serif;font-size:12px;border-top:1px solid #cad3cc;color:#163936;'
                        'display:flex;justify-content:space-between"><span>WSE &nbsp; / &nbsp; '
                        +name+' &nbsp; / &nbsp; '+text+'</span><span><span class="pageNumber"></span>'
                        ' &nbsp; / &nbsp; <span class="totalPages"></span></span></div>')
                pg.pdf(path=str(path),print_background=True,prefer_css_page_size=True,
                       display_header_footer=True,footer_template=footer,header_template="<span></span>",
                       outline=True,tagged=True)
                checks[key]=examine(path,meta)
                print(key,json.dumps(checks[key],ensure_ascii=False),flush=True)
        b.close()
    require(not failed,failed)
    return checks


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--render",action="store_true",help="inspect actual browser layouts")
    parser.add_argument("--full",action="store_true",help="include every study and guide")
    parser.add_argument("--images",type=Path)
    parser.add_argument("--pdf",type=Path,help="write and examine printed copies in this new directory")
    args=parser.parse_args()
    out=args.folder.resolve()
    print(json.dumps(inspect(out)),flush=True)
    if args.render or args.full:
        print(json.dumps(render(out,args.full,args.images)),flush=True)
    if args.pdf:
        stats=publish(out,args.pdf.resolve())
        for name,info in stats.items():
            require(info["minimumPoints"]>=8.45 and info["missingCount"]==0 and
                    info["symbols"]>3000 and info["bitmaps"]==0 and info["vectors"]>50 and
                    info["pages"]>=3 and info["bookmarks"]>=3 and info["links"]>=info["sought"],
                    (name,info))


if __name__=="__main__":
    main()
