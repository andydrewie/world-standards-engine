"""Offline finance research replay. No payment, scoring, rule engine or network."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_HALF_UP, localcontext
from pathlib import Path
from urllib.parse import urlsplit

from workings import examples

HERE = Path(__file__).resolve().parent
AS_OF = "2026-12-17"
D = Decimal
DIGEST = re.compile("[0-9a-f]{64}")
UNITS = re.compile(r"[a-z][a-zA-Z0-9]*_(?:usd(?:_m|_bn|_per_share)?|jpy_m|pct|shares)")


def require(condition, context):
    if not condition:
        raise ValueError(context)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key {key}")
        result[key] = value
    return result


def reject(token):
    raise ValueError(f"invalid numeric token {token}")


def load(filename):
    return json.loads(
        (HERE / filename).read_text(encoding="utf-8"),
        object_pairs_hook=unique,
        parse_constant=reject,
        parse_float=reject,
    )


def day(value):
    require(type(value) is str and date.fromisoformat(value).isoformat() == value, "use YYYY-MM-DD")
    return date.fromisoformat(value)


def validate(register, ledger):
    sources, events = {}, {}
    for data, name in ((register, "sources"), (ledger, "timeline")):
        require(data["schema"] == f"commerce.finance.{name}.v1" and data["asOf"] == AS_OF, name)
    for row in register["sources"]:
        key = row["id"]
        require(key not in sources and re.fullmatch("[A-Z0-9-]+", key), key)
        for field in ("issuer", "kind", "title", "edition", "language", "authority", "locator",
                      "scopeAndLimits", "rights", "mediaType"):
            require(type(row[field]) is str and row[field].strip(), f"{key} {field}")
        require(register["rights"][row["rights"]].strip(), key)
        url = urlsplit(row["url"])
        require(url.scheme == "https" and url.hostname and url.username is None, f"{key} URL")
        require(DIGEST.fullmatch(row["sha256"]) and type(row["bytes"]) is int and row["bytes"] > 0, key)
        retrieved = datetime.strptime(row["retrievedUtc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        require(retrieved.date() <= day(AS_OF), key)
        if "recordDate" in row:
            require(day(row["recordDate"]) <= retrieved.date(), key)
        if key.startswith("W-"):
            require(row["filed"] == row["recordDate"], key)
            require(re.fullmatch(r"\d{10}-\d\d-\d{6}", row["accession"]), key)
            require("/" + row["accession"].replace("-", "") + "/" in url.path, key)
            accepted = datetime.fromisoformat(row["secAcceptedUtc"].replace("Z", "+00:00"))
            require(accepted <= retrieved, key)
        sources[key] = row

    last = date.min
    for row in ledger["events"]:
        key = row["id"]
        require(key not in events and re.fullmatch("[a-z][a-zA-Z0-9]*", key), key)
        fields = set(row)
        expected = {"id", "entity", "event", "sources", "availableBy", "kind", "record", "review"}
        expected.update({"on"} if "on" in fields else {"from", "through"})
        require(fields in (expected, expected | {"values"}), key)
        require(all(type(row[k]) is str and row[k].strip() for k in expected - {"sources"}), key)
        refs = row["sources"]
        require(type(refs) is list and refs and len(set(refs)) == len(refs), key)
        require(all(r in sources and "recordDate" in sources[r] for r in refs), f"{key} source")
        entity = {"Wolfspeed": "W-", "Renesas": "R-", "The Home Depot": "HD24"}[row["entity"]]
        require(all(r.startswith(entity) for r in refs), f"{key} subject")
        known = day(row["availableBy"])
        require(known == max(day(sources[r]["recordDate"]) for r in refs), f"{key} availability")
        start, end = (day(row["on"]),) * 2 if "on" in row else (day(row["from"]), day(row["through"]))
        require(start <= end <= known and last <= known, f"{key} chronology")
        last = known
        values = row.get("values", {})
        require(type(values) is dict, key)
        require(("funded_usd" in values) == (key in {"draw1", "draw2", "draw3"}),
                f"{key} unexpected or missing transfer")
        if "funded_usd" in values:
            require(set(values) == {"funded_usd"}, f"{key} cash fields")
        for field, value in values.items():
            require(UNITS.fullmatch(field), f"{key} unit {field}")
            require(type(value) is str and re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?", value), key)
            if field.endswith("_shares"):
                require("." not in value, f"{key} shares")
            if field.endswith("_pct"):
                require(D(value) <= 100, f"{key} percent")
            if field.endswith(("_usd", "_usd_per_share")):
                require(D(value).as_tuple().exponent >= -2, f"{key} cents")
        events[key] = row
    require({"draw1", "draw2", "draw3"} <= set(events), "incomplete funding history")
    return sources, events


def check_anchors(sources, events, anchors):
    require(anchors["schema"] == "commerce.finance.anchors.v1" and anchors["asOf"] == AS_OF, "anchors")
    docs = anchors["documents"]
    require(set(docs) == {k for k, row in sources.items() if "recordDate" in row}, "document coverage")
    require(set(anchors["events"]) == set(events), "event coverage")
    for key, row in events.items():
        encoded = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        require(hashlib.sha256(encoded).hexdigest() == anchors["events"][key], f"{key} record changed")
        require(set(row["sources"]) <= set(docs), f"{key} anchor missing")
    for key, spec in docs.items():
        row = sources[key]
        require(row["sha256"] == spec["sourceSha256"], f"{key} body digest")
        mode = {"application/pdf": "pdf-page", "text/html": "html-line"}[row["mediaType"]]
        require(spec["mode"] == mode and spec["spans"], f"{key} mode or spans")
        last = 0
        for span in spec["spans"]:
            require(last < span["start"] <= span["end"] <= spec["units"], f"{key} span bounds")
            require(DIGEST.fullmatch(span["sha256"]), f"{key} span digest")
            last = span["end"]
    return {"sourceRecords": len(docs), "indexedPassages": sum(len(d["spans"]) for d in docs.values())}


def project(body, mode):
    if mode == "pdf-page":
        data = subprocess.run(["pdftotext", "-layout", "-", "-"], input=body,
                              capture_output=True, timeout=30, check=True)
        units = data.stdout.decode("utf-8", "replace").split("\f")
    elif mode == "html-line":
        from lxml import html  # Only for optional local comparison against a matching original.

        tree = html.fromstring(body, parser=html.HTMLParser(encoding="UTF-8", no_network=True))
        for node in tree.xpath('//script|//style|//noscript|//*[local-name()="ix:header"]'):
            node.drop_tree()
        for node in tree.xpath("//p|//div|//br|//tr|//li|//h1|//h2|//h3|//h4|//td|//th"):
            node.tail = (" " if node.tag in ("td", "th") else "\n") + (node.tail or "")
        units = tree.text_content().splitlines()
    else:
        raise ValueError("unsupported extraction")
    return [" ".join(unit.split()) for unit in units if unit.strip()]


def compare_local(key, row, filename, spec):
    limit = row["bytes"] + 1
    if filename == "-":
        body = sys.stdin.buffer.read(limit)
    else:
        with Path(filename).open("rb") as original:
            body = original.read(limit)
    require(len(body) == row["bytes"] and hashlib.sha256(body).hexdigest() == row["sha256"],
            f"{key} receipt mismatch")
    if spec is not None:
        units = project(body, spec["mode"])
        require(len(units) == spec["units"], f"{key} extraction mismatch")
        for span in spec["spans"]:
            selected = "\n".join(units[span["start"] - 1:span["end"]])
            require(hashlib.sha256(selected.encode()).hexdigest() == span["sha256"],
                    f"{key} passage mismatch at {span['start']}")
    return {"id": key, "body": "match", "checkedPassages": 0 if spec is None else len(spec["spans"])}


def check_passage_log(sources, anchors, attempts):
    seen, passages = set(), 0
    expected = set(anchors["documents"]) | {"AU-7/pdf", "AU-107/pdf", "AU-9/pdf"}
    for row in attempts:
        key = row["id"]
        require(key not in seen and key in expected, "passage review scope")
        seen.add(key)
        if key.endswith("/pdf"):
            ref = sources[key[:-4]]["printEdition"]
            count = 0
        else:
            ref = sources[key]
            count = len(anchors["documents"][key]["spans"])
        require(row["retrievedUtc"] > ref["retrievedUtc"], f"{key} follow-up time")
        require(row["curlExit"] == 0 and row["receiptExit"] == 0, f"{key} recorded failure")
        require(row["sha256"] == ref["sha256"] and row["bytes"] == ref["bytes"], f"{key} repeated body")
        require(row["checkedPassages"] == count, f"{key} passage count")
        passages += count
    require(seen == expected, "incomplete passage review")
    return {"recordedBodyMatches": len(seen), "recordedPassageMatches": passages}


def check_retrievals(sources, log):
    """Check reported comparisons. This check never fetches the evidence."""
    require(log["schema"] == "commerce.finance.receipts.v1" and log["asOf"] == AS_OF, "receipts")
    for row in log["unsuccessful"]:
        require(row["status"] in {"000", "202", "400", "403", "404"}, "unexpected status")
        require(urlsplit(row["attemptedUrl"]).scheme == "https", "failed URL")
    seen, changes = set(), []
    for check in log["rechecks"]:
        key = check["id"]
        require(key not in seen, "duplicate recheck")
        seen.add(key)
        row = sources[key]
        require(row["retrievedUtc"] < check["retrievedUtc"], key)
        same = (check["curlExit"] == 0 and check["sha256"] == row["sha256"]
                and check["bytes"] == row["bytes"])
        require(same == (check["receiptExit"] == 0), f"{key} receipt status")
        if not same:
            changes.append(key)
    require(len(seen) == 16 and changes == ["AU-9"], "preserve first comparison")
    html = [r for r in log["au9"] if r["format"] == "HTML"]
    prints = [r for r in log["au9"] if r["format"] == "PDF"]
    require(len(html) == 3 and html[0]["sha256"] == sources["AU-9"]["sha256"], "HTML history")
    require(len({r["sha256"] for r in html}) == 3, "distinct HTML")
    require(len({r["extractedTextSha256"] for r in html}) == 1, "text comparison")
    require(len(prints) == 2 and all(r["sha256"] == sources["AU-9"]["printEdition"]["sha256"]
                                    for r in prints), "PDF comparison")
    return {"attemptsWithoutUsableStatus": len(log["unsuccessful"]),
            "selectedRechecks": len(seen), "initialMatches": len(seen) - len(changes),
            "initialDifferences": changes, "subsequentMatchingPDFs": len(prints)}


def visible(events, on):
    cutoff = day(on)
    return [e for e in events.values() if day(e["availableBy"]) <= cutoff]


def rounded(n, unit=".01"):
    return n.quantize(D(unit), rounding=ROUND_HALF_UP)


def reconstruct(events):
    """The closed historical exercise. Inputs are facts or explicitly dated hypotheses."""
    def v(key, field):
        return D(events[key]["values"][field])

    def amount(key, field):
        return v(key, field + "_usd_m") * 1_000_000

    def interval(first, second):
        return (day(second) - day(first)).days

    for key, before, after in (
        ("draw1", "2023-07-05", "2023-08-23"),
        ("draw2", "2024-02-27", "2024-03-04"),
        ("draw3", "2024-06-26", "2024-08-22"),
        ("fy24comparative", "2024-06-30", "2024-11-07"),
        ("warning", "2025-03-30", "2025-05-09"),
        ("petitionClaim", "2025-06-30", "2025-09-10"),
        ("exit", "2025-09-08", "2025-09-30"),
        ("clear", "2025-12-31", "2026-01-30"),
        ("r25", "2026-02-05", "2026-03-19"),
        ("q127", "2026-09-27", "2026-11-05"),
    ):
        require(events[key] not in visible(events, before) and events[key] in visible(events, after), key)

    require(v("sign", "firstCommitted_usd") + v("sign", "optionalCap_usd") == v("sign", "ceiling_usd"),
            "facility structure")
    draws = [v(k, "funded_usd") for k in ("draw1", "draw2", "draw3")]
    require(draws == [1_000_000_000, 500_000_000, 500_000_000], "actual draws")
    require(draws[0] == v("q124", "principal_usd"), "first draw")
    require({e["sources"][0] for e in events.values() if "funded_usd" in e.get("values", {})}
            == {"W-FY23", "W-DRAW2", "W-FY24"}, "supporting draw filings")
    gap = interval(events["draw2"]["on"], events["draw3"]["on"])
    require(gap == 120, "additional draw interval")
    funded = sum(draws)
    require(funded == v("sign", "ceiling_usd") == amount("fy24", "principal") ==
            amount("fy24comparative", "principal") == amount("q225", "principal"), "funding bridge")

    # ACT/360 reconstruction at base rate. Endpoints are hypotheses, not a bank day calendar.
    first, second, petition = "2024-06-28", "2024-12-31", events["petition"]["on"]
    d1, d2 = interval(first, second), interval(second, petition)
    require((d1, d2) == (186, 181), "interest dates")
    rate = v("sign", "base_pct") / 100
    annual = funded * rate
    capitalized = annual * d1 / 360
    principal = funded + capitalized
    require(principal == amount("q325", "principal") == amount("fy25", "principal") ==
            v("rsa", "principal_usd") == 2_062_000_000, "principal bridge")
    accrued = (annual + capitalized * v("amend", "pikRate_pct") / 100) * d2 / 360
    claim = rounded(principal + accrued)
    require(claim == v("petitionClaim", "loansIncludingInterest_usd") == D("2127009166.67"), "claim")
    # Tokyo banking holidays raise another possible date. Do not infer a contractual
    # calendar from an arithmetic fit. Round only the two final totals before subtraction.
    alternative = "2024-12-30"
    dec30_pik = annual * interval(first, alternative) / 360
    alternative_total = rounded(
        funded + dec30_pik
        + (annual + dec30_pik * v("amend", "pikRate_pct") / 100)
        * interval(alternative, petition) / 360
    )
    require(alternative_total == D("2127009722.22") and alternative_total - claim == D("555.55"),
            "Tokyo date sensitivity")
    require(rounded(claim / 1_000_000, ".1") == v("compromise", "compromise_usd_m"), "predecessor")
    require(rounded(claim / 1_000_000, "1") == v("solicitation", "estimatedClaim_usd_m"), "estimate")
    require(rounded(v("fy25comparative", "fair_usd_m") / 1000, ".1") ==
            v("fy25", "fairRounded_usd_bn"), "fair value precision")
    for key in ("fy24comparative", "q225", "q325", "fy25", "q226", "q326", "fy26", "q127"):
        derivative = amount(key, "derivative") if key == "q226" else 0
        require(amount(key, "principal") - amount(key, "discount") + derivative ==
                amount(key, "net"), f"{key} carrying amount")
    resources = amount("warning", "resources") - amount("warning", "debtRepayment") - amount("warning", "serviceCosts")
    require(resources == 432_600_000, "partial liquidity comparison")
    new = v("exit", "newPrincipal_usd")
    gap_to_estimate = amount("rsa", "expectedNotes") - new
    require(gap_to_estimate == 401_000 and new == 203_599_000, "indicative versus issued note")
    require(all(v(k, "principal_usd_m") == rounded(new / 1_000_000, ".1")
                for k in ("q226", "q326", "fy26", "q127")), "new note face")
    require(v("clear", "issued_shares") == v("rsub", "issued_shares") ==
            v("rh126", "held_shares") == v("rq326", "held_shares") == 16_852_372, "stock")
    warrants = v("exit", "warrantUnderlying_shares")
    require(warrants == 4_943_555 and all(v(k, "warrantUnderlying_shares") == warrants
                                         for k in ("clear", "rsub", "rh126", "rq326")), "warrant")
    option_cash = v("exit", "strike_usd_per_share") * warrants
    require(option_cash == D("118398142.25"), "hypothetical cash exercise")
    coupon = new * v("exit", "coupon_pct") / 100
    require(coupon == 5_089_975, "plain annual coupon")
    fv_change = amount("q127", "fair") - amount("fy26", "fair")
    book_change = amount("q127", "net") - amount("fy26", "net")
    require((fv_change, book_change) == (-188_900_000, 2_700_000), "different measures")
    interim = v("rh125", "halfLoss_jpy_m") - v("rq325", "quarterGain_jpy_m")
    unexplained = interim - v("rq325", "nineMonthLoss_jpy_m")
    require(unexplained == 1_880, "loss bridge residual")
    require(v("r25early", "annualLoss_jpy_m") == v("r25", "annualLoss_jpy_m") == 236_600, "annual loss")
    remaining_loss = v("r25", "annualLoss_jpy_m") - v("rq325", "nineMonthLoss_jpy_m")
    require(remaining_loss == 48_006, "difference to full year")
    require(amount("hd24", "begin") + amount("hd24", "confirmed") - amount("hd24", "paid") ==
            amount("hd24", "end") == 598_000_000, "confirmed obligations rollforward")
    return {
        "cashFundingUSD": funded, "daysBetweenAdditionalDraws": gap,
        "partialLiquidityUSD": resources, "modelPIKUSD": capitalized,
        "modelAccrualUSD": rounded(accrued), "definedLoansUSD": claim,
        "alternativeCalendarUSD": alternative_total, "roundedTotalGapUSD": alternative_total - claim,
        "expectedLessIssuedFaceUSD": gap_to_estimate, "plainAnnualCouponUSD": coupon,
        "illustrativeAllCashExerciseUSD": option_cash,
        "newFaceToDefinedLoansPct": rounded(100 * new / claim, ".0001"),
        "juneToSeptemberFairChangeUSD": fv_change, "juneToSeptemberBookChangeUSD": book_change,
        "unbridgedFavorableJPYmillions": unexplained, "incrementalLossJPYmillions": remaining_loss,
        "confirmedOutstandingUSD": amount("hd24", "end"),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--through", help="show only timeline rows available by YYYY-MM-DD")
    options.add_argument("--receipt", nargs=2, metavar=("SOURCE_ID", "FILE"),
                         help="match a local response body to a source receipt")
    options.add_argument("--spans", nargs=2, metavar=("SOURCE_ID", "FILE"),
                         help="check a historical document and selected local text spans")
    args = parser.parse_args()
    sources, events = validate(load("sources.json"), load("timeline.json"))
    log = load("receipts.json")
    checks = check_retrievals(sources, log)
    anchors = load("anchors.json")
    coverage = check_anchors(sources, events, anchors)
    coverage.update(check_passage_log(sources, anchors, log["passageReview"]))
    if args.receipt or args.spans:
        key, filename = args.receipt or args.spans
        if key.endswith("/pdf"):
            row = sources[key[:-4]]["printEdition"]
        else:
            row = sources[key]
        spec = anchors["documents"][key] if args.spans else None
        print(json.dumps(compare_local(key, row, filename, spec)))
        return
    if args.through:
        require(day(args.through) <= day(AS_OF), "cutoff outside study")
        output = visible(events, args.through)
    else:
        with localcontext() as context:
            context.prec = 40
            output = {"sources": len(sources), "events": len(events),
                      "anchors": coverage, "rechecks": checks,
                      "history": reconstruct(events), "fiction": examples()}
    print(json.dumps(output, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    try:
        main()
    except (ImportError, KeyError, OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"finance review stopped ({exc})")
