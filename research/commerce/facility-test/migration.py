"""Compare the original and regenerated late-claim packets without storing packet data."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import linked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repository', type=Path)
    parser.add_argument('commit')
    parser.add_argument('--emit-first', action='store_true')
    args = parser.parse_args()
    need = linked.replay.demand
    need(sys.flags.isolated and sys.dont_write_bytecode, 'invoke with python3 -I -B')
    with TemporaryDirectory(prefix='facility-migration-') as temp:
        root = args.repository.resolve()
        f, fx, ex, _, _ = linked.load(root, args.commit, Path(temp).resolve())
        now = linked.build('late', f, fx, ex)
        if args.emit_first:
            need(args.commit == linked.FIRST, 'the original commit is required')
            print(json.dumps(now, sort_keys=True))
            return
        old = json.loads(subprocess.check_output(
            [sys.executable, '-I', '-B', __file__, root, linked.FIRST, '--emit-first']))
        base = linked.build('balanced', f, fx, ex)
        changed = [k for k in old['review'] if old['review'][k] != now['review'][k]]
        need(changed == ['subject'] and {**old, 'review': now['review']} == now, 'other input change')
        historical = json.loads((HERE / 'linked-first.json').read_bytes())
        original = next(x for x in historical['checks'] if x['design']['case'] == 'late')
        need(f.sha(old) == original['bundleSha256'], 'old input differs')
        result = dict(firstCommit=linked.FIRST, nextCommit=args.commit, onlyChangedPath='review.subject')
        for name, b in [('original', old), ('reissued', now), ('baseline', base)]:
            report = f.review(b)
            bank = report['independentInstrument']
            need(not any(report['permissions'].values()) and bank['honorDetermination'] is None,
                 'unexpected authority')
            result[name] = dict(bundleSha256=f.sha(b), subject=b['review']['subject'],
                                review=report['reviewState'], verdict=report['proposedFundingHandoff'],
                                deadline=bank['responseDeadline'], days=bank['daysRemaining'])
        print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
