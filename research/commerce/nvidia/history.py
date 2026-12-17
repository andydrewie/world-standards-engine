"""Read the selected public record on a date. No external calls or transaction decisions."""
import argparse
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
FIRST = "2022-01-01"
LAST = "2026-12-17"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    data = {}
    for key, value in pairs:
        require(key not in data, "duplicate JSON member")
        data[key] = value
    return data


def invalid(_):
    raise ValueError("JSON numbers must be finite")


def read(raw):
    return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid)


def load_file(name, root=ROOT):
    # A trusted copy of the receipt and code is a premise. Never update on mismatch.
    pins = read((root / "pins.json").read_bytes())
    require(pins["version"] == "nvidia-pins/1", "unsupported pin set")
    raw = (root / name).read_bytes()
    require(sha256(raw).hexdigest() == pins["sha256"][name], f"changed file: {name}")
    return read(raw)


def iso(day):
    require(isinstance(day, str) and date.fromisoformat(day).isoformat() == day, "use YYYY-MM-DD")
    return day


def cutoff(day):
    require(FIRST <= iso(day) <= LAST, f"outside {FIRST} through {LAST}")
    return day


def validate(src, history):
    require(src["version"] == "nvidia-sources/1" and history["version"] == "nvidia-history/1",
            "unsupported record format")
    require(history["start"] == FIRST and src["cutoff"] == history["cutoff"] == LAST,
            "mismatched coverage dates")
    rows = history["events"]
    require(rows and src["sources"], "no evidence")
    indexed = {}
    for s in src["sources"]:
        key = s["id"]
        require(key not in indexed and re.fullmatch("[A-Z][A-Z0-9]+", key), "bad source ID")
        parsed = urlsplit(s["url"])
        require(parsed.scheme == "https" and parsed.hostname and not parsed.username, "bad source URL")
        require(s["rights"] in src["rightsByKey"] and all(s[k].strip() for k in
                ("publisher", "type", "title", "edition")), "missing authority or rights")
        require(re.fullmatch("[0-9a-f]{64}", s["sha256"]) and type(s["bytes"]) is int and s["bytes"] > 0,
                "bad source receipt")
        if s["publicOn"] is None:
            require(s["type"] in ("submissions-index", "rights-note"), "undated source")
        else:
            require(cutoff(s["publicOn"]) <= iso(s["acquiredUtc"][:10]), "unavailable publication")
        if "accession" in s:
            require(s["accession"].replace("-", "") in parsed.path.split("/") and
                    parsed.hostname == "www.sec.gov", "wrong SEC accession")
            require(iso(s["reportDate"]) <= s["publicOn"], "future reporting event")
        indexed[key] = s
    coverage = load_file("anchors.json")
    require(coverage["version"] == "nvidia-anchors/1", "unsupported passage format")
    spans = coverage["documents"]
    require(set(spans) == set(indexed), "source and passage registers differ")
    seen, figures = set(), set()
    previous = FIRST
    for event in rows:
        key = event["id"]
        require(key not in seen and re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", key), "bad event ID")
        seen.add(key)
        require(event["topic"] in ("chips", "finance", "cloud", "channel", "oversight", "policy"),
                "unknown topic")
        require(all(event[k].strip() for k in ("nature", "disclosure", "review")), "incomplete record")
        on = cutoff(event["publicOn"])
        require(previous <= on, "events must be ordered by publication")
        previous = on
        evidence = event["evidence"]
        require(evidence and all(p["source"] in indexed and p["locator"].strip() for p in evidence),
                "missing pinpoint")
        for pointer in evidence:
            ordinals = pointer.get("passages")
            count = len(spans[pointer["source"]]["spans"])
            require(isinstance(ordinals, list) and ordinals and
                    all(type(n) is int and 1 <= n <= count for n in ordinals) and
                    ordinals == sorted(set(ordinals)), "invalid passage pointer")
        days = [indexed[p["source"]]["publicOn"] for p in evidence]
        require(None not in days and on == max(days), "invalid knowledge day")
        for field in ("eventDate", "periodEnd"):
            if field in event:
                require(iso(event[field]) <= on, "future observation")
        if "eventMonth" in event:
            require(iso(event["eventMonth"] + "-01") <= on, "future month")
        if "targetDate" in event:
            require(iso(event["targetDate"]) >= on, "target has passed at publication")
        if "effectiveOn" in event:
            iso(event["effectiveOn"])
        for f in event.get("figures", []):
            require(f["id"] not in figures and re.fullmatch("-?[0-9]+([.][0-9]+)?", f["value"]),
                    "duplicate figure or invalid decimal")
            figures.add(f["id"])
            require(f["unit"] in ("%", "USD", "USDm") and f["measure"] and f["precision"], "bad unit")
            require((Decimal(f["value"]) < 0) == f["measure"].endswith("-release"), "unexpected sign")
    return rows, indexed


def evidence():
    return validate(load_file("sources.json"), load_file("timeline.json"))


def derive(visible):
    # Fixed comparisons only. Each result names every observation on which it depends.
    available = {f["id"]: (row, f) for row in visible for f in row.get("figures", [])}
    out = {}

    def compare(key, inputs, formula, calculate, unit, scope):
        if not all(name in available for name in inputs):
            return
        references = []
        terms = []
        for name, measure in inputs.items():
            row, f = available[name]
            expected_unit = "%" if name == "h200ShareMax" else "USDm"
            require(f["measure"] == measure and f["unit"] == expected_unit, "mismatched measurement")
            terms.append(Decimal(f["value"]))
            references.append({"event": row["id"], "publicOn": row["publicOn"], "input": f})
        with localcontext() as ctx:
            ctx.prec = 32
            ctx.rounding = ROUND_HALF_EVEN
            amount = calculate(*terms)
        out[key] = {"value": format(amount, "f"), "unit": unit, "formula": formula,
                    "knownFrom": max(r["publicOn"] for r in references),
                    "inputs": references, "limit": scope}

    def pct(n, d):
        return (n * 100 / d).quantize(Decimal("0.01"))

    compare("q1-charge-vs-indication", {"h20Indication": "expected-charge", "q1Charge": "h20-charge"},
            "h20Indication - q1Charge", lambda a, b: a - b, "USDm",
            "Arithmetic against an approximate upper indication. No inference of realized savings.")
    compare("q1-margin-step", {"q1Charge": "h20-charge", "q1Group": "worldwide-revenue"},
            "100 * q1Charge / q1Group", pct, "percentage points",
            "Standalone H20 add-back at reported sales. The issuer's full non-GAAP bridge has other adjustments.")
    compare("h1-net-charge", {"q1Charge": "h20-charge", "q2Release": "h20-release"},
            "q1Charge + q2Release", lambda a, b: a + b, "USDm",
            "H20 first-half pretax net charge. Compare the same issuer’s reconciliation in fy26-h1-net.")
    compare("q1-china-presentation", {"q1HQCN": "china-hk-headquarters", "q1BillingCN": "china-hk-billing"},
            "q1HQCN - q1BillingCN", lambda a, b: a - b, "USDm",
            "Same Q1 FY2026, two geographic presentations of the same worldwide revenue.")
    compare("h1-china-presentation",
            {"h1HQCN": "china-hk-headquarters-first-half", "h1BillingCN": "china-hk-billing-first-half"},
            "h1HQCN - h1BillingCN", lambda a, b: a - b, "USDm",
            "Same first half FY2026. The reclassification does not identify a physical movement.")
    compare("q2-h200-limit", {"dc27q2": "data-center-revenue", "h200ShareMax": "h200-shipment-share"},
            "dc27q2 * h200ShareMax / 100", lambda a, b: a * b / 100, "USDm strict upper bound",
            "Q2 FY2027 at displayed precision. Shipments are below this level. No point estimate.")
    compare("q3-hopper-share", {"hopperRevenue": "hopper-revenue", "dc27q3": "data-center-revenue"},
            "100 * hopperRevenue / dc27q3", pct, "approximate percent",
            "Q3 FY2027. The filing names the Hopper family and rounds the numerator.")
    return out


def snapshot(rows, indexed, on, action=None, since=None):
    cutoff(on)
    action = cutoff(action) if action else on
    if since is not None:
        require(cutoff(since) < on, "the prior cutoff must be earlier")
    visible = [row for row in rows if row["publicOn"] <= on]
    disclosed = [row for row in visible if since is None or row["publicOn"] > since]
    current = disclosed[-1]["publicOn"] if disclosed else None
    selected = disclosed if since is not None else [row for row in disclosed if row["publicOn"] == current]
    result = {"version": "nvidia-view/1", "publicThrough": on, "comparedWith": since,
              "actionDate": action, "latestDisclosureInSelection": current,
              "authority": "Research only", "approval": False, "authorization": False, "execution": False,
              "visibleIds": [row["id"] for row in visible],
              "effectiveDateMarkers": {row["id"]: "reached" if row["effectiveOn"] <= action else "future"
                                       for row in visible if "effectiveOn" in row},
              "markerLimit": "Compares a date only. Later amendments, validity and applicability need review.",
              "records": selected, "calculations": derive(visible)}
    if since is not None:
        result["calculations"] = {k: v for k, v in result["calculations"].items() if v["knownFrom"] > since}
    return result


def view(rows, indexed, on, action=None, since=None, full=False):
    result = snapshot(rows, indexed, on, action, since)
    if full:
        result["records"] = [r for r in rows if r["publicOn"] <= on]
    if since is not None:
        old = snapshot(rows, indexed, since, action)
        result["markerChanges"] = {k: v for k, v in result["effectiveDateMarkers"].items()
                                   if k in old["effectiveDateMarkers"] and old["effectiveDateMarkers"][k] != v}
    ids = set(result["visibleIds"])
    result["sourceUrls"] = {p["source"]: indexed[p["source"]]["url"]
                            for r in rows if r["id"] in ids for p in r["evidence"]}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("on", metavar="YYYY-MM-DD", help="inclusive publication cutoff")
    parser.add_argument("--action-date", help="compare stated effective dates with this day")
    select = parser.add_mutually_exclusive_group()
    select.add_argument("--since", help="show disclosures and new calculations after an earlier cutoff")
    select.add_argument("--all", action="store_true", help="show every visible record")
    args = parser.parse_args()
    try:
        result = view(*evidence(), args.on, args.action_date, args.since, args.all)
    except (ValueError, TypeError, KeyError, OSError, ArithmeticError) as exc:
        parser.error(f"no result ({exc})")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
