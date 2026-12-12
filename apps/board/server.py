"""Loopback evaluator and deterministic compiler for the separate public reader."""
import argparse
from copy import deepcopy
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer as Server
from pathlib import Path
import mimetypes
from urllib.parse import urlsplit
from apps.published import pin_reader

from wse.board import (RESEARCH, FIELDS, BIND, ACTORS, NAMES, LIMITS, check, evidence,
                       example, step, reopen, EngineUnavailable)
from wse.board_brief import brief, WORDS
from wse.records import load, decode_json, canonical, digest

HERE = Path(__file__).parent
ASSETS = ("index.html", "main.js", "editor.js", "editor.css", "ledger.js", "ledger.css", "style.css", "mark.svg", "social.png")
STEPS = {
    "labor": ("relay", "roster", "Confirm cross-site hours / 核對跨廠工時", "Audit actual time cards / 抽查出勤紀錄"),
    "bank": ("switch", "drill", "Review recovery evidence / 查核復原證據", "Repeat failover exercise / 再次演練備援切換"),
    "rights": ("east", "ownerConsent", "Confirm recipient list / 確認接收名單", "Reconcile disclosures / 比對揭露紀錄"),
    "environment": ("bundle", "agency", "Check outage readiness / 確認停機準備", "Inspect finished work / 驗收完工成果"),
    "treasury": ("expand", "regulator", "Review issuer concentration / 審查單一發行人集中度", "Recheck positions / 覆核部位"),
}


def sequence(family):
    p = example(family)
    option,key,before,after = STEPS[family]
    def revise(doc, state, day, reason):
        q = deepcopy(doc["versions"][-1]["proposal"])
        q["cutoff"] = day
        q["records"].append(evidence(q,option,key,state,"SIM/"+key+"/"+day))
        if family=="bank" and state=="yes":
            q["records"].append(evidence(q,option,"subcontractConsent","yes","SIM/contract/"+day))
        return step(doc,dict(type="revise",proposal=q,reason=reason))
    doc = step(None,dict(type="create",proposal=p))
    yield doc
    doc = step(doc,dict(type="comment",target=option+"/"+("deadline" if family=="environment" else key),
                         author="Risk / 風控",kind="fact",text="Verify the exact scope. / 請確認精確適用範圍。"))
    doc = revise(doc,"yes","2026-12-14",key+" · New support received / 收到新佐證")
    yield doc
    doc = step(doc,dict(type="comment",target="assumptions",author="Finance / 財務",kind="dissent",
                         text="I prefer deferral until we verify the estimates. / 建議核實估計後再議。"))
    doc = step(doc,dict(type="decision",option=option,state="conditional",owner="Chair / 主席",
                         rationale="Preserve the proposed operating scope subject to verification. / 確認後維持擬議作業範圍。",
                         tasks=[dict(id="A",phase="before",owner="Risk / 風控",due="2027-01-03",text=before),
                                dict(id="B",phase="after",owner="Operations / 營運",due="2027-04-01",text=after)]))
    yield doc
    doc = step(doc,dict(type="task",id="A",state="done",ref="SIM/check-01"))
    yield doc
    yield revise(doc,"withdrawn","2026-12-20",key+" · Reliance withdrawn / 撤回佐證，須重新審議")


def library():
    return dict(fields=FIELDS,bindings=BIND,actors=ACTORS,names=NAMES,limits=LIMITS,words=WORDS,
                entities=load(RESEARCH/"entities.json"),
                incidents={f.stem:load(f) for f in sorted((RESEARCH/"incidents").glob("*.json"))})


def packet(doc):
    return dict(doc=doc,brief=[brief(doc),brief(doc,"zh-Hant")])


@lru_cache(maxsize=5)
def prepared(family):
    return [packet(d) for d in sequence(family)]


def compile_reader(out):
    out.mkdir(parents=True, exist_ok=True)
    for asset in ASSETS:
        data=(HERE/asset).read_bytes()
        if asset=="index.html":
            assert b'data-mode="local"' in data
            data=data.replace(b'data-mode="local"',b'data-mode="reader"')
        (out/asset).write_bytes(data)
    catalog = library()
    catalog["packets"] = {}
    for name in NAMES:
        data = canonical(prepared(name))
        (out/(name+".json")).write_bytes(data)
        catalog["packets"][name] = digest(data)
    (out/"library.json").write_bytes(canonical(catalog))
    pin_reader(out, ["library.json"])


def apply(data):
    if "raw" in data:
        raw=decode_json(data["raw"])
        if isinstance(raw,dict) and "events" in raw:
            return reopen(raw)
        return step(None,dict(type="create",proposal=raw))
    doc,event=data.get("doc"),data.get("event")
    if event is None:
        return reopen(doc)
    if data.get("add"):
        q=event["proposal"]
        check(q,len(doc["versions"][-1]["proposal"]["records"]) if doc else 0)
        for item in data["add"]:
            overrides={k:item[k] for k in ("site","period","entity") if k in item}
            q["records"].append(evidence(q,**{k:v for k,v in item.items() if k not in overrides}) | overrides)
    return step(doc,event)


class Handler(BaseHTTPRequestHandler):
    """No filesystem uploads, storage, external binding or cross-origin calls."""
    def guard(self):
        hosts = [f"{h}:{self.server.server_port}" for h in ("localhost","127.0.0.1")]
        host = self.headers.get("Host")
        if host not in hosts or self.headers.get("Origin","http://"+host)!="http://"+host:
            self.send_error(403)
            return False
        return True

    def respond(self,data,kind="application/json",status=200):
        self.send_response(status)
        self.send_header("Content-Type",kind)
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Security-Policy","default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if not self.guard():
            return
        path=urlsplit(self.path).path
        name="index.html" if path=="/" else path[1:]
        if name in ASSETS and (HERE/name).is_file():
            self.respond((HERE/name).read_bytes(),mimetypes.guess_type(name)[0])
        elif name=="library.json":
            self.respond(canonical(library()))
        elif name.endswith(".json") and name[:-5] in NAMES:
            self.respond(canonical(prepared(name[:-5])))
        else:
            self.send_error(404)

    def do_POST(self):
        if not self.guard():
            return
        if self.path not in ("/api/step","/api/export") or self.headers.get_content_type()!="application/json":
            return self.send_error(400)
        try:
            size=int(self.headers["Content-Length"])
            if not 0<size<=16000000:
                return self.send_error(413)
            data=decode_json(self.rfile.read(size))
            doc=apply(data)
            if self.path=="/api/export":
                from adapters.board_xbrl import zip_bytes
                v=doc["versions"][-1]
                self.respond(zip_bytes(v["proposal"],v["assessment"]),"application/zip")
            else:
                self.respond(canonical(packet(doc)))
        except (ValueError,KeyError,TypeError,AttributeError,RecursionError,EngineUnavailable) as e:
            self.respond(canonical(dict(error=str(e)[:450])),status=422)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=3000)
    parser.add_argument("--output",type=Path,help="Compile precomputed reader only")
    args=parser.parse_args()
    if args.output:
        compile_reader(args.output)
    else:
        with Server(("127.0.0.1",args.port),Handler) as server:
            print(f"http://127.0.0.1:{server.server_port}/",flush=True)
            server.serve_forever()
