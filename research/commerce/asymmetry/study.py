"""Developer microstudy. Only predeclared fictional labels are used. No live text is accepted."""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
import json
from math import prod
from pathlib import Path
import re

from wse.commerce import engine, library
from wse.commerce.examples import observation
from wse.commerce.wire import canonical, need, sha

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCK = "f04f41c42cd2d9eec8086a61be1e3a0659fbac9d80045ffe5d0046f21f2c83e7"
PLAN = "6173b8f75054057c179f62a88745dda8abbf120d"
LABELS = ("match", "different", "unresolved")
COPIES = (1, 4, 16)
MODES = ("words", "words+pairs")
DEPENDENCE = ("linked", "independent")
HOLD, ASK, REFER = "hold-proposal", "seek-evidence", "human-review"
THRESHOLD = F(9, 10)


def load():
    raw = (HERE / "frozen.sha256").read_bytes()
    need(sha256(raw).hexdigest() == LOCK, "relocked study plan")
    for row in raw.decode().splitlines():
        digest, path = row.split()
        need(sha256((ROOT/path).read_bytes()).hexdigest() == digest, "changed plan or authored examples")
    data = json.loads((HERE / "assertions.json").read_bytes())
    need(tuple(data["labels"]) == LABELS, "changed class order")
    train = [(s, k) for row in data["train"] for k, s in zip(LABELS, row, strict=True)]
    test = [(group, text, k) for group, rows in data["test"].items()
            for row in rows for k, text in zip(LABELS, row, strict=True)]
    need(len(train) == 24 and len(test) == 36 and
         not {s for s, _ in train}.intersection(s for _, s, _ in test), "overlap or size change")
    return train, test


def features(statement, mode):
    words = re.findall("[a-z]+", statement.lower())
    f = Counter((w,) for w in words)
    if mode == "words+pairs":
        f.update(zip(words, words[1:]))
    return f


class Reader:
    """Exact multinomial naive Bayes. No test term enters the training vocabulary."""
    def __init__(self, train, mode):
        self.mode = mode
        self.counts = {c: Counter() for c in LABELS}
        for statement, label in train:
            self.counts[label].update(features(statement, mode))
        self.vocabulary = set().union(*self.counts.values())

    def read(self, statement, copies):
        observed = features(statement, self.mode)
        scores = {}
        for label, terms in self.counts.items():
            denominator = terms.total() + len(self.vocabulary)
            likelihood = prod((F(terms[t] + 1, denominator) ** count
                               for t, count in observed.items() if t in self.vocabulary), start=F(1))
            scores[label] = likelihood ** copies
        maximum = max(scores.values())
        tied = [k for k, value in scores.items() if value == maximum]
        return (tied[0] if len(tied) == 1 else "unresolved", maximum / sum(scores.values()))


def predictions():
    train, test = load()
    rows, sizes = {}, {}
    for mode in MODES:
        learner = Reader(train, mode)
        sizes[mode] = len(learner.vocabulary)
        rows[mode] = []
        for group, text, reference in test:
            estimates = [learner.read(text, k) for k in COPIES]
            need(len({a for a, _ in estimates}) == 1, "repetition changed the winner")
            row = dict(group=group, text=text, reference=reference, guessed=estimates[0][0],
                       words=features(text, "words").total(),
                       topMillionths=[int(score * 1_000_000) for _, score in estimates],
                       auto=[score >= THRESHOLD for _, score in estimates])
            rows[mode].append(row)
    return rows, sizes


def _packet(origin, opinion, repeat):
    """Modify one reviewed end-user field only in a fresh closed synthetic fixture."""
    packet = library.case("export")
    claim, check = (observation(packet, "end-user", role) for role in ("claimant", "verifier"))
    if origin == "absent":
        packet["evidence"].remove(check)
        base = claim
    else:
        check["value"] = {"match": True, "different": False, "unresolved": None}[opinion]
        if origin == "linked":
            check["roots"] = [claim["origin"]]
        base = check
    for n in range(1, repeat):
        # A copy carries its existing source and all known lineage.
        packet["evidence"].append(dict(deepcopy(base), id=f"exercise-copy-{n}"))
    return packet


def docket(origin, opinion):
    """One stipulated, scoped trial question. The claimant always affirms the proposed user."""
    if origin == "absent":
        return ASK
    if opinion == "different":
        return HOLD
    return REFER if origin == "independent" and opinion == "match" else ASK


def review():
    observed, changed, differences = [], {}, []
    for origin in ("absent", *DEPENDENCE):
        for opinion in (LABELS if origin != "absent" else (None,)):
            for copies in COPIES:
                packet = _packet(origin, opinion, copies)
                result = engine.evaluate(packet)
                need(not any(result["permissions"].values()), "unexpected authority")
                check = next(x for x in result["checks"] if x["id"] == "end-user")
                manual = docket(origin, opinion)
                row = dict(provenance=origin, reading=opinion, copies=copies, state=check["state"],
                           reason=check["reason"], merchant=result["handoff"], docket=manual,
                           requestSha256=sha(packet), blocking=result["blocking"], gaps=result["open"])
                observed.append(row)
                changed[origin, opinion, copies] = result["handoff"]
                if result["handoff"] != manual:
                    differences.append(row)
    return observed, changed, differences


def compare(rows, column, decisions, adjudicate):
    counts, shifts = Counter(), Counter()
    copies = COPIES[column]
    for row in rows:
        auto, answer, guess = row["auto"][column], row["reference"], row["guessed"]
        used = answer if adjudicate and not auto else guess
        counts["items"] += 1
        counts["errors"] += int(used != answer)
        counts["adjudications"] += int(adjudicate and not auto)
        counts["highScoreErrors"] += int(auto and guess != answer)
        counts["highScoreReadings"] += int(auto)
        for basis in DEPENDENCE:
            wanted = decisions[basis, answer, copies]
            actual = decisions[basis, used, copies]
            shifts[wanted + "/" + actual] += 1
            counts["decisionPairs"] += 1
            counts["decisionErrors"] += int(actual != wanted)
            counts["missedHolds"] += int(wanted == HOLD and actual != HOLD)
            counts["excessReferrals"] += int(wanted != REFER and actual == REFER)
            counts["extraHolds"] += int(wanted != HOLD and actual == HOLD)
    return dict(counts, transitions=dict(shifts))


def cost_limits(scored, billed):
    # A statement is read once in the capable baseline. Each charged copy
    # incurs the model cost, and each reviewed origin incurs one manual reading.
    n, checks, errors = (scored[k] for k in ("items", "adjudications", "errors"))
    limits = []
    for rate in (F(0), F(1, 100), F(1, 10), F(1, 2)):
        cost = n*billed*rate + checks
        room = n-cost
        limits.append(dict(unitCost=str(rate), directCost=str(cost), remaining=str(room),
                           costPerMistakeAtTie=str(room/errors) if room >= 0 and errors else None,
                           volumeFactorAtTie=str(F(n)/cost) if cost else None))
    return limits


def new_information(decisions):
    """Hypotheses only. No observed sample fraction enters these calculations.

    Asking leaves a legitimate order delayed (cost 1). Incorrectly holding it
    costs 3. A mistaken referral on an adverse file costs 100. Other handoffs
    have zero cost here. An unusable response restores the prior fallback.
    """
    losses = {"match": {HOLD: 3, ASK: 1, REFER: 0},
              "different": {HOLD: 0, ASK: 0, REFER: 100}}

    def expected(route, adverse, usable, wrong):
        total = F(0)
        for truth, prior, error in (("match", 1-adverse, "different"), ("different", adverse, "match")):
            loss = losses[truth]
            no_answer = loss[route("absent", None)]
            correct = loss[route("independent", truth)]
            incorrect = loss[route("independent", error)]
            total += prior*((1-usable)*no_answer + usable*((1-wrong)*correct + wrong*incorrect))
        return total

    grid = []
    for adverse in (F(0), F(1, 100), F(1, 5), F(1, 2)):
        for usable in (F(0), F(1, 2), F(1)):
            for wrong in (F(0), F(1, 100), F(1, 10)):
                wait = 1-adverse
                offered = expected(lambda source, opinion: decisions[source, opinion, 1], adverse, usable, wrong)
                ordinary = expected(docket, adverse, usable, wrong)
                grid.append(dict(adverse=str(adverse), usable=str(usable), wrong=str(wrong),
                                 priorLoss=str(wait), withCheck=str(offered), changeBeforeFee=str(wait-offered),
                                 extraValueAtEqualAccess=str(ordinary-offered)))
    return grid


def summarize(rows, decisions):
    out = {}
    for mode, cases in rows.items():
        groups = {}
        for group in sorted({r["group"] for r in cases}):
            subset = [r for r in cases if r["group"] == group]
            groups[group] = compare(subset, 0, decisions, False)
        counts = []
        for i, copies in enumerate(COPIES):
            forced = compare(cases, i, decisions, False)
            assisted = compare(cases, i, decisions, True)
            dedup = compare(cases, 0, decisions, True)
            counts.append(dict(copies=copies, forced=forced, assisted=assisted, grouped=dedup,
                               directInputs=copies*len(cases), wordsRead=copies*sum(r["words"] for r in cases),
                               costs=dict(forced=cost_limits(forced, copies), assisted=cost_limits(assisted, copies),
                                          grouped=cost_limits(dedup, 1))))
        out[mode] = dict(byGroup=groups, byCopies=counts)
    return out


def controls(patterns):
    # Witnesses are hidden conditions used only to score a genuinely identical
    # observation. Their names and labels cannot enter an engine request.
    witness = next(p for p in patterns if p["provenance"] == "independent"
                   and p["reading"] == "match" and p["copies"] == 1)
    observed = {k: witness[k] for k in ("requestSha256", "merchant", "docket")}
    return [dict(world=k, appropriateIfKnown=v, **observed) for k, v in
            (("confirmed", REFER), ("unreportedCommonOrigin", ASK), ("incorrectPositive", HOLD))]


def run():
    rows, sizes = predictions()
    patterns, decisions, differences = review()
    analysis = summarize(rows, decisions)
    baseline = compare([{**r, "guessed": "unresolved"} for r in rows["words"]], 0, decisions, False)
    weak = {key: baseline[key] for key in ("items", "errors", "decisionPairs", "decisionErrors")}
    constants = dict(choices=LABELS, orderedCopies=COPIES, threshold=str(THRESHOLD), vocabulary=sizes)
    return dict(version="asymmetry/1", planCommit=PLAN, frozenSha256=LOCK,
                codeSha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                constants=constants, unresolvedGuess=weak,
                patterns=patterns, differences=differences, pairedWorlds=controls(patterns),
                decisionTables=analysis, readers=rows, informationSensitivity=new_information(decisions))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = run()
    if args.check:
        need(canonical(result) == canonical(json.loads((HERE/"results.json").read_bytes())), "results changed")
        print(f"Reproduced {len(result['patterns'])} merchant patterns and "
              f"{len(result['readers']['words'])} synthetic statements per model")
    else:
        print(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False))
