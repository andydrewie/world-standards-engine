"""Review fictional global commerce cases locally. No execution interface."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from . import interface as api
from . import wire
from .terminal import brief


def parser():
    program = argparse.ArgumentParser(prog="python -m wse.commerce",
        description="Local, advisory commerce reviews. JSON on stdout. Use only synthetic files. "
                    "A file named - means stdin. Approval and execution remain external.",
        epilog="Start with demo changed-user --brief en or history --date 2025-04-09 --brief zh.")
    sub = program.add_subparsers(dest="op", required=True)

    def command(key, helptext, *args, short=False):
        p = sub.add_parser(key, help=helptext,description=helptext,allow_abbrev=False)
        for field in args:
            p.add_argument(field)
        if short:
            p.add_argument("--brief", choices=("en","zh"), help="show a summary instead of machine JSON")
        return p

    command("list","List the bilingual cases, predecessors, historical desks and access conditions", short=True)
    command("example","Emit an unmodified synthetic request", "name")
    command("demo","Evaluate a named transaction", "name",short=True)
    command("pair","Compare a named transaction with its listed predecessor", "name",short=True)
    command("evaluate","Evaluate a local proposal file", "packet",short=True)
    command("compare","Re-evaluate two versions and retain unresolved earlier findings", "before","packet",short=True)
    command("queue","Contrast two serialized internal reviews against stale snapshots","name",short=True)
    p = command("inspection","Public-inspection review cues up to one instant",short=True)
    p.add_argument("--at",default="2026-11-16T21:15:11Z",help="ISO instant with seconds and UTC offset")
    for key,desc in (("wire","Project a lender file at a single minute"),("wire-example","Synthetic lender evidence with receipt times")):
        p=command(key,desc,"name",short=key=="wire")
        p.add_argument("--at",default="12:45",help="New York local minute HH:MM on June 4, 2026")
    command("wire-review","Check a dated lender file and commitment record","packet",short=True)
    command("objection","Compare an order with the retained objection status","name",short=True)
    command("objection-example","Emit the synthetic custodian packet","name")
    command("objection-anchor","Emit its synthetic independent checkpoint","name")
    command("objection-review","Compare an order with a separately authorized record of objections",
            "packet","anchor",short=True)
    command("continuation","Check provision from a prior reservation","name",short=True)
    command("continuation-example","Emit a synthetic prior allocation file","name")
    command("continuation-review","Review admission paths, earlier service and proposed order","packet",short=True)
    command("service","Reconcile earlier rights and actual service before a repeat order", "name", short=True)
    command("service-example","Synthetic prior-pool review file", "name")
    command("service-review","Check an earlier service representation and the order together", "packet", short=True)
    command("principal","Review for whom a data-center order is placed", "name", short=True)
    command("principal-example","Synthetic role, service and opinion file", "name")
    command("principal-review","Apply the supplemental on-behalf inquiry", "packet", short=True)
    command("borrowing","Compare minimum, ceiling, request time and continuing conditions", "name", short=True)
    command("borrowing-example","Synthetic borrowing with separate limit and receipt evidence", "name")
    command("borrowing-review","Examine a fictional request against the expanded documentary profile", "packet", short=True)
    command("draw","Compare selected lender evidence and post-draw deadlines", "name", short=True)
    command("draw-example","Sample of an invented funding file", "name")
    command("draw-review","Check a fictional cluster funding record", "packet", short=True)
    command("values","Reconcile invoice, port and licensed values and separate movements", "name", short=True)
    command("values-example","Synthetic business and valuation file", "name")
    command("values-register","Independent reference pair for a named synthetic sample", "name")
    command("value-review","Compare an invented domestic source inspection to an external register",
            "packet","register",short=True)
    p = command("mentions","Find reported names in selected public lists, with no implied transaction",short=True)
    p.add_argument("--date",default=api.history.LAST)
    p.add_argument("--party",help="exact spelling as reported, including corporate suffix where applicable")
    command("batch-example","Emit synthetic export requests and a shared schedule","name")
    command("batch-register","Emit a trusted receipt for a named example only","name")
    command("batch","Review proposed exports against their shared balance","name",short=True)
    command("balance","Check one scoped export batch against a separately retained receipt",
            "packet","register",short=True)
    command("sequence-example","Emit synthetic chronological packets", "name")
    command("sequence-register","Illustrative external register for a named example only", "name")
    command("sequence","Compare all prior revisions to a named candidate", "name",short=True)
    command("reconcile","Check the entire submitted sequence against a separately trusted ordered register",
            "packet","register",short=True)
    command("amend","Read a JSON object of changed field paths from a second file. Retain the evidence.", "packet","edits")
    p = command("replay","Check a saved report against a fresh evaluation", "packet","report")
    p.add_argument("--digest",help="trusted SHA-256 from a separate record")
    p = command("schema","Export the JSON Schema. The runtime also enforces cross-field conditions.")
    p.add_argument("kind",choices=api.SCHEMAS)
    command("registry","Inspect implemented conditions and their sources")
    command("role-example","Emit an order, authorized source fields and attributed opinions","name")
    command("roles","Check the parties behind a fictional order","name",short=True)
    command("role-review","Recheck an order against submitted role and opinion files","packet",short=True)
    command("facility-example","Emit a linked file for four desks","name")
    for op,field in (("joint","name"),("facility","packet")):
        p = command(op,"Evaluate a linked " + ("example" if op=="joint" else "file") +
                    " and preserve the separate bank deadline",field,short=True)
        p.add_argument("--details",action="store_true",help="include all four complete reports")
    for op,helptext in (("history","Review public facts and dated notices for one desk"),
                        ("matrix","Compare the six historical roles retrospectively"),
                        ("map","Inspect public relationships and uncertainty at the cutoff")):
        p = command(op,helptext, short=op!="matrix")
        p.add_argument("--date",default=api.history.LAST,help="inclusive YYYY-MM-DD")
        if op != "matrix":
            p.add_argument("--since",help="compare with an earlier cutoff")
        if op == "history":
            p.add_argument("--actor",choices=api.desk.ROLE,default="exporter")
            p.add_argument("--mode",choices=api.history.MODES,default="A")
        if op == "map":
            p.add_argument("--lane",choices=api.ecosystem.LANES.values())
            p.add_argument("--party",help="exact node name from the dated graph")
            p.add_argument("--status",choices=api.ecosystem.STATUS)
    p = command("trial","Contrast four information conditions on one fictional history","name",short=True)
    p.add_argument("--date", help="defaults to the selected experiment's focus date")
    p.add_argument("--actor",choices=api.desk.ROLE,default="exporter")
    p = command("notice","Check a notice, its receipt, action and correction","name",short=True)
    p.add_argument("--date",default=api.notice.DEADLINE)
    p.add_argument("--actor",choices=api.notice.ACTORS,default="exporter")
    p = command("intake","Draft proposed terms from trusted, synthetic originals. Confirm separately.","packet")
    p.add_argument("--source",action="append",nargs=2,metavar=("KIND","PATH"),
                  help="text, pdf, image, audio or video. Repeat up to eight total.")
    p.add_argument("--text",action="append",help="synthetic passage. Prefer --source text FILE for sensitive shells.")
    command("confirm","Bind an inspected draft and explicit resolution to the original file.","packet","draft","resolution")
    command("trace","Import a sample EPCIS batch. For other files see python -m wse.commerce.epcis --help.",
            "name",short=True)
    command("disclosure","Compare withholding with one authorized fictional custody summary. Optional cryptography.")
    p = command("receiver","Try one authorized, signed delivery and replay on a second connection.")
    p.add_argument("name",nargs="?",default="complete")
    p.add_argument("--date",default=api.notice.DEADLINE)
    p = command("option","At the fictional deadline, compare a desk with network access. See wse.commerce.option for custom stresses.","name",short=True)
    p.add_argument("--baseline",default="C",choices=("A","C"))
    p = command("lease","Stress a public secured note against hypothetical lease milestones",short=True)
    p.add_argument("--as-of",default="2026-11-05",help="public document cutoff YYYY-MM-DD")
    p.add_argument("--final-commencement",default="2029-10-31",help="hypothesis YYYY-MM-DD or unknown")
    p.add_argument("--credits-end",default="2029-10-31",help="hypothesis YYYY-MM-DD or unknown")
    p.add_argument("--exception",choices=api.LEASE_EXCEPTIONS)
    p = command("serve","Serve the private application only on 127.0.0.1")
    p.add_argument("--port",type=int,default=8781,help="0 selects any available port")
    return program


def execute(args, stdin):
    v = vars(args).copy()
    op = v.pop("op")
    language = v.pop("brief",None)
    received = False

    def read(path, limit=wire.MAX_BYTES):
        nonlocal received
        if path == "-":
            wire.need(not received,"only one source can be stdin")
            received=True
            raw = stdin.read(limit+1)
        else:
            with Path(path).open("rb") as stream:
                raw = stream.read(limit+1)
        wire.need(len(raw)<=limit,"file exceeds the review limit")
        return raw

    for key in ("packet","before","report","resolution","draft","edits","register","anchor"):
        if key in v:
            data = read(v[key])
            v[key] = wire.decode(data) if key=="edits" else data.decode("utf-8")
    if op in ("objection-example","objection-anchor"):
        packet,anchor=api.objection_examples.example(v["name"])
        result=packet if op=="objection-example" else anchor
    elif op=="objection-review":
        # Two separate operator files. Never expose the authority input on a
        # network endpoint. Only named synthetic pairs enter the browser.
        from . import objection
        result=objection.review(wire.decode(v["packet"]),wire.decode(v["anchor"]))
    elif op=="receiver":
        from . import receiver
        wire.need(v["name"] in api.notice.CASES,"unknown receipt")
        result=receiver.demo(v["name"],v["date"])
    elif op=="disclosure":
        from . import privacy
        wire.need(privacy.Ed25519PrivateKey is not None, "the optional cryptography package is required")
        result = privacy.custody_demo()
    elif op=="intake":
        from . import capture, intake
        texts,files=v["text"] or [],v["source"] or []
        wire.need(1<=len(texts)+len(files)<=8,"supply one to eight trusted sources")
        packet=wire.decode(v["packet"])
        sources=intake.text_sources(texts) if texts else []
        for kind,path in files:
            sources.append(intake.source(read(path,capture.MAX_BYTES), kind))
        result=intake.draft(packet,sources)
    else:
        result=api.run(op,**v)
    if language:
        return "\n".join(brief(op,result,language)).encode("utf-8")
    return wire.canonical(result)


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.op=="serve":
            from .server import serve
            serve(args.port)
            return 0
        sys.stdout.buffer.write(execute(args,sys.stdin.buffer)+b"\n")
        return 0
    except BrokenPipeError:
        return 0
    except KeyboardInterrupt:
        return 130
    except (ValueError,OSError,RuntimeError,RecursionError) as ex:
        message = ("Cannot read the local file or bind the loopback service." if isinstance(ex,OSError)
                   else "Expected UTF-8 input." if isinstance(ex,UnicodeError) else str(ex)[:400])
        print(json.dumps(dict(error=message,decision=None,permissions=api.ecosystem.DENIED),
                         ensure_ascii=True),file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
