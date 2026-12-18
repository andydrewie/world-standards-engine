"""Losslessly pack exact, precomputed results. Nothing here evaluates a decision in JS."""
from __future__ import annotations

import argparse
from base64 import b64encode
from collections import Counter
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys

from wse.commerce import interface as api, engine, wire, history, ecosystem, notice
from .presentation import page


class Archive:
    """Intern the repeated JSON subtrees. Type tags keep 0, False and null distinct."""
    def __init__(self):
        self.rows=[]
        self.by_value={}
        self.queries={}
        self.counts=Counter()

    def store(self,value):
        t=type(value)
        if t is dict:
            data=tuple((k,self.store(v)) for k,v in sorted(value.items()))
        elif t in (tuple,list):
            data=tuple(self.store(v) for v in value)
            t=list
        else:
            wire.need(t in (type(None),bool,int,str),"unsupported primitive")
            if t is int:
                wire.need(abs(value)<=wire.MAX_INTEGER,"nonportable integer in offline edition")
            data=value
        mark=(t,data)
        k=self.by_value.get(mark)
        if k is None:
            k=len(self.rows)
            self.by_value[mark]=k
            self.rows.append(dict(data) if t is dict else data)
        return k

    def add(self,op,args,value):
        q=wire.canonical([op,args]).decode()
        wire.need(q not in self.queries,"duplicate query")
        self.queries[q]=self.store(value)
        self.counts[op]+=1

    def data(self):
        return wire.canonical(dict(version="review-edition/1",counts=self.counts,rows=self.rows,index=self.queries))


def restore(data,k):
    record=data["rows"][k]
    if type(record) is dict:
        return {field:restore(data,v) for field,v in record.items()}
    if type(record) is list:
        return [restore(data,i) for i in record]
    return record


def compile_book():
    stamp=engine.source_manifest()
    book=Archive()
    catalog=api.catalog()
    book.add("list",{},catalog)

    for item in catalog["cases"]:
        for op in ("example","demo","pair"):
            if op=="pair" and not item["previous"]:
                continue
            name=item["id"]
            book.add(op,{"name":name},api.run(op,name=name))
    for item in catalog["queues"]:
        book.add("queue",dict(name=item["id"]),api.run("queue",name=item["id"]))
    for at in catalog["inspectionTimes"]:
        book.add("inspection",dict(at=at),api.run("inspection",at=at))
    for item in catalog["wires"]:
        for at in catalog["wireMinutes"]:
            args=dict(name=item["id"],at=at)
            book.add("wire",args,api.run("wire",**args))
    for group,prefix in [("principals","principal"),("borrowings","borrowing"),("services","service"),("continuations","continuation")]:
        for item in catalog[group]:
            for op in (prefix+"-example",prefix):
                book.add(op,{"name":item["id"]},api.run(op,name=item["id"]))
    for item in catalog["objections"]:
        book.add("objection",{"name":item["id"]},api.run("objection",name=item["id"]))
    for item in catalog["draws"]:
        for op in ("draw-example","draw"):
            book.add(op,{"name":item["id"]},api.run(op,name=item["id"]))
    for item in catalog["valuations"]:
        for op in ("values-example","values-register","values"):
            book.add(op,{"name":item["id"]},api.run(op,name=item["id"]))
    for item in catalog["balances"]:
        for op in ("batch-example","batch-register","batch"):
            book.add(op,{"name":item["id"]},api.run(op,name=item["id"]))
    for item in catalog["sequences"]:
        for op in ("sequence-example","sequence-register","sequence"):
            book.add(op,{"name":item["id"]},api.run(op,name=item["id"]))
    for item in catalog["roles"]:
        for op in ("role-example","roles"):
            book.add(op,{"name":item["id"]},api.run(op,name=item["id"]))
    for item in catalog["joint"]:
        args=dict(name=item["id"],details=False)
        book.add("joint",args,api.run("joint",**args))
        args=dict(name=item["id"])
        book.add("facility-example",args,api.run("facility-example",**args))
    from itertools import product
    terms=catalog["lease"]
    for cutoff,first,last,reason in product(terms["asOf"],terms["dates"],terms["dates"],(None,*terms["exceptions"])):
        args=dict(as_of=cutoff,final_commencement=first,credits_end=last,exception=reason)
        book.add("lease",args,api.run("lease",**args))
    for name in catalog["trace"]:
        book.add("trace",dict(name=name),api.run("trace",name=name))
    print("Transactions, linked capital and trace records",book.counts,flush=True)

    # Work with one dated materialization per day. Only the 24 full desk
    # projections are stored. Verify reconstruction against history.view.
    material=history._data()
    for d in catalog["calendar"]:
        book.add("mentions",dict(date=d,party=None),api.listings.select(d,rows=material[2]))
        matrix=history.matrix(d, _material=material)
        base=history.view(d, "observer", "B", _material=material)
        book.add("map",dict(date=d,lane=None,status=None,since=None,party=None),
                 ecosystem.index(d,rows=material[2]))
        # Public information remains identical across desks. Any difference in
        # the eight evidence requests or receipt filters must break compilation.
        for actor, modes in matrix["desks"].items():
            for mode,review in modes.items():
                payload={**base,"role":api.desk.role(actor),"evaluation":review}
                del payload["digest"]
                payload["digest"]=wire.sha(payload)
                if actor=="exporter" and mode=="A":
                    wire.need(payload==history.view(d,actor,mode,_material=material),"role replay drift")
                book.add("history",dict(date=d,actor=actor,mode=mode,since=None),payload)
    print("Public evidence and historical desk",book.counts,flush=True)

    for item in catalog["scenes"]:
        for a in ("A","C"):
            args=dict(name=item["id"],baseline=a)
            book.add("option",args,api.run("option",**args))
        for d in api.scenarios.dates(item["start"],item["end"]):
            for actor in api.desk.ROLE:
                args=dict(name=item["id"],date=d,actor=actor)
                book.add("trial",args,api.run("trial",**args))
    print("Daily experiments",book.counts,flush=True)

    # Synthetic agreements reuse the same three merchant packets. Cache only
    # on exact packet bytes and check a direct public call for every case.
    reports={}
    for name in notice.CASES:
        register=notice.register(name)
        notice._authenticated(name,register)
        for n in range(1,16):
            on=f"2026-12-{n:02d}"
            packet=notice._packet(name,on)
            key=wire.sha(packet)
            if key not in reports:
                reports[key]=engine.evaluate(packet)
            for actor in notice.ACTORS:
                view=notice._project(register,packet,on,actor)
                ans=notice._result(view,reports[key])
                if n==15:
                    wire.need(ans==notice.demo(name,on,actor),"agreement replay drift")
                book.add("notice",dict(name=name,date=on,actor=actor),ans)
    print("Agreements",book.counts,flush=True)
    wire.need(engine.source_manifest()==stamp,"an implementation file changed during compilation")
    return book


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--book",type=Path,required=True,help="Private .json.gz data path")
    parser.add_argument("--build",action="store_true",help="Re-evaluate named cases before writing")
    parser.add_argument("--out",type=Path,help="Standalone HTML file")
    parser.add_argument("--lang",choices=("en","zh"),default="en")
    parser.add_argument("--site",action="store_true")
    args=parser.parse_args()
    if args.build:
        b=compile_book()
        raw=b.data()
        book=json.loads(raw)
        wire.need(wire.canonical(restore(book,book["index"]['["list",{}]']))==wire.canonical(api.catalog()),
                  "broken index")
        compressed=gzip.compress(raw,mtime=0)
        args.book.write_bytes(compressed)
        print("Unpacked bytes",len(raw),"Index",len(book["index"]),flush=True)
    else:
        compressed=args.book.read_bytes()
    print("Edition",sha256(compressed).hexdigest(),len(compressed),"bytes")
    if args.out:
        assembled=page(book=b64encode(compressed).decode("ascii"),lang=args.lang,site=args.site)
        args.out.write_bytes(assembled)
        print("Standalone HTML",len(assembled),"bytes")


if __name__=="__main__":
    main()
