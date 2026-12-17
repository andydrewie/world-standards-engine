"""A supplementary view of public lists. Never turn a mention into a shipment."""
from hashlib import sha256

from . import ecosystem, wire
from .wire import need

LOCK = "f994e5452f42c63b67b8b17a81ee3836a578be0a4a7979acebba6ad5604a5a00"


def select(on, name=None, *, rows=None):
    need(ecosystem.FIRST <= wire.day(on) <= ecosystem.LAST, "outside study")
    need(name is None or type(name) is str and 0 < len(name.strip()) <= 160, "invalid organization")
    raw = (ecosystem.ROOT/"mentions/mentions.json").read_bytes()
    need(sha256(raw).hexdigest()==LOCK, "public references changed")
    full = wire.decode(raw)
    pool = ecosystem.records() if rows is None else rows
    parents = {p["id"]:p for p in pool if p["known"]<=on}
    items = []
    for r in full["lists"]:
        if r["known"]>on or r["member"] not in parents:
            continue
        if name is not None and name not in r["names"]:
            continue
        p = parents[r["member"]]
        need(p["sha256"]==r["sha256"], "unbound source list")
        items.append({**r, "available":max(p["known"], r["known"]), "url":p["url"], "issuer":p["issuer"],
                      "lane":p["lane"], "maySatisfyTransaction":False})
    items.sort(key=lambda r:(r["available"], r["id"]), reverse=True)
    out = dict(version=full["format"], scope=full["scope"], asOf=on,
               name=name, lists=items, coverage="partial", permissions=ecosystem.DENIED.copy(),
               counts=dict(groups=len(items),mentions=sum(len(r["names"]) for r in items),
                           publications=len({r["sha256"] for r in items})))
    return {**out,"digest":wire.sha(out)}
