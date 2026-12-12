"""Serve the local proposal room, or compile a read-only five-snapshot rehearsal."""
import argparse
from functools import lru_cache
import mimetypes
from pathlib import Path
from urllib.parse import urlsplit

from apps.board.server import Handler as Base, Server
from apps.published import pin_reader
from wse.commitment import STREAMS, evidence
from wse.commitment_brief import brief
from wse.board_brief import WORDS
from wse.followthrough import start, step, journey, reopen
from wse.meeting import report, template
from wse.records import canonical, decode_json
from wse.service import EngineUnavailable

HERE = Path(__file__).parent
ASSETS = ("index.html","room.js","room.css","editor.js","mark.svg")


def packet(doc):
    return dict(doc=doc,brief=[brief(doc,lang) for lang in ("en","zh-Hant")],streams=STREAMS,words=WORDS,template=template())


@lru_cache(maxsize=1)
def library():
    return list(journey())


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    for name in ASSETS:
        if name=="editor.js":
            continue
        data = (HERE/name).read_bytes()
        if name=="index.html":
            assert b'data-mode="local"' in data
            data=data.replace(b'data-mode="local"',b'data-mode="reader"').replace(b'<script src="editor.js" defer></script>',b'')
        (out/name).write_bytes(data)
    files = []
    for i,doc in enumerate(library()):
        (out/f"{i}.json").write_bytes(canonical(packet(doc)))
        (out/f"{i}.zip").write_bytes(report(doc))
        files.extend((f"{i}.json", f"{i}.zip"))
    pin_reader(out, files)


def submit(data):
    if "raw" in data:
        raw = decode_json(data["raw"])
        return reopen(raw) if "events" in raw else start(raw)
    event = data["event"]
    if "add" in data:
        q = event["proposal"]
        q["records"].append(evidence(q, **data["add"]))
    return step(data["doc"],event)


class Handler(Base):
    def do_GET(self):
        if not self.guard():
            return
        name = urlsplit(self.path).path[1:].removeprefix("prepare/") or "index.html"
        if name in ASSETS:
            return self.respond((HERE/name).read_bytes(),mimetypes.guess_type(name)[0])
        if name in {f"{i}.json" for i in range(5)}:
            return self.respond(canonical(packet(library()[int(name[0])])))
        self.send_error(404)

    def do_POST(self):
        if not self.guard():
            return
        path = self.path[1:].removeprefix("prepare/")
        if path not in ("step","report") or self.headers.get_content_type()!="application/json":
            return self.send_error(400)
        try:
            n = int(self.headers["Content-Length"])
            if not 0<n<=16000000:
                return self.send_error(413)
            data = decode_json(self.rfile.read(n))
            if path=="report":
                return self.respond(report(reopen(data["doc"])),"application/zip")
            self.respond(canonical(packet(submit(data))))
        except (TypeError,ValueError,KeyError,AttributeError,RecursionError,OverflowError,EngineUnavailable) as exc:
            self.respond(canonical({"error":str(exc)[:500]}),status=422)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port",type=int,default=3030)
    parser.add_argument("--output",type=Path)
    args = parser.parse_args()
    if args.output:
        build(args.output)
    else:
        Server(("127.0.0.1",args.port),Handler).serve_forever()
