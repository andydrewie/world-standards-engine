"""Check the dated independent experiment and rerun the same private interface.

Requires a clean checkout. No changes to the original proof, packet or key.
"""
from hashlib import sha256
import json
import lzma
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[3]
TEST=ROOT/"research/commerce/objection-test"
PROOF="c28e7feb82c981567a8ae01adfcd5289bcde29d61fa88d2805fdb6630d10eec1"
FROZEN="a4fc27cb462fc3b50b68550a18bce8d4c583062f18e18bf5f2ba48edb554730e"


def compare(path, observed, revision):
    def rows(file):
        with lzma.open(file, "rt") as fp:
            meta,*data,footer=map(json.loads,fp)
            return meta,data
    _,before=rows(path)
    meta,current=rows(observed)
    if (meta["commit"]!=revision or meta["freeze"]!=FROZEN or
        before!=current or not current or len({r['name'] for r in current})!=len(current)):
        raise ValueError("transcript mismatch for "+path.name)
    return len(current)


def check(out):
    if not __debug__ or out.resolve().is_relative_to(ROOT):
        raise ValueError("use nonoptimized Python and new private output directory outside checkout")
    if sha256((TEST/"freeze.sha256").read_bytes()).hexdigest()!=FROZEN:
        raise ValueError("unexpected freeze")
    out.mkdir(mode=0o700)
    def run(script,*args):
        return subprocess.check_output([sys.executable,"-B",script,*args],cwd=TEST)
    revision=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    if sha256((TEST/"receipts.sha256").read_bytes()).hexdigest()!=PROOF:
        raise ValueError("unexpected original transcript")
    print(run("panel.py").decode().strip(),flush=True)
    print(run("verify.py").decode().strip(),flush=True)
    if json.loads(run("audit.py",ROOT))!=json.loads((TEST/"audit.json").read_bytes()):
        raise ValueError("independent audit mismatch")
    for name,param in (("first","main"),("reserve","reserve"),("disclosure",None)):
        src=TEST/(name+".jsonl.xz")
        dst=out/src.name
        if param is None:
            run("disclosure.py",ROOT,revision,dst)
        else:
            run("execute.py",ROOT,revision,param,dst)
        print(revision,name,compare(src,dst,revision),"complete replies reproduced",flush=True)


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("recheck.py NEW_DIRECTORY")
    check(Path(sys.argv[1]).resolve())
