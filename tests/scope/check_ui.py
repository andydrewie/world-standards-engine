"""Browser exercise against the real loopback handler and the deployable reader."""
import argparse
from contextlib import contextmanager
from functools import partial
from io import BytesIO
from pathlib import Path
import os
from threading import Thread
from zipfile import ZipFile

from playwright.sync_api import sync_playwright, expect
from apps.scope.server import server
from tests.board.check_ui import serve, Reader
from tests.scope.test_source import make_pdf
from wse.records import ROOT, decode_json, load
from wse.scope import assess, export, reopen

INPUT=ROOT/"adapters/scope_xbrl/example.json"
BODY=(ROOT/"cases/scope/line4.txt").read_text()
TITLE="Training • 模擬 / 2026"
WAIT=20000


@contextmanager
def workspace():
    with server(0) as http:
        thread=Thread(target=http.serve_forever,daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{http.server_port}/"
        finally:
            http.shutdown()
            thread.join()


def ready(p):
    expect(p.locator("#activity")).to_be_empty(timeout=WAIT)
    assert not p.locator("#notice").is_visible(),p.locator("#notice").inner_text()


def saved(p):
    p.wait_for_function('''() => /Saved in|已存於/.test(document.querySelector("#saved")?.textContent)''',timeout=WAIT)


def shot(p, directory, name):
    assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"),name
    if directory:
        directory.mkdir(parents=True,exist_ok=True)
        p.screenshot(path=directory/(name+".png"))


def take(p,id):
    with p.expect_download(timeout=WAIT) as received:
        p.locator("#"+id).click()
    ready(p)
    return received.value.path().read_bytes()


def upload(p,selector,name,body,mt="application/json"):
    p.locator(selector).set_input_files(dict(name=name,mimeType=mt,buffer=body))


def fresh(context,root,zh,directory):
    errors=[]
    def tab():
        p=context.new_page()
        p.set_default_timeout(WAIT)
        p.on("pageerror",lambda exc:errors.append(str(exc)))
        p.on("dialog",lambda d:d.accept())
        p.goto(root)
        p.wait_for_selector("#target, #packet, #clear-corrupt")
        ready(p)
        return p
    p=tab()
    suffix=("zh" if zh else "en")+"-"+str(p.viewport_size["width"])
    assert p.locator("#target input:not([name=metric])").evaluate_all("els=>els.every(e=>!e.value)")
    assert not any(s in p.locator("#target").inner_text() for s in ("TSMC","UMC"))
    shot(p,directory,"empty-"+suffix)
    p.locator("#start-evidence").focus()
    p.keyboard.press("Enter")
    expect(p.locator("#target [name=name]")).to_be_focused()
    p.evaluate("""() => {
        const status = document.querySelector('#activity')
        new MutationObserver(() => {
            if (status.textContent && document.querySelector('#work').inert)
                window.observedBusy = status.textContent
        }).observe(status, {childList:true})
    }""")
    p.locator("#assertion").set_input_files(INPUT)
    expect(p.locator("#target [name=amount]")).to_have_value("342.500",timeout=WAIT)
    ready(p)
    assert ("驗證" if zh else "Validating") in p.evaluate("window.observedBusy")
    expect(p.locator("#target [name=amount]")).to_be_disabled()
    for k,v in dict(name="Example Components Ltd",purpose="Internal review / 內部複核",party="Finance",cutoff="2026-04-01",preparer="Sample analyst / 編製人").items():
        p.locator(f"#target [name={k}]").fill(v)
    p.locator("#target [name=level]").select_option("reasonable")
    p.locator("#start-evidence").click()
    for k,v in dict(title=TITLE,version="lab-1",acquired="2026-04-01",known="2026-03-21",
                  reference="Training archive / training.pdf / p. 1"+("long-reference-"*24 if zh else "")).items():
        p.locator(f"#add [name={k}]").fill(v)
    upload(p,"#document","scan.pdf",make_pdf(""),"application/pdf")
    p.locator("#extract").click()
    expect(p.locator("#notice")).to_contain_text("可" if zh else "text")
    if zh:
        p.locator("#document").set_input_files([])
        p.locator("#add textarea").fill(BODY)
    else:
        evidence=make_pdf(BODY.replace("•","-").replace("·","-"))
        if directory:
            (directory/"training.pdf").write_bytes(evidence)
        upload(p,"#document","training.pdf",evidence,"application/pdf")
    p.locator("#extract").click()
    expect(p.locator("[data-field=metric]")).to_be_visible(timeout=WAIT)
    ready(p)
    assert p.locator("[data-review=accepted][aria-pressed=true]").count()==0
    for key in ["issued","provider","metric","amount","unit","period","direct","procedure","criteria","level","entity","population"]:
        field=p.locator(f"[data-field={key}]")
        if key in ("entity","population"):
            field.locator("[name=mapping]").select_option("same")
            field.locator("[name=note]").fill("Synthetic registry and line list / 模擬對照資料")
        if key=="amount":
            field.locator("[data-review=rejected]").click()
            field.locator("[data-review=unresolved]").click()
        field.locator("[data-review=accepted]").click()
        expect(field.locator("[data-review=accepted]")).to_have_attribute("aria-pressed","true")
    p.locator("[data-field=amount]").evaluate("e=>e.scrollIntoView({block:'center'})")
    shot(p,directory,"passage-"+suffix)
    saved(p)
    p.reload()
    expect(p.locator("[data-field=amount] [data-review=accepted]")).to_have_attribute("aria-pressed","true")
    p.locator("#compare").click()
    p.locator("#assess").click()
    expect(p.locator(".outcome.match")).to_be_visible(timeout=WAIT)
    ready(p)
    expect(p.locator(".terms")).to_contain_text("待釐清" if zh else "Unresolved")
    p.locator("[data-facet=amount]").focus()
    p.keyboard.press("Enter")
    expect(p.locator("#inspection")).to_contain_text("342.500")
    p.evaluate("window.scrollTo(0,0)")
    shot(p,directory,"fresh-"+suffix)
    data=take(p,"packet")
    packet=reopen(decode_json(data))
    assert packet==assess(packet["versions"][0]["draft"])
    assert take(p,"brief")==export(packet,1,"zh-Hant" if zh else "en")
    with ZipFile(BytesIO(take(p,"xbrl"))) as z:
        report=decode_json(z.read("review.json"))["facts"]
        assert report["technical-1"]["value"]=="match" and report["reliance-1"]["value"]=="unresolved"
        assert report["scope1"]["value"]=="342.500"
    saved(p)
    p.close()
    p=tab()
    assert take(p,"packet")==data
    p.locator("#evidence").click()
    p.locator("#withdraw").fill("2026-04-01")
    p.locator("#confirm-withdraw").click()
    p.locator("#compare").click()
    p.locator("#reason").fill("Synthetic withdrawal / 模擬撤回")
    p.locator("#assess").click()
    expect(p.locator(".outcome.withdrawn")).to_be_visible(timeout=WAIT)
    changed=take(p,"packet")
    updated=reopen(decode_json(changed))
    assert updated["versions"][:1]==packet["versions"]
    assert updated["versions"][1]["result"]["candidates"][0]["technical"]=="withdrawn"
    assert len(updated["versions"][1]["result"]["changes"])==11
    if directory and not zh:
        for n in (1,2):
            for kind,suffix2 in [("json",".json"),("en","-en.txt"),("zh-Hant","-zh-Hant.txt"),("zip",".zip")]:
                (directory/f"training-{n}{suffix2}").write_bytes(export(updated,n,kind))
    p.locator("[data-revision='1']").click()
    expect(p.locator(".outcome.match")).to_be_visible()
    assert take(p,"packet")==data
    p.locator("#storage summary").click()
    p.locator("#erase").click()
    expect(p.locator("#target")).to_be_visible()
    p.reload()
    expect(p.locator("#target [name=name]")).to_have_value("")
    upload(p,"#import","invalid.json",changed.replace(b"342.500",b"111.000",1))
    expect(p.locator("#notice")).to_be_visible()
    upload(p,"#import","training.json",changed)
    expect(p.locator(".outcome.withdrawn")).to_be_visible(timeout=WAIT)
    assert take(p,"packet")==changed
    assert not errors,errors
    print("Saved, reopened, revised, erased, rejected tamper and re-imported",suffix,flush=True)
    p.close()


def prepared(context,root,zh,folder,site):
    p=context.new_page()
    p.goto(root)
    expect(p.locator(".outcome.mismatch")).to_be_visible()
    ready(p)
    assert not p.locator("#target,#document").count()
    suffix=("zh" if zh else "en")+"-"+str(p.viewport_size["width"])
    shot(p,folder,"prepared-"+suffix)
    p.locator("[data-revision='2']").focus()
    p.keyboard.press("Enter")
    expect(p.locator(".outcome.match")).to_be_visible()
    expect(p.locator(".delta li")).to_have_count(1)
    p.locator(".delta").evaluate("e=>window.scrollBy(0,e.getBoundingClientRect().top-130)")
    shot(p,folder,"change-"+suffix)
    p.locator("[data-candidate=c2]").click()
    expect(p.locator(".outcome.mismatch")).to_be_visible()
    p.locator("[data-candidate=c1]").click()
    p.locator("[data-revision='3']").click()
    expect(p.locator(".outcome.withdrawn")).to_be_visible()
    assert take(p,"packet")== (site/"3.json").read_bytes()
    assert take(p,"brief")== (site/("3-zh-Hant.txt" if zh else "3-en.txt")).read_bytes()
    assert take(p,"xbrl")== (site/"3.zip").read_bytes()
    p.close()


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--site",type=Path,required=True)
    cli.add_argument("--captures",type=Path)
    args=cli.parse_args()
    with workspace() as editor,serve(partial(Reader,directory=str(args.site))) as root,sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv("WSE_CHROMIUM_BIN"))
        for w,zh in [(1440,False),(390,True),(390,False),(1440,True),(320,True)]:
            context=browser.new_context(viewport={"width":w,"height":844 if w<500 else 960},
                has_touch=w<500,is_mobile=w<500,reduced_motion="reduce")
            suffix="?lang=zh-Hant" if zh else ""
            prepared(context,root.rstrip("/")+"/"+suffix,zh,args.captures,args.site)
            if w>320:
                fresh(context,editor+suffix,zh,args.captures)
            context.close()
        browser.close()


if __name__=="__main__":
    main()
