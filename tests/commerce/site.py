"""Exercise the assembled private website with *all* browser requests intercepted.
The virtual hosts stand for Pages and its pinned media directory. No request can
fall through to either one. Real media playback uses the separately matched local bytes.
"""
import argparse
from collections import Counter
from pathlib import Path
import mimetypes
import os
import re
from shutil import which
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright,expect

from operations.commerce_site import BASE,EDITED,NEW,check,verify

URL = "https://example.test/world-standards-engine/"
MEDIA = "https://raw.githubusercontent.com/andydrewie/world-standards-engine/2f3acec92609f35d71dc8c80beb7361215cf70f0/before/"
WIDTHS=(320,390,560,768,896,1024,1440)


def compare(base,folder):
    old=verify(base,original=True)
    fresh=verify(folder)
    check(fresh["privateStudy"]["base"]==BASE,"base mismatch")
    check(fresh["distribution"]==old["distribution"]==MEDIA,"media path was changed")
    check(fresh["distributionFiles"]==old["distributionFiles"],"media release differs")
    for path,sha in old["files"].items():
        check((fresh["files"][path]!=sha)==(path in EDITED),"edits outside allowlist "+path)
    check(set(fresh["files"])-set(old["files"])==NEW,"unexpected website route")
    check(fresh["routes"]==old["routes"]+["/commerce/"],"unexpected study route")
    # The player markup, including image payloads, must be identical.
    def player(root):
        text=(root/"index.html").read_text(encoding="utf-8")
        return text.split('<figure id="feature">',1)[1].split("</figure>",1)[0]
    check(player(base)==player(folder),"changed player")
    return fresh


def run(folder,manifest,pictures=None):
    problems=[]
    totals=Counter()
    played=set()
    if pictures:
        pictures.mkdir(parents=True,exist_ok=True)

    def serve(route):
        req=route.request
        parts=urlsplit(req.url)
        if req.url.startswith(MEDIA):
            f="before/"+parts.path.removeprefix(urlsplit(MEDIA).path)
        elif req.url.startswith(URL):
            f=parts.path.removeprefix(urlsplit(URL).path)
            if not f or f.endswith("/"):
                f+="index.html"
        else:
            f=None
        if f not in manifest["files"] or req.method!="GET":
            problems.append((req.method,req.url[:132]))
            route.abort()
            return
        file=folder/f
        mime=mimetypes.guess_type(f)[0] or "application/octet-stream"
        totals["requests"]+=1
        if f.endswith(".mp4"):
            # A bounded response keeps the test independent of remote video availability.
            n=file.stat().st_size
            reqrange=req.headers.get("range","bytes=0-")
            match=re.fullmatch(r"bytes=(\d+)-(\d*)",reqrange)
            check(match,"unknown video range "+reqrange)
            pos,end=match.groups()
            pos=int(pos)
            end=min(n-1,int(end) if end else n-1,pos+4_194_303)
            count=end-pos+1
            with file.open("rb") as stream:
                stream.seek(pos)
                body=stream.read(count)
            route.fulfill(status=206,headers={"Content-Range":f"bytes {pos}-{end}/{n}",
                           "Content-Length":str(count),"Accept-Ranges":"bytes","Access-Control-Allow-Origin":"*"},
                          body=body,content_type="video/mp4")
        else:
            route.fulfill(body=file.read_bytes(),content_type=mime)

    def page_fit(pg,lang,width,location):
        expect(pg.locator("html")).to_have_attribute("lang",lang)
        expect(pg.locator("h1").first).to_be_visible()
        excess=pg.evaluate("""async()=>{await document.fonts.ready;
        return document.documentElement.scrollWidth-innerWidth}""")
        if excess>1:
            problems.append((lang,width,location,excess))
        totals["views"]+=1
        if pictures and width in (320,390,1440):
            pg.screenshot(path=str(pictures/f"{lang}-{width}-{location}.png"))

    with sync_playwright() as pw:
        chrome=os.getenv("WSE_CHROMIUM_BIN") or which("chromium")
        browser=pw.chromium.launch(headless=True,executable_path=chrome)
        print("Chromium",browser.version,flush=True)
        for width in WIDTHS:
            ctx=browser.new_context(viewport={"width":width,"height":868},has_touch=width<=560,
                                    is_mobile=width<=560,service_workers="block")
            ctx.route("**/*",serve)
            pg=ctx.new_page()
            pg.set_default_timeout(15000)
            pg.on("pageerror",lambda e:problems.append(str(e)[:145]))
            for lang in ("en","zh-Hant"):
                tc=lang=="zh-Hant"
                suffix="zh-Hant.html" if tc else ""
                home=URL+"?lang="+lang
                pg.goto(home)
                page_fit(pg,lang,width,"opening")
                expect(pg.locator("#try-brief")).to_have_attribute("href","#executive")
                for key,path in (("payee-review","treasury/"),("find-case","reviews/"),("visual-atlas","atlas/"),
                                 ("chip-study","commerce/"),("issuer-case","commerce/"),("funding-review","commerce/")):
                    anchor={"issuer-case":"#lease","funding-review":"#finance"}.get(key,"")
                    expect(pg.locator("#"+key)).to_have_attribute("href",path+suffix+anchor)
                shape="portrait" if width<=560 else "landscape"
                name=shape+("-cmn" if tc else "")+".mp4"
                address=MEDIA+name
                film=pg.locator("#feature-film")
                expect(film).to_have_attribute("src",address)
                expect(pg.locator("#feature-film track")).to_have_attribute("srclang",lang)
                totals["editionChecks"]+=1
                if width in (390,1440):
                    pg.locator("#start-film").click()
                    pg.wait_for_function("""()=>{const v=document.querySelector('#feature-film');
                    return v.error || v.currentTime>0.2 && v.readyState>=2}""")
                    actual=film.evaluate("""v=>{v.pause();return [v.currentSrc,v.duration,v.videoWidth,v.videoHeight,
                              v.textTracks[0]?.cues?.length||0,v.error?.code||null]}""")
                    check(actual[0]==address and abs(actual[1]-59.4)<.1 and actual[4]>0
                          and [actual[2],actual[3]]==([1080,1920] if width==390 else [1920,1080]),str(actual))
                    played.add(name)
                pg.locator("#lang").press("Enter")
                other="" if tc else "zh-Hant.html"
                expect(pg.locator("#chip-study")).to_have_attribute("href","commerce/"+other)
                expect(pg.locator("#issuer-case")).to_have_attribute("href","commerce/"+other+"#lease")
                pg.locator("#lang").press("Enter")
                pg.locator("#chip-study").press("Enter")
                pg.wait_for_selector('[data-ready=brief]')
                page_fit(pg,lang,width,"brief")
                expect(pg.locator("#foot a")).to_have_attribute("href","../?lang=zh-Hant" if tc else "../")
                if width in (320,390,768,1440):
                    for start,selector,dest,ready in (
                          ("atlas/",".jump","#ecosystem","[data-plate=ecosystem]"),
                          ("treasury/","footer","#finance","#facility-result"),
                          ("reviews/",".start","#review","[data-ready=review]"),
                          ("","main","#lease","#terms-result")):
                        pg.goto(URL+start+suffix if start else home)
                        page_fit(pg,lang,width,start.rstrip("/") or "film")
                        pg.locator(selector+" a[href$='"+dest+"']").first.press("Enter")
                        pg.wait_for_selector(ready)
                        page_fit(pg,lang,width,"case-"+dest[1:])
            print(width,totals,flush=True)
            ctx.close()
        browser.close()
    check(len(played)==4,"missing decoded clips")
    if problems:
        raise ValueError(problems[:10])
    print("Local release only",totals,"decoded",sorted(played),flush=True)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("base",type=Path)
    ap.add_argument("stage",type=Path)
    ap.add_argument("--images",type=Path)
    args=ap.parse_args()
    run(args.stage,compare(args.base,args.stage),args.images)


if __name__=="__main__":
    main()
