"""Trace dated Apple program disclosures to issuer research questions, without inferring orders."""
import argparse
import json
from .portfolio import require
from .records import ROOT, index_unique, load

BASE = ROOT/"research/decision/apple/supplier.json"


def profiles():
    study = load(BASE)
    sources = index_unique(study["sources"],"buyer source")
    issuers = {p.stem:load(p) for p in (ROOT/"cases/tw20/issuers").glob("*.json")}
    register = load(ROOT/"research/decision/network/apple-list.json")
    listed = {r["code"]:dict(**r, period=register["period"],source=register["source"],
                             url=register["url"]+f'#page={r["page"]}',sha256=register["sha256"])
              for r in register["rows"]}
    require(listed.keys() <= issuers.keys() and len(listed)==len(register["rows"]), "Supplier list mapping")
    joins = {}
    for row in study["cohort"]:
        code = row["code"]
        require(code not in joins and issuers[code]["name"]==row["name"], "Check issuer mapping")
        issuer = issuers[code]
        claims = []
        if row["match"]=="named":
            claims.append(dict(kind="Renewable electricity commitment",asOf=study["asOf"],
                               **{k:row[k] for k in ("source","label","scope","locator","page")}))
        for claim in study["otherCommitments"]:
            if claim["code"]==code:
                claims.append({k:v for k,v in claim.items() if k!="code"})
        for c in claims:
            src=sources[c["source"]]
            c.update(url=src["url"]+f'#page={c["page"]}', sha256=src["sha256"])
        joins[code]=dict(code=code, name=row["name"], registeredName=row["nameZh"],
                         sector=issuer["sector"], relationship="name-match" if claims or code in listed else "unresolved",
                         supplierListing=listed.get(code),
                         commitments=claims, siteVerified=None, fulfillment=None, orderValue=None, premium=None,
                         separateExamples=[dict(id=p["id"],question=p["title"]) for p in issuer["packages"]])
    require(joins.keys()==issuers.keys(),"Incomplete issuer crosswalk")
    return joins


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("code",nargs="?",help="TWSE issuer code")
    parser.add_argument("--source", help="Which issuer leads depend on a dated source ID?")
    args=parser.parse_args()
    data=profiles()
    if args.code and args.code not in data:
        parser.error("Issuer outside the research set")
    rows=[v for k,v in data.items() if (not args.code or args.code==k) and
          (not args.source or (v["supplierListing"] or {}).get("source")==args.source or
           any(c["source"]==args.source for c in v["commitments"]))]
    if not rows:
        parser.error("No matching lead in the reviewed records")
    print(json.dumps(dict(buyer="Apple",limit="Dated public names only. Confirm legal entity, orders, sites and current terms. "
                          "Separate research questions inherit no customer requirement.",results=rows),
                     ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
