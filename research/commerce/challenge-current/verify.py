"""Regrade an archived result by default. Repeating a failure is different from passing its criterion."""
import argparse
from collections import Counter
import sys

from frozen import (CAPTURED, CORE_FILES, HERE, ORIGIN, ROOT, assess, canon, historical,
                    integrity, load, pretty, require)
from run import evaluate, historical_checkout, read
from score import comparison, describe_change, summary

def display(name, archive, report, failures):
    print(name, archive["stamp"]["implementationSha256"])
    print("Kernel executable", archive["stamp"]["executableSha256"])
    for key, row in report["sets"].items():
        print(f'{key} exact {row["exactMatches"]}/{row["cases"]}, routes {row["matchingRoutes"]}/{row["cases"]}, '
              f'missed holds {row["missedHolds"]}/{row["requiredHolds"]}, '
              f'false alarms {row["falseAlarms"]}/{row["eligible"]}, stable repeats {row["stableRepeats"]}')
    print("All original criteria met", report["allOriginalCriteriaMet"])
    for row in failures:
        print(row["id"], "expected", row["expectedRoute"], "observed", row["observedRoute"], row["errors"])


def check(groups, *, git=False):
    archive = read()
    require(archive["verifiedRevision"] == CAPTURED, "capture revision")
    if git:
        assess.verify_revision(archive["stamp"], ROOT, CAPTURED)
        assess.verify_revision(historical()[0]["stamp"], ROOT, ORIGIN)
        print("Historical input derivation and both source manifests match Git")
    score, failures, changes = summary(groups, archive)
    for name, doc in [("score", score), ("failures", failures), ("changes", changes)]:
        require(pretty(doc) == (HERE / (name + ".json")).read_bytes(), "stored " + name + " drift")
    display("Archived", archive, score, failures)
    return archive, score, changes


def change_counts(old, current):
    shifts = Counter()
    for then, now in zip(old["observations"], current["observations"], strict=True):
        delta = describe_change(then, now)
        shifts["differentResponseDigests"] += int(then["replaySha256"] != now["replaySha256"])
        shifts["changedRoutes"] += int(delta["earlierRoute"] != delta["observedRoute"])
        for k in ("addedChecks", "removedChecks", "changedStates", "changedScopes", "changedBases"):
            shifts[k] += len(delta[k])
    return dict(shifts)


def main(args):
    integrity(HERE / "SHA256SUMS", CORE_FILES)
    groups = load(git=args.git)
    saved, score, changes = check(groups, git=args.git)
    if args.historical or args.live:
        if args.historical:
            with historical_checkout(args.historical) as isolated:
                actual = evaluate(groups, root=isolated, confirm_git=True)
        else:
            actual = evaluate(groups)
        observed, failures, current_changes = summary(groups, actual)
        display("Historical replay" if args.historical else "Live", actual, observed, failures)
        print("Delta from archived responses", change_counts(saved, actual))
        if args.historical:
            require(canon(saved["observations"]) == canon(actual["observations"]), "historical response drift")
        require(canon(comparison(score, changes)) == canon(comparison(observed, current_changes)),
                "live decisions or original scoring changed, inspect the differences above")
        score = observed
    print("Reproduction checks passed. Consult the original criteria result separately.")
    return 1 if args.require_pass and not score["allOriginalCriteriaMet"] else 0


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true", help="Read and regrade the archive (default)")
    p.add_argument("--git", action="store_true", help="Also verify historical blobs using full local history")
    live = p.add_mutually_exclusive_group()
    live.add_argument("--live", action="store_true", help="Also evaluate all canonical lines on the local installation")
    live.add_argument("--historical", metavar="SCRATCH", help="Repeat archived implementation in a fresh Git-derived tree")
    p.add_argument("--require-pass", action="store_true", help="Exit 1 on any preserved criterion failure")
    sys.exit(main(p.parse_args()))
