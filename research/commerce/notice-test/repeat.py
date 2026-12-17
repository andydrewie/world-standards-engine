"""Run the repair in a new process without changing the first experiment."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trial
import comparison

REPAIR = 'ab28b266e1ac9a08bee7b8fa5c4e33e8e6d9d881'


def repaired():
    with TemporaryDirectory(prefix='notice-followup-') as tmp:
        n = trial.load(Path(tmp).resolve(), REPAIR)
        return dict(candidate=REPAIR, plan=trial.PLAN, planSha256=trial.PLAN_HASH,
                    agreementSha256=trial.SPEC_HASH, moduleSha256=trial.digest(Path(n.__file__).read_bytes()),
                    kernelSha256=trial.BINARY, traces=trial.traces(n), challenges=trial.probes(n))


if __name__ == '__main__':
    if sys.argv[1:] == ['trial']:
        result = repaired()
    elif sys.argv[1:] == ['docket']:
        result = comparison.compare(REPAIR)
    else:
        raise SystemExit('choose trial or docket')
    print(json.dumps(result, indent=2, sort_keys=True))
