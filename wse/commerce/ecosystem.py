"""Public corporate claims. These records cannot satisfy any merchant requirement.

Apply the knowledge date *before* connecting sources. Compute conservative overlap
groups to prevent one filing, report or annex masquerading as many observations.
Never infer a transfer or a private relationship by walking a corporate path.
"""
from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
from pathlib import Path
import re
from urllib.parse import urlsplit

from .wire import day, decode, exact, need, sha

ROOT = Path(__file__).resolve().parents[2] / "research" / "commerce"
LOCK = ROOT / "replay" / "lock.json"
LANES = dict(UP="upstream", DN="downstream", CT="controls", FN="finance", EN="environment", CR="critique", FD="findings")
STATUS = ("documented","plausible","hypothetical","allegation","unknown")
FIELDS = ("id","known","period","from","to","relationship","status","en","zh","limit","limitZh",
          "source","issuer","url","locator","sha256","root")
FIRST, LAST = "2018-01-01", "2026-12-17"
DENIED = dict(approve=False,authorize=False,execute=False,release=False)
PREMISE = "Public statements may guide an inquiry. No named transaction, customer allocation or serial is imputed."


def read_checked(name, base=ROOT):
    """The committed lock is an assumption. A digest is not an authentication service."""
    hashes = decode((base / "replay" / "lock.json").read_bytes())
    need(name in hashes, "unknown aggregation source")
    raw = (base / name).read_bytes()
    need(hashes[name] == hashlib.sha256(raw).hexdigest(), f"unexpected source content for {name}")
    return raw


def records():
    claims, publications = {}, {}
    notes=decode(read_checked("replay/annotations.json"))
    for prefix,topic in LANES.items():
        rows = decode(read_checked(f"nv-{topic}/ecosystem.json"))
        need(type(rows) is list and rows,"empty research lane")
        for r in rows:
            exact(r, FIELDS, "public observation")
            key = r["id"]
            need(all(type(v) is str and v.strip() for v in r.values()),"missing source detail")
            need(re.fullmatch(prefix + r"-[0-9]{3}",key) and key not in claims,"ambiguous source key")
            # These project the same publication without later comparisons or
            # hindsight in a locator. Never move a knowledge date earlier.
            if key in notes:
                patch=notes.pop(key)
                need(set(patch)<={"limit","limitZh","en","zh","locator","known"} and
                     patch.get("known",r["known"])>=r["known"] and
                     all(type(t) is str and t.strip() for t in patch.values()),"invalid dated presentation")
                r={**r,**patch}
            need(r["status"] in STATUS and FIRST <= day(r["known"]) <= LAST,"status or date outside study")
            u = urlsplit(r["url"])
            need(u.scheme == "https" and u.hostname and not u.username and not u.password
                 and re.fullmatch("[0-9a-f]{64}",r["sha256"]),"invalid discovery receipt")
            need(publications.setdefault(r["sha256"], r["known"]) == r["known"],
                 "same receipt given inconsistent dates")
            claims[key] = {**r, "lane":topic}
    need(not notes,"unapplied date qualification")
    return sorted(claims.values(),key=lambda x:(x["known"],x["id"]))


def reconcile(rows):
    """Connected components of known overlap are not a count of independent claims."""
    parent,first = {},{}

    def head(value):
        while parent[value]!=value:
            value = parent[value]
        return value

    for x in rows:
        ident = x["id"]
        parent[ident] = ident
        for k in ("url","root","sha256"):
            other = first.setdefault((k,x[k]),ident)
            u,v = sorted((head(other),head(ident)))
            parent[v] = u
    # Some issuers deliver the same filing under two URLs, others attach
    # an exhibit. Preserve both receipts. Link only after BOTH are known.
    for alias in decode(read_checked("replay/overlap.json")):
        a,b = alias["left"],alias["right"]
        if a in parent and b in parent:
            u,v = sorted((head(a),head(b)))
            parent[v] = u
    groups = defaultdict(list)
    for r in rows:
        groups[head(r["id"])].append(r["id"])
    # Group IDs are local to a cutoff. The same repeated claim can be recognized
    # by different spellings or by a second delivery of the same original.
    return {k: group for group in groups.values() for k in group}


def index(on, *, lane=None, party=None, status=None, since=None, rows=None):
    need(FIRST <= day(on) <= LAST,"ecosystem date out of range")
    need(since is None or FIRST <= day(since) < on,"invalid previous date")
    need(lane is None or lane in LANES.values(),"unknown lane")
    need(status is None or status in STATUS,"unknown status")
    need(party is None or (type(party) is str and len(party)<=180 and party.strip()),"invalid party")
    available=[r for r in (records() if rows is None else rows) if r["known"]<=on]
    family=reconcile(available)
    selected=[r for r in available if (not lane or r["lane"] == lane)
              and (not party or party in (r["from"],r["to"]))
              and (not status or r["status"]==status)
              and (not since or r["known"]>since)]
    edges = []
    nodes = Counter()
    for row in reversed(selected):
        key=row["id"]
        edges.append({**row, "overlap":family[key][0],"scope":"public-context",
                      "maySatisfyTransaction":False,"access":"public-reference-only"})
        nodes.update({row["from"],row["to"]})
    used = {r["overlap"] for r in edges}
    out = dict(version="public-evidence/1",asOf=on, since=since, lane=lane, party=party, status=status,
               nodes=dict(sorted(nodes.items())), links=edges,
               overlapGroups={k:family[k] for k in sorted(used)},
               counts={"observations":len(edges), "publicAddresses":len({r["url"] for r in edges}),
                       "byteReceipts":len({r["sha256"] for r in edges}), "overlapGroups":len(used),
                       "byStatus":dict(Counter(r["status"] for r in edges))},
               limit=PREMISE, permissions=dict(DENIED))
    out["digest"]=sha(out)
    return out
