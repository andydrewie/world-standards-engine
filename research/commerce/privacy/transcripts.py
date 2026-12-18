"""Reconstruct recipient equivalence classes independently of the private ledger."""
from collections import defaultdict
from itertools import product
import json
from pathlib import Path

from wse.commerce.privacy import QueryLedger

MENU = tuple(range(10, 18))
TESTS = tuple(range(10, 19))
ACTORS = ("buyer", "lender", "buyer")
REPORT = Path(__file__).with_name("transcripts.json")


def oracle(questions, policy):
    """Direct, bottom-up grouping by *actual visible* sequences, including refusals."""
    observed = {n: () for n in MENU}
    for i, threshold in enumerate(questions):
        groups = defaultdict(list)
        for n in MENU:
            if policy == "separate-books":
                seen = tuple(answer for j, answer in enumerate(observed[n]) if ACTORS[j] == ACTORS[i])
            else:
                seen = observed[n]
            groups[seen].append(n)
        for group in groups.values():
            answers = [n >= threshold for n in group]
            for n, answer in zip(group, answers):
                if policy == "answer-all":
                    refuse = False
                elif policy == "inspect-actual-branch":
                    refuse = answers.count(answer) < 2
                else:
                    refuse = any(answers.count(outcome) < 2 for outcome in set(answers))
                observed[n] += (None if refuse else answer,)
    return observed


def measure():
    policies = ("answer-all", "separate-books", "inspect-actual-branch", "guarded", "withhold-all")
    totals = {policy: dict(singletons=0, answers=0, wrongAnswers=0) for policy in policies}
    schedules = 0
    for questions in product(TESTS, repeat=len(ACTORS)):
        schedules += 1
        for policy in policies:
            observations = (oracle(questions, policy) if policy != "withhold-all" else
                            {n: (None,) * len(ACTORS) for n in MENU})
            cells = defaultdict(list)
            for n, transcript in observations.items():
                cells[transcript].append(n)
                for question, answer in zip(questions, transcript):
                    if answer is not None:
                        totals[policy]["answers"] += 1
                        totals[policy]["wrongAnswers"] += answer is not (n >= question)
            for transcript, members in cells.items():
                totals[policy]["singletons"] += len(members) == 1
                if policy != "guarded":
                    continue
                for initial in members:
                    ledger = QueryLedger(initial, frozenset(MENU), history_complete=True)
                    received = tuple(ledger.ask(actor, threshold)
                                     for actor, threshold in zip(ACTORS, questions))
                    if received != transcript or ledger.remaining != len(members) or len(members) < 2:
                        raise ValueError((questions, initial, transcript, received, members))
    return dict(initialQuantities=MENU, actors=ACTORS, thresholds=TESTS, schedules=schedules,
                fileSchedules=schedules * len(MENU), requestedAnswers=schedules * len(MENU) * len(ACTORS),
                counts=totals)


if __name__ == "__main__":
    result = json.dumps(measure(), indent=2) + "\n"
    print(result, end="")
    if REPORT.read_text() != result:
        raise SystemExit("Stored evidence differs from the direct enumeration")
