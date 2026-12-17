"""Offline controls for the synthetic receiver. No remote key service or persistent keys."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from multiprocessing import get_context
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
import argparse
import json

from wse.commerce import notice as n, receiver as r
from wse.commerce.wire import need, canonical

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def _start(barrier):
    global _barrier
    _barrier = barrier


def _attempt(path, anchor, invitation, packet, on):
    # Each child has only the public anchor, the independently expected
    # invitation, and the signed bytes. No signer or private key is passed.
    receiver = r.Receiver(path, anchor)
    _barrier.wait(timeout=45)
    result = receiver.admit(invitation, packet, on)
    return result["admittedOnce"]


def concurrent_attempts(path, anchor, invitation, packet, on):
    ctx = get_context("spawn")
    with ProcessPoolExecutor(2, mp_context=ctx, initializer=_start, initargs=(ctx.Barrier(2),)) as pool:
        workers = [pool.submit(_attempt, path, anchor, invitation, packet, on) for _ in range(2)]
        return sorted(w.result(timeout=90) for w in workers)


def controls():
    on = n.DEADLINE
    example = n.demo("complete", on, "distributor")
    consent = r._fixture_grant(example)
    # Public fixture facts suffice to synthesize an equal extract. No signed
    # packet, contact or independent identity claim supplied by this control.
    guessed = dict(request=example["key"], issuer="maker", recipient="reseller", purpose="distribution-review",
                   action="export", notice="routine", corrects=None, received="2026-12-03")
    expected = dict(on=on, request=example["key"], recipient="reseller", purpose=n.PURPOSE)
    usual = n.check_receipt("complete", guessed, used=(), **expected)
    try:
        n.check_receipt("complete", guessed, used=[guessed["request"]], **expected)
    except ValueError:
        tracked = False
    else:
        tracked = True
    lost = n.check_receipt("complete", guessed, used=(), **expected)
    signatures = r.Signers()
    with TemporaryDirectory() as scratch:
        main = Path(scratch) / "desk.sqlite"
        old = Path(scratch) / "before.sqlite"
        desk = r.Receiver.create(main, signatures.pins)
        invitation = desk.invite("complete", consent, on)
        proof = signatures.present(invitation, on)
        # Closed, committed file before admission. A rollback control deliberately
        # forks this one-use history instead of assuming an intact installation.
        copyfile(main, old)
        concurrent = concurrent_attempts(main, desk.anchor, invitation, proof, on)
        replay = r.Receiver(main, desk.anchor).admit(invitation, proof, on)
        missing = r.Receiver(Path(scratch) / "absent.sqlite", desk.anchor).admit(invitation, proof, on)
        restored = r.Receiver(old, desk.anchor).admit(invitation, proof, on)
        bare = r.Receiver.create(Path(scratch) / "other.sqlite", signatures.pins)
        attempt = bare.invite("complete", consent, on)
        unsigned = canonical(dict(body=r._body(attempt, guessed), signatures={}))
        failed = bare.admit(attempt, unsigned, on)
        retry = bare.admit(attempt, signatures.present(attempt, on), on)
    need(usual and not tracked and lost, "public correspondence control changed")
    need(concurrent == [False, True] and not replay["admittedOnce"], "one-use admission failed")
    need(not missing["admittedOnce"] and restored["admittedOnce"], "state-loss controls changed")
    need(failed["matchesCurrentRecord"] and not failed["admittedOnce"] and not retry["admittedOnce"],
         "unsigned control changed")
    return dict(publicCorrespondence=dict(copied=usual, spent=tracked, afterHistoryLoss=lost),
                admission=dict(simultaneous=concurrent, reopened=replay["admittedOnce"],
                               missingStore=missing["admittedOnce"], priorCopy=restored["admittedOnce"],
                               unsigned=failed["admittedOnce"], retryAfterInvalid=retry["admittedOnce"]))


def reproduce():
    cases = {}
    for name in ("sent", "delivered", "complete", "corrected", "merchant-hold", "revoked",
                 "hidden", "hidden-withdrawal"):
        result = r.demo(name)
        need(result["status"] != "unavailable", "optional Ed25519 backend unavailable")
        need(not any(result["permissions"].values()), "unexpected permission")
        cases[name] = dict(status=result["status"], merchant=result["merchantHandoff"],
                           agreement=result["agreementHandoff"], accepted=result["admission"]["admittedOnce"],
                           replay=result["replay"]["admittedOnce"], withdrawal=result["withdrawalRecorded"],
                           afterWithdrawal=result["revoked"]["admittedOnce"], digest=result["digest"])
    need(cases["complete"] == cases["hidden"] == cases["hidden-withdrawal"], "hidden facts leaked")
    return dict(version=r.PROFILE, cases=cases, observations=controls(),
                sourceSha256={str(f.relative_to(ROOT)): sha256(f.read_bytes()).hexdigest() for f in (
                    Path(__file__).resolve(), Path(n.__file__).resolve(), Path(r.__file__).resolve(),
                    n.REGISTER, ROOT / "tests/commerce/test_receiver.py")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = reproduce()
    if args.check:
        need(result == json.loads((HERE / "results.json").read_bytes()), "receiver comparison changed")
        print("Reproduced signed admission, two-process contention, withdrawal and history-loss controls.")
    else:
        print(json.dumps(result, indent=2, sort_keys=True))
