"""Build a private, script-free research reader and two offline case players.

The originals stay in Git. No source is fetched. The printed edition uses the
same bilingual prose as the reflowable studies. Requires Pandoc and lxml.
"""
from __future__ import annotations

import argparse
from base64 import b64encode
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import gzip
from hashlib import sha256
from html import escape
import json
import os
from pathlib import Path
import posixpath
import re
import subprocess
from urllib.parse import quote, unquote, urlsplit

from lxml import etree, html
from apps.commerce.presentation import page

ROOT = Path(__file__).resolve().parents[1]
LIB = Path("research/commerce")
DESK = Path("apps/commerce")
ATLAS = Path("docs/atlas/commerce")
PAPER = ("ASSESSMENT","NVIDIA","JUDGMENT","ACCEPTANCE")
CSS = (ROOT/DESK/"reading.css").read_text()
LOGO = re.search("const logo=`(.*)`;", (ROOT/DESK/"desk.js").read_text())[1]
LANG = {True:"zh-Hant",False:"en"}
PROHIBITED = {"script","embed","object","iframe","video","audio","meta","base","form","link","input","style","button"}
CSP = ("default-src 'none'; base-uri 'none'; object-src 'none'; form-action 'none'; "
       "img-src 'self' data:; style-src 'self' 'unsafe-inline'; connect-src 'none'")
MAX_VIEW = 260_000


def require(check, why):
    if not check:
        raise ValueError(why)


def chosen(en, zh, tw):
    return zh if tw else en


def chapter(name, tw):
    return LIB/(name+(".zh-Hant" if tw and name!="ACCEPTANCE" else "")+".md")


def base(tw):
    return Path("zh-Hant.html" if tw else "index.html")


def html_path(path):
    return (Path("read")/path).with_suffix(".html")


def relative(basepath, outpath):
    return quote(posixpath.relpath(outpath,basepath.parent),safe="/.~-")


def lang_of(p):
    return "zh-Hant" in p.name or "摘要" in p.name


def body(node):
    return html.tostring(node,encoding="unicode",method="html",with_tail=False).replace("</source>","")


def title(node):
    head=node.xpath(".//h1")
    return (head[0].text_content() if head else "").strip()


def label(url, name, style=""):
    return f'<a class="{escape(style)}" href="{escape(str(url))}">{escape(name)}</a>'


def structure(tw, name, content, nav="", side="", embedded=False, footer="", csspath=""):
    css = f'<style>{CSS}</style>' if embedded else f'<link rel="stylesheet" href="{csspath}">'
    lang = LANG[tw]
    identity="World Standards Engine"
    primary,split,last=nav.rpartition('<a class="lang"')
    if split:
        nav='<span class="routes-nav">'+primary+'</span>'+split+last
    top=chosen("Back to the top","回到頁首",tw)
    back=label("#top",top)
    info=chosen("Private research · Synthetic transactions · No transaction authority",
                "內部研究｜交易資料均為虛構｜無交易權限",tw)
    return f"""<!doctype html>
<html lang="{lang}" id="top"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="referrer" content="no-referrer"><meta name="robots" content="noindex,nofollow">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>{escape(name)} · WSE</title><link rel="icon" href="data:,">{css}</head>
<body><header><div class="bar"><a href="#top" class="mark">{LOGO}<span>{identity}</span></a>
<nav>{nav}</nav></div></header>
<div class="layout bound"><main>{content}</main><aside>{side}</aside></div>
<footer><div class="bound"><nav>{footer}{back}</nav><p>{info}</p></div></footer>
</body></html>
"""


def pan(doc):
    # Read only the named UTF-8 file, with no filters or media expansion.
    args=["pandoc","--quiet","--sandbox","-f","gfm-tex_math_dollars","-t","html5","--wrap=none"]
    docdata=(ROOT/doc).read_bytes()
    b=subprocess.check_output(args,input=docdata)
    node=html.fragment_fromstring(b.decode(),create_parent="article")
    for el in node.iter(etree.Element):
        require(el.tag not in PROHIBITED, f"unexpected tag {el.tag} at {doc}")
        for attribute in el.attrib:
            require(not attribute.lower().startswith("on"),str(doc))
            require(attribute not in {"action","poster","srcdoc","ping","autofocus","formaction"},str(doc))
    for src in node.xpath('.//picture//source'):
        par=src.getparent()
        for child in reversed(list(src)):
            par.insert(par.index(src)+1, child)
        media=src.get("media","")
        if media.startswith("("):
            src.set("media","screen and "+media)
    if not title(node):
        h=html.Element("h1",id="title")
        h.text=doc.stem
        node.insert(0,h)
    # Stack wide rows in reading order under the corresponding column names.
    for tbl in node.xpath(".//table"):
        heads=[" ".join(cell.text_content().split()) for cell in tbl.xpath("./thead/tr[1]/*")]
        if len(heads)>=2:
            tbl.set("class","stack"+(" dense" if len(heads)>=5 else ""))
            for row in tbl.xpath("./tbody/tr"):
                cells=row.xpath("./td")
                require(len(cells)==len(heads),f"unequal table width in {doc}")
                for c, name in zip(cells,heads):
                    lab=html.Element("span",{"class":"cell-label"})
                    lab.text=name
                    lab.tail=c.text
                    c.text=None
                    c.insert(0,lab)
            for th in tbl.xpath("./thead/tr/th"):
                th.set("scope","col")
        else:
            tbl.set("class","flat")
    for el in node.xpath(".//a[@name]"):
        el.set("id",el.get("name"))
    for p in node.xpath("./p")[:2]:
        # Prose remains in print. Hide only the standalone link line.
        if len(p.xpath("./a"))>=2 and all(not (x or "").strip(" \n·|｜") for x in p.xpath("./text()")):
            p.set("class","no-print")
    for p in node.xpath("./h1/following-sibling::p[1]"):
        # Full-width spaces adjoining vertical bars overhang the shortest
        # mobile line in Traditional Chinese. Keep prose and dates together.
        for element in [p,*p.iterdescendants()]:
            for field in ("text","tail"):
                val=getattr(element,field)
                if val and "　｜　" in val:
                    setattr(element,field,val.replace("　｜　"," ｜ "))
    if doc in {chapter(name,lang_of(doc)) for name in PAPER}:
        for p in node.xpath("./p")[:2]:
            if p.text_content().startswith("World Standards Engine") and p.xpath("./strong") and "2026" in p.text_content():
                p.drop_tree()
            elif p.get("class")=="no-print":
                node.append(p)
    return doc,node


def chapters():
    dirs=[LIB,ATLAS]
    paths={p.relative_to(ROOT) for d in dirs for p in (ROOT/d).rglob("*.md")}
    paths.update(p.relative_to(ROOT) for p in (ROOT/"docs").glob("COMMERCE*.md"))
    paths.update([Path("docs/atlas/README.md"),Path("docs/atlas/README.zh-Hant.md")])
    return sorted(paths)


def locate(path, url):
    bits=urlsplit(url)
    if bits.scheme or bits.netloc:
        require(bits.scheme in {"https","http"} and bits.netloc,"unexpected URL "+url)
        return None, ""
    part=unquote(bits.path)
    require(not part.startswith("/") and not bits.query, f"ambiguous link in {path} {url}")
    rel=Path(posixpath.normpath(path.parent/part)) if part else path
    require(".." not in rel.parts and rel.parts and not rel.parts[0].startswith("."),f"unsafe link {url}")
    target=ROOT/rel
    require(target.exists() and target.resolve().is_relative_to(ROOT),f"broken {url} at {path}")
    return rel,unquote(bits.fragment)


def wrap_ids(node, prefix):
    for el in node.xpath(".//*[@id]"):
        el.set("id",prefix+el.get("id"))
    for el in node.xpath(".//*[@name]"):
        el.set("name",prefix+el.get("name"))


def toc(node,tw):
    hs = node.xpath("./h2[@id]")
    return entry_list([(h.get("id"), h.text_content().strip()) for h in hs])


def entry_list(items):
    if not items:
        return ""
    return '<ol>'+"".join("<li>"+label("#"+ident,text)+"</li>" for ident,text in items)+"</ol>"


def contents(node,tw,entries=None):
    text=chosen("Contents","本頁目錄",tw)
    h2=entries if entries is not None else toc(node,tw)
    if not h2:
        return ""
    tag=html.fragment_fromstring(f'<details class="mobile-index"><summary>{text}</summary>{h2}</details>')
    node.find(".//h1").addnext(tag)
    return '<p class="eyebrow">'+text+'</p>'+h2


def before(node,tw,desc=None):
    src=chosen("Private edition   ·   17 December 2026","內部研究版｜2026 年 12 月 17 日",tw)
    mark=html.Element("p",{"class":"eyebrow screen-only"})
    mark.text=desc or src
    node.insert(0,mark)


def image_uri(p):
    require(p.suffix==".svg" and p.is_relative_to("docs/atlas"),str(p))
    raw=(ROOT/p).read_bytes()
    require(not re.search(br'<(?:script|foreignObject|image)\b|onload\s*=|(?:xlink:)?href="(?!#)',raw,re.I),
            "Unexpected embedded SVG dependency "+str(p))
    return "data:image/svg+xml;base64,"+b64encode(raw).decode()


def write(out, path, content):
    f=out/path
    f.parent.mkdir(parents=True,exist_ok=True)
    if isinstance(content,str):
        content=content.encode()
    f.write_bytes(content)


def inline_pictures(node,doc):
    for el in node.xpath(".//*[@src or @srcset]"):
        attr="srcset" if el.get("srcset") else "src"
        img,_=locate(doc,el.get(attr))
        require(img is not None,str(doc))
        el.set(attr,image_uri(img))


def page_nav(dest,tw):
    t=lambda a,b:chosen(a,b,tw)
    return "".join(label(relative(dest,path),text,style) for path,text,style in (
        (base(tw),t("Home","首頁"),""),
        (html_path(chapter("ASSESSMENT",tw)), t("Brief","摘要"),""),
        (html_path(chapter("NVIDIA",tw)), t("Paper","輝達個案"),""),
        (Path("workbench-"+LANG[tw]+".html"), t("Try it","試用"),""),
        (html_path(ATLAS/("README.zh-Hant.md" if tw else "README.md")), t("Atlas","圖解"),""),
        (html_path(chapter("README",tw)), t("Library","研究索引"),""),
        (base(not tw),t("繁體中文","English"),"lang")))


def source_entry(rel):
    return Path("sources")/(sha256(str(rel).encode()).hexdigest()[:24]+".html")


def is_asset(rel):
    return rel.suffix in [".mmd",".svg",".xlsx"]


def source_card(out,rel,known,anchors):
    dest=source_entry(rel)
    is_dir=(ROOT/rel).is_dir()
    if is_dir:
        candidates=sorted((p for p in known if rel == p.parent))
        guide="".join("<li>"+label(relative(dest,html_path(p)),title(known[p]))+"</li>" for p in candidates)
        text=f"<p>Directory in the private source bundle · 私人原始檔目錄</p><ul>{guide}</ul>"
        command="git ls-tree HEAD "+str(rel)+"/"
    else:
        data=(ROOT/rel).read_bytes()
        command="git show HEAD:"+str(rel)
        text=f'<p>{len(data):,} bytes · SHA-256</p><pre>{sha256(data).hexdigest()}</pre>'
        if len(data)<=MAX_VIEW and rel.suffix not in (".xz",".gz",".pdf"):
            snippet=data.decode()
            if anchors:
                lines=snippet.splitlines(keepends=True)
                require(all(re.fullmatch("L[0-9]+",a) and 0<int(a[1:])<=len(lines)
                            for a in anchors),str(rel))
                text+="<pre>"+"".join(f'<span id="L{i}">{escape(line)}</span>'
                                        for i,line in enumerate(lines,1))+"</pre>"
                snippet=None
            elif rel.suffix==".json":
                try:
                    snippet=json.dumps(json.loads(snippet),ensure_ascii=False,indent=2)
                    text+="<p>Indented reading copy · 已排版的閱讀副本</p>"
                except ValueError:
                    pass
            if snippet is not None:
                text+="<pre>"+escape(snippet)+"</pre>"
        else:
            text+="<p>Inspect the complete record in the private checkout. 完整檔案收錄於私人原始碼套件。</p>"
    article=('<article><p class="eyebrow">Private Git bundle · 私人原始碼</p><h1>'+escape(str(rel))+
             '</h1><p>Inspect the original in the supplied revision. 請在隨附的版本查閱原件。</p><pre>'+
             escape(command)+'</pre>'+text+"</article>")
    write(out,dest,structure(False,rel.name,article,nav=page_nav(dest,False),csspath=relative(dest,Path("style.css"))))


def chosen_doc(rel,tw,known):
    if not (ROOT/rel).is_dir():
        return rel
    for name in (["README.zh-Hant.md","README.md"] if tw else ["README.md"]):
        if rel/name in known:
            return rel/name
    return rel


def transfer(node, doc, known, rels, assets):
    dest=html_path(doc)
    for el in node.xpath(".//*[@href or @src or @srcset]"):
        attr=next(a for a in ("href","src","srcset") if el.get(a))
        rel,frag=locate(doc,el.get(attr))
        if rel is None:
            require(el.tag=="a" and attr=="href",str(doc))
            continue
        rel=chosen_doc(rel,lang_of(doc),known)
        if rel in known:
            href=html_path(rel)
        elif is_asset(rel):
            href=Path("read")/rel
            assets.add(rel)
        else:
            href=source_entry(rel)
            rels.setdefault(rel,set())
            if frag:
                rels[rel].add(frag)
        path=relative(dest,href) if href!=dest else ""
        el.set(attr,(path + ("#"+quote(frag) if frag else "")) or "#top")


def attach_note(node,doc,tw):
    link=html.Element("p",{"class":"source-note"})
    link.text=chosen("Source in the private Git bundle","私人 Git 原始檔",tw)+" · "
    code=etree.SubElement(link,"code")
    code.text=str(doc)
    node.append(link)


def site(out,known):
    rels={}
    assets=set()
    write(out,Path("style.css"),CSS)
    for doc,original in known.items():
        tw=lang_of(doc)
        dest=html_path(doc)
        node=deepcopy(original)
        transfer(node,doc,known,rels,assets)
        side=contents(node,tw)
        before(node,tw)
        attach_note(node,doc,tw)
        write(out,dest,structure(tw,title(node),body(node),nav=page_nav(dest,tw),side=side,
                                  csspath=relative(dest,Path("style.css"))))
    for rel,anchors in sorted(rels.items()):
        source_card(out,rel,known,anchors)
    for rel in sorted(assets):
        require(rel.is_relative_to("docs/atlas") or rel.is_relative_to("docs/media") or
                rel.is_relative_to(LIB),str(rel))
        write(out,Path("read")/rel,(ROOT/rel).read_bytes())
    return dict(studies=len(known),sources=len(rels),originals=len(assets))


def front(out,tw):
    t=lambda en,zh:chosen(en,zh,tw)
    dest=base(tw)
    book="workbench-"+LANG[tw]+".html#"
    path=lambda x:str(html_path(chapter(x,tw)))
    slug=t("Verifiable global commerce","全球商務的決策查證")
    heading=t("When can the decision still change?","還來得及改變決定嗎？")
    lead=t("NVIDIA had reason to consider tighter controls before April 2025. "
           "What could anyone still change at that point? Follow the evidence to the last moment a person could act.",
           "在 2025 年 4 月之前，輝達已有理由考慮管制收緊的可能。當時還有哪些承諾可以改變？沿著證據和時間，找出最後能採取行動的時刻。")
    items=[
        (path("ASSESSMENT"),t("Start with the assessment","先讀決策摘要"),
         t("Three questions about exposure, diversion and the options still open.",
           "分開判斷財務曝險、轉運疑慮與仍可採取的行動。")),
        (book+"history",t("Replay the H20 decision","重播 H20 事件"),
         t("Choose a desk and a date. Separate an issuer’s knowledge from a later public disclosure.",
           "換個日期與查閱身分，看看公司當時知道什麼，外界又在哪一天才能得知。")),
        (book+"service",t("Test a $4 million order","檢查一筆 400 萬美元訂單"),
         t("Compare two fictional contracts with identical equipment use. Look for an unused right.",
           "兩份虛構合約有相同的設備使用紀錄。試著找出從未動用的權利。")),
    ]
    cards="".join('<li>'+label(h,title_)+'<p>'+explain+'</p></li>' for h,title_,explain in items)
    jump=[
        (path("NVIDIA"),t("Read the NVIDIA study","閱讀輝達研究全文")),
        (book+"companies",t("Trace a reported relationship","查閱企業關係與來源")),
        (book+"continuation",t("Test whether service ended","查明服務是否已結束")),
        (book+"objection",t("Follow an unresolved objection","追蹤未決異議")),
        (book+"wire",t("Compare notice and payment times","比對通知與匯款時間")),
        (book+"trial",t("Challenge the comparison","檢驗對照實驗")),
        (path("JUDGMENT"),t("What the project should become","這項工作值得繼續嗎？")),
        (path("README"),t("Browse research by role","依工作角色查閱研究")),
        ("read/research/commerce/ACCEPTANCE.html",t("See failures and limits","檢視失敗結果與限制（英文）")),
        ("read/research/commerce/VERIFY.html",t("Reproduce the checks","重現驗證步驟（英文）")),
        ("reading-"+LANG[tw]+".html",t("Save a single reading file","開啟單檔閱讀版"))]
    listing="<ul>"+"".join("<li>"+label(link,txt)+"</li>" for link,txt in jump)+"</ul>"
    caution=t("The interactive pages replay saved results. Use the supplied source to edit a transaction. "
              "All transactions are fictional. No action is authorized. External citations open only when selected.",
              "互動頁面重播已儲存的結果。需變更交易時，請用隨附原始碼在本機評估。交易皆屬虛構，沒有任何執行授權。只有選取外部引文才會連線。")
    src=t('h20-en','h20-zh')
    fig=t('Company notice and public disclosure occurred on different days.',
          '公司收到通知和對外揭露的日期不同。')
    art=f"""<picture><source media="screen and (max-width:760px)" srcset="read/{ATLAS}/{src}-small.svg">
<img src="read/{ATLAS}/{src}.svg" alt="{fig}"></picture>"""
    intro=t("Explore the evidence","查閱證據")
    content=f"""<article class="open"><p class="eyebrow">{slug}</p>
<h1>{heading}</h1><p class="lead">{lead}</p><ol class="routes">{cards}</ol>
{art}<div class="quick"><h2>{intro}</h2>{listing}</div><p class="source-note">{caution}</p></article>"""
    side=f'<p class="eyebrow">{intro}</p>'+listing.replace("<ul>","<ol>").replace("</ul>","</ol>")
    write(out,dest,structure(tw,heading,content,nav=page_nav(dest,tw),side=side,csspath="style.css"))


def reading(out,known,tw):
    # One file opens on a phone, with no sibling files or remote assets.
    # Preserve local citations by giving each a locator in the Git source.
    t=lambda en,zh:chosen(en,zh,tw)
    docs=[chapter(p,tw) for p in PAPER]
    short=[t("Brief","決策摘要"),t("NVIDIA","輝達"),t("Judgment","研究方向"),t("Limits","限制（英）")]
    index={doc:f"part{i+1}" for i,doc in enumerate(docs)}
    refs={}
    tables=[]
    parts=[]
    for i,(doc,root) in enumerate(index.items()):
        node=deepcopy(known[doc])
        node.set("id",root)
        node.set("lang",LANG[lang_of(doc)])
        node.set("class","page-break" if i else "opening")
        inline_pictures(node,doc)
        wrap_ids(node,root+"-")
        for p in node.xpath("./p[@class='no-print']")[:1]:
            p.drop_tree()
        for el in node.xpath(".//a[@href]"):
            rel,frag=locate(doc,el.get("href"))
            if rel is None:
                continue
            rel=chosen_doc(rel,tw,known)
            if rel in index:
                href="#"+index[rel]+("-"+quote(frag) if frag else "")
            else:
                key=(rel,frag)
                if key not in refs:
                    refs[key]=f"ref{len(refs)+1}"
                href="#"+refs[key]
            el.set("href",href)
        before(node,tw,t("Private edition · 17 Dec 2026","內部研究版｜2026 年 12 月 17 日")+"   ·   "+short[i])
        added=html.Element("p",{"class":"print-stamp"})
        added.text="WSE   /   "+t("Verifiable global commerce","全球商務的決策查證")+"   /   "+short[i]
        node.insert(0,added)
        parttoc=contents(node,tw)
        if parttoc:
            tables.append(f"<li><details{' open' if not i else ''}><summary>{short[i]}</summary>{toc(node,tw)}</details></li>")
        attach_note(node,doc,tw)
        parts.append(body(node))
    hdr=t("Where to check the source","追溯研究出處")
    explain=t("Internal citations point to the following paths in the private Git bundle. "
              "In the complete offline library, open the corresponding study under Research. "
              "Public references link to their publishers.",
              "書中的研究引文可按下列路徑查閱私人 Git 原始檔。完整離線版的研究索引可開啟各篇研究。外部引文連至原發布機構。")
    locator=[]
    for (rel,frag),key in refs.items():
        caption=(escape(title(known[rel])) if rel in known else escape(rel.name))
        location=escape(str(rel)+("#"+frag if frag else ""))
        locator.append(f'<li id="{key}" tabindex="-1">{caption}<br><code>{location}</code></li>')
    parts.append(f"""<article class="page-break" id="references"><h1>{hdr}</h1><p>{explain}</p>
<ol class="crossref">{"".join(locator)}</ol></article>""")
    nav="".join(label("#"+root,s) for root,s in zip(index.values(),short))+label("#references",t("Sources","出處"),"lang")
    side='<p class="eyebrow">'+t("In this edition","本書目錄")+'</p><ol class="booknav">'+"".join(tables)+'</ol>'
    name=t("Before committing capital","在資金投入之前")
    write(out,Path("reading-"+LANG[tw]+".html"),
          structure(tw,name,"".join(parts),nav=nav,side=side,embedded=True,footer=nav))


def build(out,book):
    out=out.resolve()
    require(not out.is_relative_to(ROOT) and not out.exists(),"Use an unused output directory outside the private checkout")
    pin=json.loads((ROOT/LIB/"record/edition.json").read_text())
    packed=book.read_bytes()
    require(sha256(packed).hexdigest()==pin["gzipSha256"] and
            sha256(gzip.decompress(packed)).hexdigest()==pin["jsonSha256"],"Replay edition mismatch")
    with ThreadPoolExecutor(max_workers=min(4,os.cpu_count() or 1)) as pool:
        known=dict(pool.map(pan,chapters()))
    counts=site(out,known)
    for tw in (False,True):
        write(out,Path("workbench-"+LANG[tw]+".html"),
              page(book=b64encode(packed).decode("ascii"),lang="zh" if tw else "en"))
        front(out,tw)
        reading(out,known,tw)
    return counts


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--book",type=Path,required=True)
    params=cli.parse_args()
    print(json.dumps(build(params.out,params.book),sort_keys=True))
