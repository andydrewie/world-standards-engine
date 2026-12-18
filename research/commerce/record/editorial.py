"""Rebuild three claims susceptible to role, date and attribution errors.

Retained inputs are private synthetic records. These are post-review checks.
No reliance on the current example builder, activity data or a live account.
"""

import argparse
from base64 import b64decode
from datetime import date, timedelta
from hashlib import sha256
from itertools import product
import json
import lzma
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def expect(condition, message):
    if not condition:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def row(file, ident):
    with lzma.open(ROOT / "rights-test" / (file + ".jsonl.xz")) as stream:
        match, = (r for r in map(json.loads, stream) if r["id"] == ident)
        return match


def roles():
    case = json.loads(row("cases", "I01")["request"])
    register = case["principal"]["roles"]
    proposal = register["merchant"]["proposal"]["roles"]
    controller, user = proposal["controller"], proposal["endUser"]
    equity = register["merchant"]["regulatory"]["ownership"]["stakes"]
    titles = {field["party"] for field in register["fields"] if field["field"] == "title.owner"}
    expect(titles == {proposal["owner"]} == {"maker"}, "supplied title for proposed equipment")
    expect((controller, user) == ("owner", "customer"), "controller and user IDs")
    expect(equity == [{"bps":10000, "entity":user, "owner":controller}], "sole shareholder")
    controls = ROOT/"record"/"interests.json"
    subsequent = json.loads(controls.read_text())
    for ident, issuer in (("accountAsReviewer",user), ("accountAffiliateReviewer",controller)):
        first = row("raw-cautions", ident)
        for item in case["attestations"]:
            if item["role"] == "reviewer":
                item["issuer"] = issuer
        expect(sha256(canonical(case)).hexdigest() == first["requestSha256"], "changed control")
        signed = json.loads(b64decode(first["stdoutBase64"],validate=True))
        expect(signed["handoff"] == "human-review", "first control")
        expect(subsequent[ident]["handoff"] == "seek-evidence", "recheck")
    return dict(proposalTitle="maker",controller=controller,account=user)


def delay():
    rows = json.loads((ROOT/"experiments"/"observations.json").read_text())
    paths = rows["daily"]["scenes"]["clerical"]["exporter"]
    start, due = date(2025,6,2), date(2025,6,8)
    days = [start + timedelta(days=i) for i in range(9)]
    states = {}
    for desk in ("A","C","D"):
        changes = {date.fromisoformat(x["on"]):x["handoff"] for x in paths[desk]["movements"]}
        states[desk] = {day:changes[max(d for d in changes if d <= day)] for day in days}

    def ready(desk):
        return min(d for d,h in states[desk].items() if d>=due and h=="human-review")

    def paused(desk, since):
        return sum(h=="hold-proposal" and d>=since for d,h in states[desk].items())

    expect(ready("C") == ready("D") == date(2025,6,10), "first release after cutoff")
    days_added = ((ready("D") - ready("A")).days, paused("D",due) - paused("A",due),
                  paused("D",start) - paused("A",start))
    costs = [n * 2000 + 230 for n in days_added]
    expect(costs == [4230,2230,10230], "changed time convention")
    return dict(deadlineToReadiness=costs[0],holdFromDeadline=costs[1],allHoldDays=costs[2])


def activity():
    # Reconstruct the four-cell premise independently. Uppercase means used.
    # Dash denotes an observed lack of allocation. No missing data allowed here.
    classes = {}
    for w in product("aAbB-", repeat=4):
        active = tuple(v if v in "AB" else None for v in w)
        latest = tuple(map(str.lower,w[2:]))
        exclusive = all(t in "aA" for t in w)
        classes.setdefault((active,latest), []).append(exclusive)
    ambiguous = [x for group in classes.values() if len(set(group))>1 for x in group]
    expect(len(classes)==225 and len(ambiguous)==60 and sum(ambiguous)==12, "rights counterexample")
    return dict(classes=len(classes),resolved=625-len(ambiguous),unresolved=len(ambiguous))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live",type=Path,help="Record new internal control streams at this unused path")
    live=parser.parse_args().live
    if live:
        args=[sys.executable, "-B", ROOT/"rights-test"/"cautions.py", "--root", ROOT.parents[1],
              "--save", live]
        observed=subprocess.check_output(args)
        expect(observed == (ROOT/"record"/"interests.json").read_bytes(), "control drift")
    print(json.dumps(dict(service=roles(), usd=delay(), activity=activity()),sort_keys=True))
