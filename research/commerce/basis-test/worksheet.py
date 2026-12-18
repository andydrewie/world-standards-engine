"""Post-score conventional worksheet for this synthetic desk sample only.

The author had read the first candidate, sealed expectations and results.
No candidate routines, labels or reasons are used in computing the cells.
Run python3 -B worksheet.py to print CSV. No database or file is written.
"""
from csv import DictWriter
from datetime import datetime
import json
from pathlib import Path
import sqlite3
import sys

from explore import build

HERE = Path(__file__).parent


def minute(t):
    d = datetime.fromisoformat(t)
    return d.toordinal()*1440 + d.hour*60 + d.minute


def review(d):
    # Tab 1. A hand-checked narrow holder extract, never a general movement engine.
    s = d["schedule"]
    now = minute(d["at"])
    if s["asOf"] != d["at"][:10] or not (s["complete"] and s["current"]):
        raise ValueError("sheet requires the stipulated complete current holder extract")
    history = [e for e in s["entries"] if e["known"] <= s["asOf"]]
    if [e["kind"] for e in history] not in (["ship"], ["ship", "reserve"], ["ship", "reserve", "cancel"]):
        raise ValueError("unreviewed history pattern")
    if len(history) >= 2 and history[0]["move"] == history[1]["move"]:
        raise ValueError("reservation and direct prior shipment must be separate here")
    if len(history) == 3 and any(history[1][k] != history[2][k] for k in ("move", "units", "cents")):
        raise ValueError("this sheet assumes exact cancellation")
    known = [e for e in history if e["proof"] == "independent"]
    available = {}
    for k in ("units", "cents"):
        debits = sum(row[k] for row in known if row["kind"] != "cancel")
        releases = sum(row[k] for row in known if row["kind"] == "cancel")
        available[k] = min(v[k] for v in s["limits"]) - debits + releases
    asks = [e["id"] + ".holder" for e in history if e["proof"] != "independent"]
    stops, tighter_stop, tighter_ask = [], [], []
    if not s["effective"] <= s["asOf"] <= s["through"]:
        stops.append("actionDate")
    if any(e["kind"] == "cancel" and e["known"] == s["asOf"] for e in known):
        tighter_ask.append("intradayReleaseProof")

    # Tabs 2–4. Dispatch records joined to parent row number, never by
    # untrusted ref alone. An unseen parent cannot authenticate its parts.
    db = sqlite3.connect(":memory:")
    db.executescript("""
    CREATE TABLE req(m TEXT PRIMARY KEY, n INTEGER, v INTEGER);
    CREATE TABLE g(ix INTEGER PRIMARY KEY, ref TEXT, usd INTEGER, dev INTEGER,
        inv INTEGER, goods INTEGER, inland INTEGER, beyond INTEGER, port INTEGER, lic INTEGER,
        mode TEXT, split INTEGER, due INTEGER);
    CREATE TABLE leg(ix INTEGER, m TEXT, n INTEGER, v INTEGER, carrier TEXT, port TEXT, depart INTEGER);
    CREATE TABLE evidence(ix INTEGER, alias TEXT, accepted INTEGER, given INTEGER);
    CREATE TABLE reference(ref TEXT);
    """)
    db.executemany("INSERT INTO req VALUES (?,?,?)", [(r["move"], r["units"], r["cents"]) for r in s["batch"]])
    db.executemany("INSERT INTO reference VALUES (?)", [(x,) for x in d["priorRefs"]])
    dispatch = d["stage"] == "dispatch"
    adverse = stops if dispatch else tighter_stop
    for i, g in enumerate(d["groups"]):
        if minute(g["known"]) > now:
            continue
        ref = g["ref"]
        if g["proof"] != "independent":
            (stops if g["proof"] == "conflict" else asks).append(ref+".source")
            continue
        db.execute("INSERT INTO reference VALUES (?)", (ref,))
        db.execute("INSERT INTO g VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            i, ref, g["currency"] == "USD", g["unit"] == "device", g["invoiceCents"], g["goodsCents"],
            g["inlandCents"], g["overseasCents"], g["exportDollars"], g["licensedCents"],
            g["mode"], g["split"], minute(g["due"])))
        for p in g["parts"]:
            db.execute("INSERT INTO leg VALUES (?,?,?,?,?,?,?)", (
                i, p["move"], p["units"], p["drawCents"], p["carrier"], p["port"], minute(p["depart"])))
        e = g["receipt"]
        if e and minute(e["known"]) <= now and e["proof"] == "conflict":
            adverse.append(ref+".receiptConflict")
        elif e and minute(e["known"]) <= now and e["proof"] == "independent":
            db.execute("INSERT INTO evidence VALUES (?,?,?,?)",
                       (i, e["itn"], minute(e["accepted"]), minute(e["given"])))
        elif dispatch:
            asks.append(ref+".receipt")
    units, value = db.execute("SELECT sum(n), sum(v) FROM req").fetchone()
    left = (available["units"] - units, available["cents"] - value)
    if min(left) < 0:
        stops.append("insufficientRegister")
    # A group sum can be right when complementary leg errors offset.
    for field, expr in [
        ("unassigned", "SELECT m FROM req EXCEPT SELECT m FROM leg"),
        ("unrecognized", "SELECT m FROM leg EXCEPT SELECT m FROM req"),
        ("repeatMove", "SELECT m FROM leg GROUP BY m HAVING count(*)>1"),
        ("repeatSource", "SELECT ref FROM reference GROUP BY ref HAVING count(*)>1"),
        ("unconverted", "SELECT ref FROM g WHERE NOT usd OR NOT dev"),
        ("invoice", "SELECT ref FROM g WHERE usd AND inv != goods+inland+beyond"),
        ("export", "SELECT ref FROM g WHERE usd AND port != (goods+inland+50)/100"),
        ("allocation", """SELECT ref FROM g JOIN leg USING(ix) WHERE usd GROUP BY ix HAVING sum(v)!=lic"""),
        ("legUnits", "SELECT m FROM g JOIN leg USING(ix) JOIN req USING(m) WHERE dev AND leg.n!=req.n"),
        ("legCents", "SELECT m FROM g JOIN leg USING(ix) JOIN req USING(m) WHERE usd AND leg.v!=req.v"),
    ]:
        target = asks if field in ("unassigned", "unconverted") else stops
        target.extend(name+"."+field for name, in db.execute(expr))
    if db.execute("SELECT alias FROM evidence GROUP BY alias HAVING count(*)>1").fetchone():
        adverse.append("duplicateAcknowledgement")
    if db.execute("SELECT 1 FROM evidence JOIN g USING(ix) WHERE given<accepted OR given>due").fetchone():
        adverse.append("citationClock")

    # Extra policy uses provisional UTC civil days, no exception decisions.
    start = minute(s["effective"]+"T00:00Z")
    end = minute(s["through"]+"T23:59Z")
    for ref, mode, split, due, n, carriers, ports, first, last in db.execute("""
        SELECT ref, mode, split, due, count(*), count(DISTINCT leg.carrier), count(DISTINCT leg.port),
               min(depart), max(depart) FROM g JOIN leg USING(ix) GROUP BY ix"""):
        if n == 1 and split:
            asks.append(ref+".singlePart")
        if n > 1 and (not split or carriers > 1 or ports > 1 or last-first > {"air":10080, "vessel":1440}[mode]):
            stops.append(ref+".carrierSplit")
        if first < start or last > end:
            tighter_stop.append(ref+".outsideTerm")
        if due > first - {"air":120, "vessel":1440}[mode]:
            tighter_stop.append(ref+".lateDeadline")
        if first <= now:
            tighter_ask.append(ref+".actualDepartureStatus")
    subtotal = db.execute("""SELECT count(*), coalesce(sum(inv),0), coalesce(sum(port),0), coalesce(sum(lic),0)
                             FROM g WHERE usd""").fetchone()
    db.close()

    def answer(holds, questions):
        return "hold-proposal" if holds else "seek-evidence" if questions else "human-review"

    return dict(availableUnits=available["units"], availableCents=available["cents"], requestUnits=units,
                requestCents=value, afterUnits=left[0], afterCents=left[1], observedUSDGroups=subtotal[0],
                assertedInvoiceCents=subtotal[1], assertedPortDollars=subtotal[2], assertedLicenseCents=subtotal[3],
                blocking="|".join(stops), missing="|".join(asks), narrow=answer(stops, asks),
                extraBlocking="|".join(tighter_stop), extraMissing="|".join(tighter_ask),
                cautious=answer(stops+tighter_stop, asks+tighter_ask))


def rows():
    book = json.loads((HERE / "cases.json").read_bytes())
    # Published later, fixture reconstruction reads the frozen calls only.
    return [dict(case=x["id"], **review(x["data"])) for x in book["core"] + book["probes"] + build()]


if __name__ == "__main__":
    records = rows()
    csv = DictWriter(sys.stdout, fieldnames=list(records[0]), lineterminator="\n")
    csv.writeheader()
    csv.writerows(records)
