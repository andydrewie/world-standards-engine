"""Check the frozen comparison and rederive selected public study arithmetic.

Normal use is offline. For an exact downloaded response, use --receipt ID FILE.
PDF text extraction is optional and requires PyMuPDF.
"""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import html
import itertools
import json
from math import prod
from pathlib import Path
import re
import unicodedata

from wse.commerce.wire import canonical, need
from . import study

HERE = Path(__file__).resolve().parent


def ledger():
    data = json.loads((HERE/"sources.json").read_bytes())
    records = {r["id"]: r for r in data["records"]}
    need(len(records) == len(data["records"]), "duplicate receipt id")
    for record in records.values():
        need(record["url"].startswith("https://") and record["bytes"] > 0 and
             re.fullmatch("[0-9a-f]{64}", record["sha256"]), "incomplete receipt")
    return data, records


def verify_inputs(data, code, text):
    """Check the actual source cells used in the exploratory calculations."""
    tables = data["tables"]
    if code == tables["source"]:
        pre, post = (tables["table1"][k] for k in ("before", "after"))
        considered = [tables["tableA2"][k] for k in ("before", "after")]
        signals = [tables["table4"][k] for k in ("before", "after")]
        fields = [
            f"# Applications {pre['applications']:,} {post['applications']:,}",
            f"# Unique Job Posts {pre['posts']:,} {post['posts']:,}",
            f"Proposal Length (words) {pre['meanWords']} 79.00 49.60 {post['meanWords']}",
            f"Apps. per Job Post {pre['applicationsPerPost']} 19.00 30.59 {post['applicationsPerPost']}",
            f"Considered per Job {considered[0]['applicationsPerPost']} 11.00 6.63 {considered[1]['applicationsPerPost']}",
            f"Considered {considered[0]['meanWords']} 77.00 48.63 {considered[1]['meanWords']}",
            f"Signal 0.0174 {signals[0]['coefficient']} 0.0093 -0.0001 {signals[1]['coefficient']}",
            f"[0.0016] [{signals[0]['robustSE']}] [0.0018] [0.0026] [{signals[1]['robustSE']}]",
            "N " + " ".join(f"{s['winners']:,}" for s in signals for _ in range(3)),
            "N Applications 990,001",
        ]
        need(all(part in text for part in fields), "platform table mismatch")
    if code == data["credibility"]["source"]:
        c = data["credibility"]
        yes, no = (c["recognition"][k] for k in ("true", "false"))
        fields = [
            f"We recruited {c['recruited']} respondents. A total of {c['incomplete']} responses",
            f"{c['speedInText']} additional responses were removed",
            f"total of {c['included']} responses included",
            f"and {c['speedInCaption']} responses were removed",
            f"scores {no['organic']} versus {no['synthetic']}",
            f"scores {yes['synthetic']} versus {yes['organic']}",
        ]
        need(all(part in text for part in fields), "credibility study mismatch")


def inspect(record, path):
    need(path.stat().st_size == record["bytes"], "different response size")
    raw = path.read_bytes()
    need(sha256(raw).hexdigest() == record["sha256"], "different public response")
    if record["format"] == "application/pdf":
        import fitz
        with fitz.open(stream=raw, filetype="pdf") as doc:
            text = " ".join(page.get_text() for page in doc)
    elif record["format"] == "application/json":
        data = json.loads(raw)
        if type(data) is list:
            text = " ".join(t["text"] for t in data[0]["documents"][0]["passages"])
        else:
            text = data["message"]["abstract"]
    else:
        text = raw.decode("utf-8")
    if record["format"] == "text/html" or record["url"].startswith("https://api.crossref.org/"):
        text = html.unescape(re.sub("<[^>]*>", " ", text))
    normalized = " ".join(unicodedata.normalize("NFKC", text).split())
    need(record["marker"] in normalized, "expected text marker absent")
    verify_inputs(ledger()[0], record["id"], normalized)
    return record["id"]


def ratio(x):
    return f"{float(x):.6f}"


def published(data):
    """Exploratory extension. Input uncertainty here is rounding only."""
    series = {}
    for table in ("table1", "tableA2"):
        items, bounds = [], []
        for when in ("before", "after"):
            row = data["tables"][table][when]
            per = F(row["applicationsPerPost"])
            radius = F(1, 200)
            if "posts" in row:
                n, r = F(row["applications"], row["posts"]), F(0)
                need(abs(n-per) <= radius, "published average and counts diverge")
            else:
                n, r = per, radius
            w = F(row["meanWords"])
            items.append((n, n*w))
            bounds.append(((n-r)*(w-radius), (n+r)*(w+radius)))
        (n0, w0), (n1, w1) = items
        count, words = n1/n0, w1/w0
        floor, ceiling = bounds[1][0]/bounds[0][1], bounds[1][1]/bounds[0][0]
        need(floor <= words <= ceiling, "rounding interval failed")
        series[table] = dict(
            applicationsPerPost=[ratio(n0), ratio(n1)], wordsPerPost=[ratio(w0), ratio(w1)],
            countsFactor=ratio(count), wordsFactor=ratio(words), roundedRange=[ratio(floor), ratio(ceiling)],
            requiredFallPerApplication=ratio(1-1/count), requiredFallPerWord=ratio(1-1/words),
            halfWordCostOnly=ratio(words/2), halfWordCostWithHalfFixed=ratio(count/2+words/4),
            fixedShareAtTieForHalfWordCost=ratio((1-words/2)/(count-words/2)) if words/2 <= 1 <= count else None,
            requiredWordReductionWithHalfFixed=ratio(1-(2-count)/words) if count <= 2 else None)
    c = data["credibility"]
    need(c["recruited"]-c["incomplete"]-c["speedInText"] == c["included"], "text exclusion arithmetic")
    caption = c["recruited"]-c["incomplete"]-c["speedInCaption"]
    need(caption != c["included"], "caption discrepancy no longer present")
    scores = c["recognition"]
    true_gain = F(scores["true"]["synthetic"]) - F(scores["true"]["organic"])
    false_gain = F(scores["false"]["synthetic"]) - F(scores["false"]["organic"])
    # Two rounded rates in each difference, each within 0.005 of its source.
    radius = F(1, 100)
    threshold = [9*(true_gain+r)/(-false_gain-r) for r in (-radius, radius)]
    return dict(platform=series, recognition=dict(
        textIncluded=c["included"], impliedByCaption=caption, trueDifference=str(true_gain),
        falseDifference=str(false_gain),
        errorCostRatioAtOneTenthFalse=str(-9*true_gain/false_gain),
        roundedRangeAtOneTenthFalse=[ratio(value) for value in threshold],
        thresholdShareFalseAtEqualErrorCost=str(true_gain / (true_gain-false_gain))))


def independently_score(train, text, pairs, k):
    """Check the fractional learner by an integer product, scaling all classes equally."""
    def extract(line):
        tokens = [w.lower() for w in re.findall("[A-Za-z]+", line)]
        return tokens + ([" ".join(p) for p in itertools.pairwise(tokens)] if pairs else [])

    classes = {label: [t for line, y in train if label == y for t in extract(line)]
               for label in study.LABELS}
    vocabulary = set(itertools.chain.from_iterable(classes.values()))
    query = [t for t in extract(text) if t in vocabulary]
    weight = {}
    for label, samples in classes.items():
        others = prod(len(a)+len(vocabulary) for y, a in classes.items() if y != label)
        weight[label] = (prod(1+samples.count(t) for t in query) * others**len(query))**k
    highest = max(weight.values())
    winners = [y for y in weight if weight[y] == highest]
    score = F(highest, sum(weight.values()))
    return (winners[0] if len(winners) == 1 else "unresolved", score)


def expected_route(opinion, separate):
    if opinion == "different":
        return "hold-proposal"
    if opinion == "match" and separate:
        return "human-review"
    return "seek-evidence"


def check_transitions(rows, auto, report):
    changes = Counter()
    for row, allowed in zip(rows, auto, strict=True):
        reference = row["reference"]
        response = row["guessed"] if allowed else reference
        for separate in (True, False):
            changes[expected_route(reference, separate), expected_route(response, separate)] += 1
    need({"/".join(k): n for k, n in changes.items()} == report["transitions"], "wrong route changes")
    need(sum(changes.values()) == report["decisionPairs"], "missing decisions")
    shifted = {(a, b): n for (a, b), n in changes.items() if a != b}
    need(sum(shifted.values()) == report["decisionErrors"], "wrong decision error count")
    for key, i, value in (("missedHolds", 0, "hold-proposal"), ("extraHolds", 1, "hold-proposal"),
                          ("excessReferrals", 1, "human-review")):
        need(sum(n for edge, n in shifted.items() if edge[i] == value) == report[key], key)


def audit(result):
    train, test = study.load()
    checks = 0
    for mode, rows in result["readers"].items():
        for row, (group, line, target) in zip(rows, test, strict=True):
            need((row["group"], row["text"], row["reference"]) == (group, line, target), "label changed")
            need(row["words"] == len(re.findall("[A-Za-z]+", line)), "word count differs")
            for i, k in enumerate((1, 4, 16)):
                label, score = independently_score(train, line, mode != "words", k)
                need(label == row["guessed"] and row["topMillionths"][i] == int(score*1_000_000)
                     and row["auto"][i] == (10*score >= 9), "model discrepancy")
                checks += 1
        for i, item in enumerate(result["decisionTables"][mode]["byCopies"]):
            for rule in ("forced", "assisted", "grouped"):
                col = 0 if rule == "grouped" else i
                auto = [rule == "forced" or r["auto"][col] for r in rows]
                expected = item[rule]
                errors = sum(a and r["reference"] != r["guessed"] for a, r in zip(auto, rows, strict=True))
                need(errors == expected["errors"] and expected["adjudications"] == auto.count(False),
                     "incorrect review count")
                check_transitions(rows, auto, expected)
                for option in item["costs"][rule]:
                    price = F(option["unitCost"])
                    margin = sum(auto) - len(rows) * price * (1, 4, 16)[col]
                    need(margin == F(option["remaining"]), "wrong cost sensitivity")
                    point = option["costPerMistakeAtTie"]
                    if margin >= 0 and errors:
                        need(F(point)*errors == margin, "wrong break-even error consequence")
                    else:
                        need(point is None, "spurious break-even error consequence")
    need(len(result["patterns"]) == 21 and len(result["informationSensitivity"]) == 36,
         "unexpected comparison grid")
    for p in result["patterns"]:
        q = "absent" if p["provenance"] == "absent" else p["reading"]
        intended = expected_route(q, p["provenance"] == "independent")
        need(p["merchant"] == p["docket"] == intended, "changed merchant or docket result")
    need(len({p["requestSha256"] for p in result["pairedWorlds"]}) == 1, "hidden labels leaked")
    for row in result["informationSensitivity"]:
        p, u, e = [F(row[k]) for k in ("adverse", "usable", "wrong")]
        need(F(row["changeBeforeFee"]) == u * ((1-p)*(1-3*e)-100*p*e), "wrong value of information")
        need(F(row["extraValueAtEqualAccess"]) == 0, "unequal access result changed")
    return checks


def reproduce():
    data, records = ledger()
    result = study.run()
    need(canonical(result) == canonical(json.loads((HERE/"results.json").read_bytes())), "changed study")
    counts = audit(result)
    return dict(version="asymmetry-sensitivity/1", calculations=published(data),
                independentScoreChecks=counts, sourceReceipts=len(records),
                hashes={k: sha256((HERE/k).read_bytes()).hexdigest()
                        for k in ("sources.json", "results.json", "study.py", "verify.py")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--receipt", nargs=2, metavar=("ID", "FILE"))
    group.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.receipt:
        code, file = args.receipt
        print("Checked the public response and text marker for", inspect(ledger()[1][code], Path(file)))
    else:
        record = reproduce()
        if args.check:
            need(record == json.loads((HERE/"sensitivity.json").read_bytes()), "changed audit")
            print(f"Verified {record['independentScoreChecks']} score calculations, merchant results, "
                  "cost limits, source ledger and public-table arithmetic.")
        else:
            print(json.dumps(record, indent=2, sort_keys=True))
