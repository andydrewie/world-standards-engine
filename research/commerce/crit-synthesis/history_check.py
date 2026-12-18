"""Count information contrasts in the retrospective replay. Read the current local edition only."""
from datetime import date, timedelta
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path.cwd()))
from wse.commerce import history, desk
from wse.commerce.wire import need

baseline = json.loads(Path("research/commerce/replay/current.json").read_bytes())
data = history._data()
events, _, rows = data
days = {history.FIRST, history.LAST}
days.update(r["publicOn"] for r in events)
days.update(r["known"] for r in rows)
days.update(r["eventDate"] for r in events if r["id"] in desk.DIRECT)
days.update((date.fromisoformat(d) - timedelta(days=1)).isoformat() for d in sorted(days))
days = sorted(day for day in days if day >= history.FIRST)
public, snapshots = set(), set()
comparisons = contrasts = cells = 0
for day in days:
    arms = history.matrix(day, _material=data)["desks"]
    for panel in arms.values():
        comparisons += 1
        contrasts += len({panel[a]["informationDigest"] for a in "ACD"}) > 1
        for view in panel.values():
            # Collapse the as-of corpus, ignoring repeated roles and prior private receipt
            # timing once the same notice has been disclosed. Never equate this with action.
            cells += 1
            public.add(view["publicRecordDigest"])
            early = tuple(r["id"] for r in view["noticeView"] if r["publicRecord"] is None)
            snapshots.add((view["publicRecordDigest"], early))
need(cells == baseline["denominators"]["views"], "edition or role counts changed")
print(baseline["edition"], "total map rows", len(rows))
print("Calendar boundaries", len(days), "cells", cells)
print("Public digests", len(public), "adding combinations with still-unpublished instructions", len(snapshots))
print("A/C/D groups by date and role", comparisons, "unequal information digests", contrasts)
for when in ("2025-04-08", "2025-04-09", "2025-04-15", "2026-01-12", "2026-01-13", "2026-05-11", "2026-05-12"):
    v = history.view(when, "observer", "B", _material=data)
    evidence = {r["id"] for r in v["public"]} | set(v["ecosystem"]["ids"])
    milestones = [k for k in ("h20-notice", "h20-estimate", "FD-016", "FD-019") if k in evidence]
    need(("h20-notice" in evidence) == (when >= "2025-04-15"), "notice clock")
    need(("h20-estimate" in evidence) == (when >= "2025-04-15"), "estimate clock")
    need(("FD-016" in evidence) == (when >= "2026-01-13"), "correspondence clock")
    need(("FD-019" in evidence) == (when >= "2026-05-12"), "proxy clock")
    print(when, len(v["public"]), "public events", len(v["ecosystem"]["ids"]), "map rows", milestones)
