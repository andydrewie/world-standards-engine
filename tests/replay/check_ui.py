"""Browser parity across the two languages and delivery methods."""
import argparse
from functools import partial
from fractions import Fraction
import os
from pathlib import Path
import re

from playwright.sync_api import expect, sync_playwright

from tests.board.check_ui import Reader, activate, capture, download, serve
from tests.explorer.check import matches, screenshot, no_overflow
from wse.records import load
from wse.retrospective import LOSS, cases, economics, power, replay
from wse.replay_xbrl import zip_bytes


def exercise(browser, url, shots, mobile):
    width = 390 if mobile else 1440
    page = browser.new_page(viewport=dict(width=width,height=844 if mobile else 1000),
                            has_touch=mobile, is_mobile=mobile)
    errors = []
    page.on("pageerror",lambda error: errors.append(str(error)))
    page.on("console",lambda m: errors.append(m.text) if m.type=="error" and "favicon" not in m.text else None)
    page.on("request",lambda r: errors.append(r.method) if r.method!="GET" else None)
    q = page.locator

    def press(selector):
        activate(q(selector), mobile)
        expect(q("main")).to_have_attribute("aria-busy","false")

    def snap(name):
        page.evaluate("window.scrollTo(0,0)")
        capture(page,shots,name+"-"+str(width))

    def slider(key, value):
        q("#"+key).fill(str(value))
        q("#"+key).dispatch_event("input")

    try:
        page.goto(url)
        expect(q("#date")).to_have_value("2018-08-05")
        snap("decision")
        expect(q("body")).not_to_contain_text("2,596,046")
        early = load(download(page,".download"))
        expected = replay(cases()["tsmc-recovery"],"2018-08-05")
        for k in ("visible","alternatives","claims","wire","executionAuthorized"):
            matches(early[k],expected[k],"Dated result "+k)
        press("[data-pick=commit]")
        press("#prev")
        expect(q(".chosen")).to_have_count(0)
        press("#next")
        expect(q(".chosen")).to_have_count(1)
        press("#next")
        expect(q("#date")).to_have_value("2018-08-06")
        expect(q(".hero")).to_contain_text("at most 2%")
        press("#jump")
        expect(q(".note").last).to_contain_text("2018-08-05")
        expect(q(".items")).to_contain_text("2,596,046")
        press(".item:first-child summary")
        snap("changed")
        for c in cases().values():
            q("#case").select_option(c["id"])
            expect(q("#date")).to_have_value(c["cutoff"])
            result = replay(c,c["cutoff"])
            for o in result["alternatives"]:
                expect(q('[data-id="'+o["id"]+'"] .badge')).to_have_class(re.compile(o["status"]))
            no_overflow(page,c["id"])
        press("#lang")
        expect(q("html")).to_have_attribute("lang","zh-Hant")
        q("#case").select_option("mailiao")
        expect(q("#date")).to_have_value("2024-09-10")
        snap("zh")
        press("#jump")
        expect(q(".items")).to_contain_text("30 萬元")
        expect(q("[data-id=extend] .badge")).to_contain_text("未通過")
        press("#lang")
        press("nav [href='#cost']")
        expect(q("#net")).to_contain_text("-74,039,540")
        expect(q("#net")).to_contain_text("29,802,300")
        snap("cost")
        slider("low",40)
        expect(q("#save")).to_be_disabled()
        slider("high",45)
        saved=load(download(page,"#save"))
        result=economics(LOSS,"0.4","0.45",100000000)
        for k in ("netLow","netHigh"):
            matches(str(saved[k]),result[k],"conditional "+k)
        matches(saved["wseSavings"],None,"Attribution")
        expect(q(".ledger")).to_have_count(17)
        expect(q("[data-ref=env-ash-reversed]")).to_contain_text("Revoked")
        press("nav [href='#power']")
        expect(q("#result")).to_contain_text("52,140")
        expect(q("#need")).to_contain_text("98,392.150")
        snap("power")
        if not mobile:
            matches(download(page,"a[download][href$='.zip']").read_bytes(),zip_bytes(),"Arelle artifact")
        press("[data-set='400']")
        expect(q("#result")).to_contain_text("44,000")
        slider("growth",3)
        press("[data-set='474']")
        expect(q("#result")).to_contain_text("48,822")
        press("#lang")
        expect(q("#growth")).to_have_value("3")
        saved=load(download(page,"#save"))
        for k in ("before","after","physicalAvoided"):
            matches(saved[k],{"before":49400,"after":48822,"physicalAvoided":None}[k],"power "+k)
        matches(Fraction(saved["after"]),Fraction(power(100000,"0.494",103000,"0.474")["after"]),"power parity")
        snap("zh-power")
        press("nav [href='#dividends']")
        expect(q("#list details")).to_have_count(25)
        snap("ledger")
        q("#exceptions").check()
        expect(q("#list details")).to_have_count(5)
        q("#issuer").select_option("2881")
        expect(q("#list details")).to_have_count(1)
        expect(q("#list")).to_contain_text("3,964,130,961")
        if mobile:
            page.set_viewport_size(dict(width=320,height=640))
            for name in ("dividends","replay","cost","power"):
                press(f"nav [href='#{name}']")
                expect(q("main h1")).to_be_visible()
                no_overflow(page,name+" narrow")
        matches(errors,[],"Chromium errors or submissions")
    except Exception:
        print("Errors",errors)
        screenshot(page,shots,"failure.png")
        raise
    finally:
        page.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--site",type=Path)
    mode.add_argument("--hosted")
    p.add_argument("--screenshots",type=Path)
    p.add_argument("--browser",default=os.getenv("WSE_CHROMIUM_BIN"))
    args=p.parse_args()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=args.browser)
        print(browser.version,flush=True)
        for mobile in (False,True):
            if args.site:
                with serve(partial(Reader,directory=str(args.site.resolve()))) as url:
                    exercise(browser,url,args.screenshots,mobile)
            else:
                exercise(browser,args.hosted,args.screenshots,mobile)
        browser.close()
    print("EN and zh-Hant. Desktop 1440, touch 390, narrow 320. Replays, choices, costs, electricity, XBRL, cohort and downloads passed.")


if __name__=="__main__":
    main()
