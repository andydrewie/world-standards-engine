"""Map each dated claim to its evidence. Keep later narrative fields out of earlier packets."""
from .portfolio import bilingual, day, require
from .records import ROOT, index_unique
from .retrospective import BASE, read_pinned

ORDER = ("tsmc-recovery", "umc-growth", "mailiao", "tsmc-power", "umc-rights", "fubon")


def assemble(incidents):
    sources = {}
    for group in ("continuity", "value", "power", "mailiao", "bank"):
        raw = read_pinned(BASE/group/"sources.json")["sources"]
        sources[group] = index_unique(raw,"receipt") if isinstance(raw,list) else raw
    for group, incident in (("rights","rights-umc"), ("banks","bank-fubon-2012")):
        sources[group] = {str(i):s for i,s in enumerate(incidents[incident]["sources"])}
    for name in ORDER:
        c = read_pinned(ROOT/"cases/replay"/(name+".json"))
        rows = []
        for text in [c["company"], c["title"], *c["questions"].values(), *(o["label"] for o in c["options"])]:
            bilingual(text)
        for e in c.pop("events"):
            group, key = e["ref"].split("/")
            receipt = sources[group][key]
            known = day(e.get("known") or receipt.get("knownBy") or receipt.get("date"))
            bilingual(e["note"])
            require(receipt["url"].startswith("https://") and len(receipt["sha256"])==64,
                    "Missing primary source receipt")
            rows.append(dict(id=e["ref"]+"/"+e["key"], actor=c["actor"], scope=c["scope"],
                             source=receipt["url"], locator=receipt["locator"], sha256=receipt["sha256"],
                             **{**e, "known":known}))
        yield dict(c,records=rows)
