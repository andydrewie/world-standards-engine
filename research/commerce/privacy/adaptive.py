"""Post-score challenge. A question may depend on the observed answers and refusals."""
from collections import defaultdict
from itertools import combinations, product
import json

from wse.commerce.privacy import QueryLedger
from .transcripts import TESTS, oracle


def next_threshold(step, observed):
    if step == 0:
        return 14
    if step == 1:
        return {True: 15, False: 13, None: 12}[observed[-1]]
    if step == 2:
        return {True: 16, False: 12, None: 15}[observed[-1]]
    return 14 if observed[-1] is not None else 11


def measure():
    totals = dict(priors=0, files=0, alreadyUnique=0, exposedByNewAnswers=0,
                  requests=0, answered=0, incorrect=0)
    for n in range(1, 9):
        for candidate_list in combinations(range(10, 18), n):
            prior = frozenset(candidate_list)
            totals["priors"] += 1
            totals["files"] += n
            totals["alreadyUnique"] += n == 1
            ledgers = {v: QueryLedger(v, prior, history_complete=True) for v in prior}
            observed = {v: () for v in prior}
            for step, actor in enumerate(("buyer", "lender", "lender", "buyer")):
                groups = defaultdict(set)
                for v in prior:
                    groups[observed[v]].add(v)
                for previous, group in groups.items():
                    threshold = next_threshold(step, previous)
                    cut = threshold + int(step >= 2)  # A public loss of one after question two.
                    counts = [sum(x < cut for x in group), sum(x >= cut for x in group)]
                    for v in group:
                        if step == 2:
                            ledgers[v].correct(-1)
                        answer = ledgers[v].ask(actor, threshold)
                        observed[v] += (answer,)
                        totals["requests"] += 1
                        totals["answered"] += answer is not None
                        expected = None if 1 in counts else v >= cut
                        totals["incorrect"] += answer is not expected
                for v in prior:
                    size = sum(observed[w] == observed[v] for w in prior)
                    if size != ledgers[v].remaining:
                        raise ValueError("unrecognized transcript", v, observed[v])
            totals["exposedByNewAnswers"] += sum(
                n > 1 and list(observed.values()).count(trace) == 1 for trace in observed.values())
    return totals


def marginal_answers():
    """Post hoc. Was the Boolean outcome uncertain before this question?"""
    totals = {}
    for policy in ("answer-all", "separate-books", "inspect-actual-branch", "guarded"):
        counts = dict(uncertain=0, predictable=0, refused=0)
        for questions in product(TESTS, repeat=3):
            observed = oracle(questions, policy)
            for transcript in observed.values():
                for index, answer in enumerate(transcript):
                    if answer is None:
                        counts["refused"] += 1
                        continue
                    candidates = {value >= questions[index] for value, other in observed.items()
                                  if other[:index] == transcript[:index]}
                    counts["uncertain" if len(candidates) > 1 else "predictable"] += 1
        totals[policy] = counts
    return totals


if __name__ == "__main__":
    counts = measure()
    print(json.dumps(dict(adaptive=counts, marginal=marginal_answers()), indent=2))
    if counts["incorrect"] or counts["exposedByNewAnswers"]:
        raise SystemExit("Adaptive transcript challenge failed")
