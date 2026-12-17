"""Replay the fixed synthetic study, or verify a separate archived candidate copy."""

from __future__ import annotations

import argparse
from collections import Counter
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
PRIOR = "949444bb1e6191f6bf4a7e077d370f0d4223a4ef3e779fd06aeb34e671dc0ff2"
FIXED = "f1bf704e194d4cf36bde9d5d1f529db96b58f9669c2fe1f60f41f53cf22c7ca3"


def digest(payload):
    raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return sha256(raw).hexdigest()


def require(result, message):
    if not result:
        raise ValueError(message)


def archived(path):
    """Only the exact independently identified prior synthetic candidate can run."""
    data = Path(path).read_bytes()
    require(sha256(data).hexdigest() == PRIOR, "unrecognized prior source")
    spec = importlib.util.spec_from_loader("old_regulation", loader=None)
    prior = importlib.util.module_from_spec(spec)
    exec(compile(data, "old_regulation", "exec"), prior.__dict__)
    cases = json.loads((ROOT / "challenges.json").read_text(encoding="utf-8"))
    require(cases["sourceBeforeRepair"] == PRIOR, "prior hash disagrees with challenge")
    results = []
    for case in cases["cases"]:
        inputs = prior.example(cases["example"]) | case["patch"]
        require(digest(inputs) == case["inputSHA256"], "prior input changed")
        record = prior.screen(cases["action"], cases["knowledge"], inputs)
        require(digest(record) == case["priorOutputSHA256"], "prior output changed")
        require(record["status"] == case["before"], "prior outcome changed")
        results.append(record["status"])
    return {"priorSHA256": PRIOR, "reproduced": results, "reliance": False}


def current():
    sys.path.insert(0, str(ROOT.parents[2]))
    from wse.commerce import regulation

    cases = (ROOT / "expectations.json").read_bytes()
    require(sha256(cases).hexdigest() == FIXED, "frozen expectations changed")
    record = json.loads(cases)
    rows = [(record["asOf"], record["asOf"], *case[1:]) for case in record["cases"]]
    rows.extend(record["transitions"])
    results = []
    for action, cutoff, patch, key, status, overall, reason in rows:
        result = regulation.screen(action, cutoff, regulation.example() | patch)
        match = [r for r in result["findings"] if r["id"] == key]
        require(len(match) == 1 and (match[0]["status"], result["status"]) == (status, overall), reason)
        require(result["authorized"] is False and result["executed"] is False, "authority escaped")
        results.append(result)
    return {"comparisons": len(results), "status": dict(Counter(r["status"] for r in results)),
            "sourceSHA256": sha256(Path(regulation.__file__).read_bytes()).hexdigest(),
            "resultsSHA256": digest(results), "reliance": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior", help="exact reconstructed prior study source for the three challenges")
    args = parser.parse_args()
    try:
        print(json.dumps(archived(args.prior) if args.prior else current(), sort_keys=True))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
