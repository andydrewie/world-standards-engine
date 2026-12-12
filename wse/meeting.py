"""Compile a simulated decision packet for a meeting or verify its event history."""
import argparse
from pathlib import Path
from .commitment import example
from .commitment_brief import brief
from .followthrough import start, journey, step, reopen
from .records import canonical, load


def report(doc):
    from adapters.board_xbrl import commitment_zip
    v = doc["versions"][-1]
    return commitment_zip(v["proposal"], v["assessment"])


def template():
    p = example()
    p["records"] = []
    for o in p["options"]:
        for name in ("community","transfer","grant"):
            o[name] = None
        for lane in ("labor","environment","rights"):
            for name in o[lane]:
                if name!="flex":
                    o[lane][name] = None
    p["id"] = "NEW-01"
    return p


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--stage",type=int,choices=range(5))
    mode.add_argument("--proposal",type=Path)
    mode.add_argument("--resume",type=Path)
    mode.add_argument("--template",type=Path)
    parser.add_argument("--head")
    parser.add_argument("--event",type=Path,action="append",default=[])
    parser.add_argument("--save",type=Path)
    parser.add_argument("--brief",type=Path)
    parser.add_argument("--xbrl",type=Path)
    parser.add_argument("--language",choices=["en","zh-Hant"],default="en")
    args = parser.parse_args()
    if args.head and not args.resume:
        parser.error("Supply --resume to check a retained head")
    if args.template:
        p = template()
        with args.template.open("xb") as f:
            f.write(canonical(p)+b"\n")
        return
    if args.resume:
        doc = reopen(load(args.resume), args.head)
    elif args.proposal:
        doc = start(load(args.proposal))
    else:
        doc = next(d for i,d in enumerate(journey()) if i==args.stage)
    for path in args.event:
        doc = step(doc,load(path))
    if args.brief:
        with args.brief.open("xb") as f:
            f.write(brief(doc,args.language).encode())
    if args.xbrl:
        projection = report(doc)
        with args.xbrl.open("xb") as f:
            f.write(projection)
    if args.save:
        with args.save.open("xb") as f:
            f.write(canonical(doc)+b"\n")
    print(doc["head"])


if __name__=="__main__":
    main()
