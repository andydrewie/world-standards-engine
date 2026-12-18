"""Verify the complete precomputed book without trusting its own counts.

Only supply synthetic research editions from a trusted source. This checks
a committed digest, all stored references and a new sample of live results.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import gzip
import json
from pathlib import Path
import sys

from apps.commerce.archive import restore
from wse.commerce import interface, wire


def inspect(path):
    pin=json.loads(Path(__file__).with_suffix(".json").read_bytes())
    wire.need(path.stat().st_size<3_000_000,"unexpected archive size")
    packed=path.read_bytes()
    wire.need(sha256(packed).hexdigest()==pin["gzipSha256"],"compressed edition differs")
    data=gzip.decompress(packed)
    wire.need(sha256(data).hexdigest()==pin["jsonSha256"],"decoded edition differs")
    book=json.loads(data,object_pairs_hook=wire._object)
    wire.exact(book,("rows","index","counts","version"),"book")
    wire.need(book["version"]=="review-edition/1","book format")
    references=set()
    permissions=0
    for i,r in enumerate(book["rows"]):
        if type(r) is dict:
            refs=list(r.values())
            if "permissions" in r:
                value=restore(book,r["permissions"])
                wire.need(type(value) is dict and value and all(v is False for v in value.values()),
                          "unexpected permission")
                permissions+=1
        elif type(r) is list:
            refs=r
        else:
            wire.need(type(r) in (int,str,bool,type(None)),"bad stored value")
            wire.clean(r)
            continue
        wire.need(all(type(k) is int and 0<=k<i for k in refs),"cyclic or invalid index")
        references.update(refs)
    families=defaultdict(list)
    query=Counter()
    for key,k in book["index"].items():
        op,args=wire.decode(key)
        wire.need(wire.canonical([op,args]).decode()==key,"unexpected lookup encoding")
        query[op]+=1
        wire.need(type(k) is int and 0<=k<len(book["rows"]),"unavailable result")
        references.add(k)
        families[op].append((args,k))
    wire.need(references==set(range(len(book["rows"]))),"orphan values in book")
    wire.need(dict(query)==book["counts"]==pin["counts"],"incomplete catalog")
    samples=0
    for op,rows in families.items():
        for i in sorted({0,len(rows)//2,len(rows)-1}):
            arg,key=rows[i]
            v=interface.run(op,**arg)
            wire.need(wire.canonical(v)==wire.canonical(restore(book,key)),"live comparison changed "+op)
            samples+=1
    return dict(catalog=len(families),queries=sum(query.values()),references=len(references),
                distinctPermissionEntries=permissions,liveSamples=samples,**pin)


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("expected a locally built .json.gz edition")
    print(json.dumps(inspect(Path(sys.argv[1])),sort_keys=True))
