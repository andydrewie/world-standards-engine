"""Test multi-source evidence on all nonempty subsets of three declared roots."""
from itertools import product, combinations
import json

from register import HERE, check, digest, read
from stress import evaluate, example, observation, sha

SPEC = "6a01293a6db1d6a17777f5dda75b163f1d6570139314437e984e8a8ae1661f75"


def packet():
    p = example("advance")
    return p, (observation(p, "account", "claimant"), observation(p, "account"))


def route(p):
    result = evaluate(p)
    check(not any(result["permissions"].values()), "permission granted")
    if result["handoff"] == "human-review":
        check(not result["open"] and not result["blocking"], "unexpected unresolved finding")
        return True
    check(result["handoff"] == "seek-evidence" and "account" in result["open"], "unexpected handoff")
    return False


def run():
    path = HERE / "lineage.json"
    check(digest(path.read_bytes()) == SPEC, "changed specification")
    specification = read(path)
    roots = specification["roots"]
    choices = [list(s) for n in range(1, len(roots) + 1) for s in combinations(roots, n)]
    methods = ("digestOnly", "sharedClass", "explicitRoots")
    counts = {m: dict(missedDependence=0, unnecessaryQuestions=0) for m in methods}
    pairs = []
    for left, right in product(choices, repeat=2):
        expected = set(left).isdisjoint(right)
        observed = {}
        for method in methods:
            p, sides = packet()
            for side, inputs in zip(sides, (left, right), strict=True):
                side["origin"] = "same" if method == "sharedClass" else sha(inputs)
                if method == "explicitRoots":
                    side["roots"] = inputs
            decision = route(p)
            observed[method] = decision
            if expected != decision:
                counts[method]["unnecessaryQuestions" if expected else "missedDependence"] += 1
        pairs.append(dict(left="".join(left), right="".join(right), disjoint=expected, humanReview=observed))
    disjoint = sum(x["disjoint"] for x in pairs)
    counts.update(pairs=len(pairs), disjoint=disjoint, overlap=len(pairs) - disjoint)
    failures = [m for m, v in specification["expected"].items() if counts.get(m) != v]
    checks = []
    for side, field in product((0, 1), specification["crossFields"]):
        p, sides = packet()
        sides[side]["roots"] = [sides[1 - side][field]]
        passed = not route(p)
        key = sides[side]["role"] + "-" + field
        checks.append(dict(test=key, passed=passed))
        if not passed:
            failures.append(key)
    for i, invalid in enumerate(specification["invalidInputs"]):
        p, sides = packet()
        sides[0]["roots"] = invalid
        try:
            evaluate(p)
            passed = False
        except ValueError as error:
            passed = "roots" in str(error) or "schema" in str(error)
        key = "malformed-" + str(i)
        checks.append(dict(test=key, passed=passed))
        if not passed:
            failures.append(key)
    return dict(version="origin-overlap-results/1", expectationSha256=SPEC, outcomes=pairs,
                counts=counts, controls=checks, failures=failures)


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
    if result["failures"]:
        raise SystemExit(1)
