"""Real browser exercise of the local evaluator and the isolated saved edition.
Run python -m tests.commerce.browser --book path/to/edition.json.gz [--images DIR].
"""
from __future__ import annotations

import argparse
from base64 import b64encode
from collections import Counter
from functools import cache
import gzip
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
from playwright.sync_api import sync_playwright

from apps.commerce import presentation,archive
from wse.commerce import server,interface,wire

# Deliberately inspect actual layout boxes, including individual unbreakable words.
# A native select is transparent inside .choice. Inspect the fully visible value.
MEASURE = r"""async () => {
 await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
 await document.fonts.ready;
 await Promise.all([...document.images].map(i=>i.decode()));
 const bugs=[],w=window.innerWidth;
 const note=(n,why)=>bugs.push([why,n.nodeName,n.className?.baseVal||n.className||"",
                            String(n.innerText||"").trim().slice(0,80)]);
 if(document.documentElement.scrollWidth>w)note(document.body,"page-width");
 if(document.querySelector("#fail"))note(document.querySelector("#fail"),"error");
 const t=document.body.innerText;
 if(t.includes("undefined") || t.includes("[object Object]") || t.includes("NaN"))note(document.body,"unresolved");
 for(const n of document.querySelectorAll("h1,h2,h3,dt,dd,b,p,.chosen,.meta,.eyebrow,.tag,.metric,span,button,summary,label,li,img,a,pre,input")) {
   const r=n.getBoundingClientRect();
   if(!r.width||!r.height||n.closest("[hidden],.skip"))continue;
   if(r.left<-1.5||r.right>w+1.5)note(n,"outside");
   if(!n.matches("input,pre")&&n.scrollWidth>n.clientWidth+2&&n.clientWidth)note(n,"overrun");
   if(n.matches("button,.chosen,summary")&&n.scrollHeight>n.clientHeight+2)note(n,"height");
   if(n.matches(".chosen")) {
     const s=n.parentElement.querySelector("select");
     if(s.selectedOptions[0]?.textContent!==n.textContent)note(n,"option-value");
   }
   if(n.matches("img")) {
     const narrow=n.parentNode.querySelector("source");
     if(!n.naturalWidth||!n.alt||narrow&&(w<=760)!==(narrow.srcset===n.currentSrc))note(n,["image",n.naturalWidth,n.alt,narrow?.srcset===n.currentSrc]);
   }
 }
 // The desk uses solid backgrounds. Check rendered direct text nodes
 // against the first opaque ancestor, separate from control geometry.
 // This excludes native controls, diagrams, hover and focus indicators.
 const L = c => {
   const [r,g,b] = c.match(/[\d.]+/g).slice(0,3).map(x=>x/255)
    .map(x=>x<=0.04045?x/12.92:((x+0.055)/1.055)**2.4);
   return .2126*r+.7152*g+.0722*b;
 };
 const colors=new Map();
 for(const n of document.querySelectorAll("body *")){
   if(![...n.childNodes].some(t=>t.nodeType===3&&t.data.trim())||
      n.closest("script,style,select,textarea,.skip,:disabled,[hidden]")||
      !n.getClientRects().length)continue;
   const style=getComputedStyle(n);
   if(style.visibility!=="visible")continue;
   let bg;
   for(let p=n;p;p=p.parentElement){
      bg=getComputedStyle(p).backgroundColor;
      if(bg!=="rgba(0, 0, 0, 0)")break;
   }
   const fg=style.color,k=fg+"|"+bg;
   if(!colors.has(k)){
     const a=L(fg),b=L(bg);
     colors.set(k,(Math.max(a,b)+.05)/(Math.min(a,b)+.05));
   }
   const size=parseFloat(style.fontSize),bold=Number(style.fontWeight)>=700;
   if(colors.get(k)<(size>=24||(size>=18.67&&bold)?3:4.5))
     note(n,["contrast",fg,bg,colors.get(k).toFixed(2)]);
 }
 return bugs;
}"""


def expect(ok,why):
    if not ok:
        raise AssertionError(why)


@cache
def command(*argv):
    p = subprocess.run([sys.executable,"-m","wse.commerce",*argv],capture_output=True,check=True)
    return json.loads(p.stdout)


class PublicEdition(BaseHTTPRequestHandler):
    """Exercise the standalone artifact at two private paths without a POST handler."""
    def do_GET(self):
        if self.path not in self.server.pages:
            self.send_error(404)
            return
        data = self.server.pages[self.path]
        self.send_response(200)
        self.send_header("Content-Type","text/html; charset=utf-8")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self,*args):
        pass


class Run:
    def __init__(self, browser, location, flavor, options):
        self.type=flavor
        self.url=location
        self.options=options
        self.errors=[]
        self.counts=Counter()
        self.preview=False
        self.ctx=browser.new_context(viewport={"width":390,"height":844},accept_downloads=True)
        self.pg=self.ctx.new_page()
        self.pg.set_default_timeout(15000)
        self.pg.on("pageerror",lambda error:self.errors.append(["script",str(error)[:150]]))
        self.pg.on("request",self.track)

    def track(self,r):
        if r.url.startswith(("blob:","data:","about:")):
            return
        if self.type=="isolated" or not r.url.startswith(self.url+"/"):
            self.errors.append(["unexpected request",r.url[:80]])
        if self.type!="live" and r.method!="GET":
            self.errors.append(["archive requires a server",r.url[:80]])

    def setup(self,html):
        if self.type=="isolated":
            self.ctx.set_offline(True)
            self.pg.set_content(html.decode())
        else:
            self.pg.goto(self.url+"/")
        self.wait()

    def wait(self):
        self.pg.wait_for_selector("main[data-ready][aria-busy=false],#fail",state="attached")
        if self.pg.locator("#fail").count():
            raise AssertionError(self.pg.locator("#fail").inner_text())
        self.counts["renders"]+=1

    def action(self,selector,choice=None):
        prev=self.pg.locator("main").get_attribute("data-render")
        control=self.pg.locator(selector).first
        if choice is not None:
            if control.get_attribute("type")=="date":
                control.fill(choice)
            else:
                control.select_option(choice)
        else:
            control.click()
        self.pg.wait_for_function("""(old)=>{
           let n=document.querySelector("main");
           return n.dataset.render!==old||document.querySelector("#fail")
        }""",arg=prev)
        self.wait()

    def tab(self,name):
        self.action(f'nav [data-val="{name}"]')

    def pick(self,key,value):
        self.action(f'[data-val="{key}!{value}"]')

    def measure(self,label,widths=(320,390,768,1440)):
        lang=self.pg.locator("html").get_attribute("lang")
        for w in widths:
            self.pg.set_viewport_size({"width":w,"height":844 if w<760 else 940})
            bugs=self.pg.evaluate(MEASURE)
            self.counts["screens"]+=1
            if bugs:
                self.errors.append([lang,label,w,bugs[:5]])
                print("Inspect",self.errors[-1],flush=True)
            if self.options.images and (w in (390,1440) or bugs) and self.type=="live":
                p=self.options.images/f"{lang}-{label}-{w}.png"
                self.pg.screenshot(path=str(p))
        self.pg.set_viewport_size({"width":390,"height":844})

    def save(self,idx,*argv,svg=False):
        button=self.pg.locator(f'button[data-act={"svg" if svg else "save"}]').nth(idx)
        with self.pg.expect_download() as info:
            button.click()
        name=info.value.suggested_filename
        raw=info.value.path().read_bytes()
        if svg:
            expect(presentation.assets()[name]["sha256"]==hashlib.sha256(raw).hexdigest(),name)
        else:
            result=json.loads(raw)
            if argv:
                expected=command(*argv)
                expect(wire.canonical(result)==wire.canonical(expected),(name,argv))
                self.counts["cliEqual"]+=1
        self.counts["downloads"]+=1
        return None if svg else result

    def screens(self):
        self.tab("brief")
        self.measure("brief")
        self.action('main button[data-val="opening"]')
        self.measure("priorities")
        self.save(-1,"history","--actor","exporter","--mode","A","--date","2025-04-09")
        self.action("#mode","B")
        self.action("#desk","observer")
        self.save(-1,"history","--actor","observer","--mode","B","--date","2025-04-09")
        for when,seen in [("2025-08-27",[]),("2026-01-13",["market"]),
                          ("2026-05-12",["incentives","market"]),("2025-04-15",[])]:
            self.pick("day",when)
            self.measure("public-clock-"+when)
            expect(self.pg.locator("main [data-insight]").evaluate_all(
                "(items)=>items.map(e=>e.dataset.insight)")==seen, "future comparative evidence")
            if seen:
                item="FD-019" if len(seen)==2 else "FD-016"
                self.action(f'[data-insight] [data-val="{item}"]')
                expect(item in self.pg.locator("main #detail").inner_text(),"missing public source")
        self.pick("day","2026-12-17")
        for key in ("sources","network","roles","numbers","time"):
            self.pick("histTab",key)
            self.measure("history-"+key)
            if key=="network":
                self.action("#map-sector-credit")
                self.action("#map-pair-DN-103")
                self.measure("map-credit")
                source=self.pg.locator("#market-card")
                expect("MUFG" in source.inner_text() and "VIII" in source.inner_text(),"wrong borrower")
                self.action("#map-sector-systems")
                self.measure("map-systems")
                self.action("#map-sector-silicon")
                self.action("#map-claim-UP-006")
                expect("TSMC" in source.inner_text() and "UP-006" in source.inner_text(),"lost prior record")
                self.action("#market-card [data-val=TSMC]")
                expect(self.pg.locator("#party").input_value()=="TSMC","failed drill-down")
                self.pick("day","2025-01-30")
                expect(self.pg.locator("#map-sector-credit").count()==0,"future credit in map")
                expect("UP-085" not in self.pg.locator("#companies").inner_text(),"future foundry naming")
                self.pick("day","2026-12-17")
                self.action("#party","TSMC")
                self.save(0,"map","--date","2026-12-17")
                self.pick("graphMode","lists")
                self.measure("lists")
                listing=self.save(0,"mentions","--date","2026-12-17")
                expect(listing["counts"]==dict(groups=71,mentions=280,publications=23),"supplemental source counts")
                self.action("#issuerName","ASUS")
                self.measure("named-issuer")
                expect("DN-017" in self.pg.locator("#names-list").inner_text(),"missing named outlook")
                self.pick("day","2025-01-30")
                self.action("#issuerName","ASUS")
                panel=self.pg.locator("#names-list").inner_text()
                expect("DN-029" not in panel and "DN-017" in panel,"future name leaked")
                self.pick("day","2026-12-17")
                self.pick("graphMode","edges")
            if key=="sources":
                self.pg.locator('input[type="search"]').fill("h20-notice")
                self.action(".controls [type=submit]")
                expect(self.pg.locator('main [data-record="h20-notice"]').count()==1,"search")
        self.pick("histTab","inspection")
        for clock in ("2022-10-07T15:14:59Z","2022-10-07T15:15:00Z","2026-11-16T21:15:11Z"):
            self.action("#inspectTime",clock)
            self.measure("inspection-"+clock[:10]+clock[17:19])
            observed=self.save(0,"inspection","--at",clock)
            if "14:59" in clock: expect(observed["filings"]==[],"first clock")
            if "15:00" in clock: expect("question" not in observed["filings"][0],"PDF too early")
            if "15:11" in clock: expect("2026-23529" in self.pg.locator("#instant-view").inner_text(),"missed filing")
        self.pick("histTab","review")
        self.tab("review")
        self.pick("case","changed-user")
        self.measure("transaction")
        self.pick("fileTab","records")
        self.measure("records")
        self.save(0,"example","export")
        self.save(1,"example","changed-user")
        self.save(2,"pair","changed-user")
        self.pg.locator("[data-json] summary").first.click()
        self.pg.wait_for_function("()=>document.querySelector('[data-json] pre').textContent.length>500")
        self.measure("json",(320,))
        if self.type=="live":
            self.pick("fileTab","edit")
            self.measure("editor")
        self.pick("fileType","sequence")
        self.pick("sequence","gap")
        self.measure("sequence")
        value=self.save(2,"sequence","gap")
        expect(value["latestPair"]=="human-review" and value["handoff"]=="hold-proposal","lost original payment")
        self.pick("sequence","trim")
        self.measure("trim",(320,))
        value=self.save(2,"sequence","trim")
        expect(value["handoff"]=="human-review","blocked legitimate reduction")
        self.pick("sequence","correction")
        self.measure("correction",(320,))
        self.pick("fileType","batch")
        for choice,route in (("alone","human-review"),("shared","hold-proposal"),
                             ("released","human-review"),("returned","hold-proposal"),
                             ("value","hold-proposal"),("unverified-value","seek-evidence")):
            if choice=="unverified-value":
                self.action("#batch",choice)
            else:
                self.pick("batch",choice)
            self.measure("batch-"+choice)
            found=self.save(2,"batch",choice)
            expect(found["handoff"]==route and not found["reservedByReview"],"incorrect allocation")
            if choice=="shared":
                expect(all(r["handoff"]=="human-review" for r in found["orders"]),"incorrect individual result")
                expect("5,000" in self.pg.locator("#batch-result").inner_text(),"missing shortfall")
        self.pick("batchMode","queue")
        for q in ("shared","value","released","overlap"):
            self.action("#pendingCase",q)
            self.measure("serial-"+q)
            sequence=self.save(0,"queue",q)
            if q=="shared":
                self.pick("payoff","outage")
                self.measure("serial-outage",(320,390))
                expect("30,000" in self.pg.locator("#queue-results").inner_text(),"lost alternate priority")
                self.pick("payoff","routine")
            if q=="value":
                expect(sequence["stale"]["limits"][0]["excess"]["cents"]==1,"lost single cent")
        self.pick("batchMode","joint")
        self.pick("fileType","fields")
        self.pick("role","alert")
        self.pick("fileType","values")
        for choice,route in (("offset","hold-proposal"),("matched","human-review"),
                             ("under","hold-proposal"),("missing","seek-evidence"),
                             ("timed","human-review"),("overdue","hold-proposal")):
            self.action("#price",choice)
            self.measure("amounts-"+choice)
            report=self.save(2,"values",choice)
            expect(report["handoff"]==route and not any(report["permissions"].values()),
                   "source comparison drift")
            if choice=="offset":
                display=self.pg.locator("#price-result").inner_text()
                expect(all(t in display for t in ("6,001","3,999","10,250","10,420","10,000")),
                       "cannot see offset or distinct bases")
                expect(report["booking"]["handoff"]=="human-review","lost motivating discrepancy")
        self.pick("fileType","fields")
        self.measure("processor-alert")
        self.save(0,"role-example","alert")
        alert=self.save(1,"roles","alert")
        expect(alert["merchantHandoff"]=="human-review" and alert["handoff"]=="hold-proposal","role gap")
        self.pick("role","address")
        self.measure("alias")
        self.save(1,"roles","address")
        self.pick("role","order")
        self.save(1,"roles","order")
        for choice in ("minority","tier","below"):
            self.pick("role",choice)
            self.measure("benefit-"+choice)
            self.save(1,"roles",choice)
        self.pick("role","order")
        self.pick("fileType","principal")
        for choice in ("missing","cleared","beneficiary","purchase","primary","restricted","received"):
            self.action("#principal",choice)
            self.measure("principal-"+choice)
            self.save(0,"principal-example",choice)
            record=self.save(1,"principal",choice)
            if choice=="purchase":
                expect(record["handoff"]=="hold-proposal" and record["roleHandoff"]=="human-review","additional principal")
        self.pick("fileType","service")
        for choice in ("idle-right","activity","use-only","permitted","gap","amendment","holder","echo","interested"):
            self.action("#service",choice)
            self.measure("service-"+choice)
            self.save(0,"service-example",choice)
            r=self.save(1,"service",choice)
            if choice=="idle-right":
                expect(r["handoff"]=="hold-proposal" and r["topics"]["service"]["state"]=="supported",
                       "right not equivalent to service")
            if choice=="interested":
                expect(r["handoff"]=="seek-evidence" and len(r["topics"]["rights"]["checkInterestDays"])==8, "reviewer independence")
            expect(self.pg.locator(".cell-day").count()==16, "calendar coverage")
        self.action('main [data-val="continuation"]')
        for choice in ("withdrawn","continuing","attached","quiet","last","cleared","permission-only",
                       "limited","delayed","objection","origin","missing","separate"):
            self.action("#continuation",choice)
            self.measure("continuation-"+choice)
            self.save(0,"continuation-example",choice)
            r=self.save(1,"continuation",choice)
            expect(self.pg.locator(".pool-witness").count()==len(r["observations"]),"pool coverage")
            expect(not any(r["permissions"].values()),"continuation grants authority")
            if choice in ("limited","delayed"):
                expect(len(r["observations"])==1,"invisible witness")
            if choice in ("continuing","attached"):
                expect(r["handoff"]=="hold-proposal","outside service survived")
        self.action('main [data-val="objection"]')
        current_files=set()
        for choice in ("visible","removed","pending","resolved","reopened","no-access","another",
                       "other-scope","unchanged","incomplete","broken","empty"):
            self.action("#objection",choice)
            self.measure("objection-"+choice)
            r=self.save(0,"objection",choice)
            expect(not any(r["permissions"].values()),"objection grants authority")
            expect(set(r["history"])=={"state","stop"},"register details in the order desk output")
            if choice in ("removed","pending","resolved","reopened"):
                current_files.add(r["reproducibility"]["currentReviewSha256"])
                expect(r["currentHandoff"]=="human-review","changed current record")
                expect(r["handoff"]==("human-review" if choice=="resolved" else "hold-proposal"),
                       "history effect")
            expect(self.pg.locator("#snapshot-status").inner_text().strip() and
                   self.pg.locator("#register-status").inner_text().strip(),"empty comparison")
        expect(len(current_files)==1,"current inputs differ in the objection comparison")
        self.action('[data-act="go"][data-val="service"]')
        self.pg.wait_for_selector("#service")
        self.pick("fileType","review")
        self.tab("finance")
        self.measure("finance")
        self.save(0,"facility-example","overlap")
        self.save(1,"joint","overlap")
        self.pick("joint","restored")
        self.measure("resale")
        self.save(1,"joint","restored")
        self.pick("joint","bank-alert")
        self.measure("bank-alert")
        joint=self.save(1,"joint","bank-alert")
        expect(joint["proposedFundingHandoff"]!=joint["independentInstrument"]["handoff"],"bank independence")
        self.pick("joint","overlap")
        self.pick("financeType","draw")
        for name in ("partial","unconfirmed","remainder","consent","excess","clock","unread","conflict","missing","confirmed","ordinary"):
            self.action("#draw",name)
            self.measure("draw-"+name)
            self.save(0,"borrowing-example",name)
            saved=self.save(1,"borrowing",name)
            if name=="partial":
                expect(saved["original"]["ordinaryPossible"] is False and saved["original"]["floorGapMinor"]==10000000,"gap")
            if name=="missing":
                expect([v["state"] for v in saved["screen"]["filings"]]==["overdue","timely","pending"],"separate filings")
        self.pick("financeType","wire")
        for name,at in [("minute-after","12:01"),("minute-after","13:10"),("early","12:15"),("early","13:10"),("whole","09:30"),("whole","09:35"),("invalid","12:59")]:
            self.action("#wireCase",name)
            self.action("#wireTime",at)
            self.measure("wire-"+name+at.replace(":",""))
            x=self.save(0,"wire",name,"--at",at)
            observed=self.pg.locator("#minute-file").inner_text()
            if name=="early":expect(("11:55" in observed)==x["settlementKnown"],"premature or missing wire")
            if name=="minute-after":expect(("12:00" in observed)==x["settlementKnown"],"noon disclosure error")
        self.pick("financeType","lease")
        self.measure("secured")
        self.save(0,"lease")
        self.action('[data-act=milestone][data-val=after]')
        self.save(0,"lease","--credits-end","2029-11-01")
        self.action('[data-act=milestone][data-val=missing]')
        self.save(0,"lease","--credits-end","unknown")
        expect(self.pg.locator("#terms-result").count()==0,"stale date after missing credit evidence")
        self.action('[data-act=milestone][data-val=on]')
        self.action("#leaseAsOf","2026-05-05")
        self.measure("before-terms")
        expect(self.pg.locator("#terms-result").count()==0 and "189,750" not in self.pg.locator("main").inner_text(),"look-ahead")
        self.save(0,"lease","--as-of","2026-05-05")
        self.action("#leaseAsOf","2026-11-05")
        self.action("#leaseRisk","termination")
        self.save(0,"lease","--exception","termination")
        self.action("#leaseRisk","")
        self.pick("financeType","linked")
        self.tab("trial")
        self.pick("simTab","conditions")
        self.measure("evidence")
        self.save(0,"trial","receipt","--date","2025-06-07","--actor","exporter")
        for name in ("costs","notice","trace"):
            self.pick("simTab",name)
            self.measure(name)
            if name=="costs":
                self.action("#duration","2")
                self.save(0,"option","receipt","--baseline","C")
            if name=="notice":
                self.save(0,"notice","sent","--date","2026-12-15","--actor","distributor")
            if name=="trace":
                self.save(0,"trace","aligned")
        self.tab("atlas")
        self.action("#art","h20")
        self.measure("atlas")
        self.save(0,svg=True)
        self.save(1,svg=True)
        if self.type=="saved":
            for k in presentation.PLATES:
                self.action("#art",k)
                self.measure("plate-"+k,(320,768))
        print(self.type,self.pg.locator("html").get_attribute("lang"),dict(self.counts),flush=True)

    def edits(self):
        self.tab("review")
        self.pick("fileType","sequence")
        self.pick("sequence","gap")
        self.pg.locator("#holder > summary").click()
        register=self.pg.locator("#registerJson")
        original=register.input_value()
        register.fill("[]")
        expect(self.pg.locator("#sequence-result").is_hidden(),"obsolete register result remained")
        self.pg.locator("#sequence-form [type=submit]").click()
        self.pg.wait_for_selector("#sequence-form [role=alert]")
        self.measure("wrong-register",(320,))
        register.fill(original)
        self.action("#sequence-form [type=submit]")
        self.save(2,"sequence","gap")
        self.pick("fileType","batch")
        self.pick("batch","shared")
        self.pg.locator("#batch-edit summary").click()
        book=self.pg.locator("#bookJson")
        old=book.input_value()
        book.fill(old.replace("holder-receipt/1","holder-receipt/8"))
        expect(self.pg.locator("#batch-result").is_hidden(),"stale line result")
        self.pg.locator("#batch-form [type=submit]").click()
        self.pg.wait_for_selector("#batch-form [role=alert]")
        self.measure("wrong-batch-receipt",(320,))
        book.fill(old)
        self.action("#batch-form [type=submit]")
        self.save(2,"batch","shared")
        self.pick("fileType","values")
        self.pick("price","matched")
        self.pg.locator("#pricing-edit summary").click()
        held=self.pg.locator("#priceReceipt")
        old=held.input_value()
        held.fill(old.replace("allocation-sources/1","allocation-sources/8"))
        expect(self.pg.locator("#price-result").is_hidden(),"obsolete source review")
        self.pg.locator("#price-form [type=submit]").click()
        self.pg.wait_for_selector("#price-form [role=alert]")
        self.measure("source-refused",(320,))
        held.fill(old)
        self.action("#price-form [type=submit]")
        self.save(2,"values","matched")
        self.counts["checkedEdits"]+=3
        self.pick("fileType","review")
        self.pick("case","advance")
        self.pick("fileTab","edit")
        self.pg.locator('[name="proposal.amountMinor"]').fill("3500001")
        self.action("#edit-form [type=submit]")
        self.pick("fileTab","records")
        before=self.save(0,"example","advance")
        packet=self.save(1)
        report=self.save(2)
        expect(packet["proposal"]["amountMinor"]==3500001,"lost cents")
        expect(report["handoff"]=="hold-proposal",("one cent passed",report["handoff"]))
        expect(wire.canonical(report)==wire.canonical(interface.run("compare",before=json.dumps(before),packet=json.dumps(packet))),"edit drift")
        self.pick("fileTab","edit")
        expect(json.loads(self.pg.locator("#raw").input_value())==packet,"submitted packet lost")
        self.pg.locator("#raw").fill('{"x":0,"x":1}')
        self.pg.locator("#json-form [type=submit]").click()
        self.pg.wait_for_selector("#json-form [role=alert]")
        self.measure("refused-file",(320,))
        self.pick("fileTab","review")
        expect(self.pg.locator(".warn").count()>0,"stale unlabelled")
        self.pick("fileTab","edit")
        self.pg.locator("#raw").fill(json.dumps(before))
        self.pg.locator("#earlier").fill("")
        self.action("#json-form [type=submit]")
        self.pick("fileTab","records")
        self.save(1,"demo","advance")
        self.action("#case","ordinary")
        self.pick("fileTab","draft")
        self.action("#source-text [type=submit]")
        self.pg.wait_for_selector("#confirmation")
        self.measure("draft")
        for key,value in (("amountMinor","3500000"),("account","ACCOUNT-9"),("beneficiary","affiliate")):
            self.pg.locator(f'#confirmation [name="{key}"]').select_option(value)
        self.pg.locator('#confirmation [name="reason"]').fill("Read this fictional excerpt against the order")
        self.pg.locator('#confirmation [name="checked"]').check()
        self.action("#confirmation button[type=submit]")
        self.pick("fileTab","records")
        confirmed=self.save(1)
        body=self.save(2)
        expect(confirmed["proposal"]["account"]=="ACCOUNT-9" and body["handoff"]!="human-review","intake granted authority")
        self.save(3)
        self.pick("fileType","fields")
        self.pg.locator("details:has(#role-form) summary").click()
        self.pg.locator("#roleJson").fill("{")
        self.pg.locator("#role-form button").click()
        self.pg.wait_for_selector("#role-form [role=alert]")
        expect(not self.pg.locator("#roles-result").is_visible(),"stale combined role decision")
        self.pg.locator("#roleJson").fill(json.dumps(command("role-example","tenant")))
        self.action("#role-form button")
        self.save(0,"role-example","tenant")
        self.save(1,"roles","tenant")
        self.counts["checkedEdits"]+=1
        self.pick("fileType","principal")
        self.action("#principal","cleared")
        self.pg.locator("#principal-edit summary").click()
        editor=self.pg.locator("#principalJson")
        editor.fill("{")
        self.pg.locator("#principal-form button").click()
        self.pg.wait_for_selector("#principal-form [role=alert]")
        expect(not self.pg.locator("#principal-result").is_visible(),"stale principal result")
        editor.fill(json.dumps(command("principal-example","purchase")))
        self.action("#principal-form button")
        self.save(1,"principal","purchase")
        self.pick("fileType","service")
        self.action("#service","permitted")
        self.pg.locator("#service-edit summary").click()
        editor=self.pg.locator("#serviceJson")
        editor.fill("{")
        self.pg.locator("#service-form button").click()
        self.pg.wait_for_selector("#service-form [role=alert]")
        expect(not self.pg.locator("#service-result").is_visible(),"stale service result")
        editor.fill(json.dumps(command("service-example","gap")))
        self.action("#service-form button")
        self.save(1,"service","gap")
        self.counts["checkedEdits"]+=2
        self.action('main [data-val="continuation"]')
        self.action("#continuation","cleared")
        self.pg.locator("#continuation-edit summary").click()
        editor=self.pg.locator("#continuationJson")
        editor.fill('{"version":1,"version":1}')
        self.pg.locator("#continuation-form button").click()
        self.pg.wait_for_selector("#continuation-form [role=alert]")
        expect(not self.pg.locator("#continuation-result").is_visible(),"stale capacity outcome")
        editor.fill(json.dumps(command("continuation-example","attached")))
        self.action("#continuation-form button")
        changed=self.save(1,"continuation","attached")
        expect(changed["handoff"]=="hold-proposal","editor lost outside observation")
        self.counts["checkedEdits"]+=1
        self.pick("fileType","review")
        self.tab("finance")
        self.pg.locator("details:has(#linked-form) summary").click()
        self.pg.locator("#jointJson").fill("{")
        self.pg.locator("#linked-form button").click()
        self.pg.wait_for_selector("#linked-form [role=alert]")
        expect(not self.pg.locator("#facility-result").is_visible() and not self.pg.locator("#facility-files").is_visible(),"stale finance")
        self.pg.locator("#jointJson").fill(json.dumps(command("facility-example","repriced")))
        self.action("#linked-form button")
        self.save(0,"facility-example","repriced")
        self.save(1,"joint","repriced")
        self.counts["checkedEdits"]+=4
        self.pick("financeType","draw")
        self.action("#draw","partial")
        self.pg.locator("#draw-edit summary").click()
        held=self.pg.locator("#drawJson")
        old=held.input_value()
        held.fill(old.replace('"drawn": false','"drawn": false,"drawn": true'))
        expect(not self.pg.locator("#draw-result").is_visible(),"obsolete draw review")
        self.pg.locator("#draw-form button").click()
        self.pg.wait_for_selector("#draw-form [role=alert]")
        held.fill(json.dumps(command("borrowing-example","excess")))
        self.action("#draw-form button")
        self.save(1,"borrowing","excess")
        self.pick("financeType","linked")
        self.counts["checkedEdits"]+=1

    def all_examples(self):
        """Run every supplied example through the saved reader UI and compare the actual reports."""
        catalog=interface.catalog()
        self.tab("review")
        for group in sorted(set(x["action"] for x in catalog["cases"])):
            self.action("#caseGroup",group)
            for x in catalog["cases"]:
                if x["action"]==group:
                    self.action("#case",x["id"])
                    self.measure("all-"+x["id"],(320,))
                    self.pick("fileTab","records")
                    self.pg.locator("[data-json] summary").last.click()
                    self.pg.wait_for_function("()=>[...document.querySelectorAll('[data-json] pre')].at(-1).textContent.length>500")
                    seen=json.loads(self.pg.locator("[data-json] pre").last.text_content())
                    expected=interface.run("pair" if x["previous"] else "demo",name=x["id"])
                    expect(wire.canonical(seen)==wire.canonical(expected),x["id"])
                    self.counts["comparedCases"]+=1
        self.tab("finance")
        for x in catalog["joint"]:
            self.action("#joint",x["id"])
            self.measure("joint-"+x["id"],(320,))
            self.save(1,"joint",x["id"])
        self.tab("trial")
        for tab,role,examples in [("conditions","scene",[x["id"] for x in catalog["scenes"]]),
                                  ("costs","scene",[x["id"] for x in catalog["scenes"]]),
                                  ("notice","notice",[x["id"] for x in catalog["notice"]]),
                                  ("trace","trace",catalog["trace"])]:
            self.pick("simTab",tab)
            for case in examples:
                self.action("#"+role,case)
                self.measure(tab+"-"+case,(320,))

    def go(self,html):
        self.setup(html)
        for lang in ("en","zh"):
            if lang=="zh":
                self.action("[data-act=language]")
            self.screens()
        if self.type=="live":
            self.edits()
        if self.type=="saved" and self.options.full:
            self.all_examples()
        self.ctx.close()
        print(self.type,self.counts,"problems",len(self.errors),flush=True)
        return self.errors


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--book",type=Path,required=True)
    parser.add_argument("--full",action="store_true")
    parser.add_argument("--images",type=Path)
    parser.add_argument("--only",choices=("live","saved","isolated"))
    args=parser.parse_args()
    if args.images:
        args.images.mkdir(parents=True,exist_ok=True)
    raw=args.book.read_bytes()
    index=json.loads(gzip.decompress(raw))
    payload=b64encode(raw).decode("ascii")
    print("Edition",hashlib.sha256(raw).hexdigest(),index["counts"],flush=True)
    static=ThreadingHTTPServer(("127.0.0.1",0),PublicEdition)
    static.pages={path:presentation.page(book=payload,lang=lang) for path,lang in (("/","en"),("/zh-Hant.html","zh"))}
    opts={}
    if path:=os.environ.get("WSE_CHROMIUM_BIN"):
        opts["executable_path"]=path
    problems=[]
    counts=Counter()
    with server.Local() as local, static, sync_playwright() as pw:
        for http in (local,static):
            threading.Thread(target=http.serve_forever,daemon=True).start()
        b=pw.chromium.launch(headless=True,**opts)
        print("Chromium",b.version,flush=True)
        for src,flavor in ((local,"live"),(static,"saved"),(None,"isolated")):
            if args.only and args.only!=flavor:
                continue
            run=Run(b,None if not src else "http://127.0.0.1:"+str(src.server_port),flavor,args)
            problems.extend(run.go(static.pages["/"]))
            counts+=run.counts
        b.close()
        for http in (local,static):
            http.shutdown()
    print(json.dumps(counts,sort_keys=True),flush=True)
    expect(not problems,problems[:5])


if __name__=="__main__":
    main()
