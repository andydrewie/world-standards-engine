"""Preserve first objections and compare a fresh run with the corrected archive."""
from hashlib import sha256
import json
import lzma
from pathlib import Path
import subprocess
import sys

TEST=Path(__file__).resolve().parent.parent/"continuation-test"
ROOT=TEST.parents[2]
LOCK={
    "freeze":"e683779c2fdad6e806249b893696f969b150d91adc3952b10c104e287fced3c7",
    "first":"3fa5cc3d58e90f2e620b89af23b326c3b4c792b410cf8e3983a2fbda55d89b06",
    "regression":"4be90beecf933c240ebf9b53faf65a73c2271abef988496d7d8331a3e4a0a57c",
}


def need(test,why):
    if not test:
        raise ValueError(why)


def run(*args):
    return subprocess.check_output([sys.executable,"-B",*args],cwd=TEST)


def check_freezes():
    for label,expect in LOCK.items():
        manifest=(TEST/(label+".sha256")).read_bytes()
        need(sha256(manifest).hexdigest()==expect,label+" manifest mismatch")
        for line in manifest.decode().splitlines():
            digest,name=line.split()
            need(Path(name).name==name and sha256((TEST/name).read_bytes()).hexdigest()==digest,name)
    run("panel.py")
    for args,path in [
        (["score.py","first.jsonl.xz"],"first-score.json"),
        (["score.py","repaired.jsonl.xz"],"repaired-score.json"),
        (["compare.py"],"comparison.json"),
        (["misaligned.py","repaired.jsonl.xz","misaligned.jsonl.xz"],"misaligned-score.json"),
    ]:
        need(run(*args)==(TEST/path).read_bytes(),path+" mismatch")
    first=json.loads((TEST/"first-score.json").read_bytes())
    need(first["counts"]["visible_findings"]==[1089,1098],"missing original failure")


def records(path):
    with lzma.open(path,"rt") as stream:
        rows=[json.loads(line) for line in stream]
    ordinary=[(r["name"],r["sha256"],r["code"],r["stdout"],r["stderr"]) for r in rows if "name" in r]
    need(len(ordinary)==len({r[0] for r in ordinary})==264,"unexpected number of case records")
    return sorted(ordinary)


def check_current(archive):
    revision=subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    need(not archive.exists() and not archive.resolve().is_relative_to(ROOT),"new archive outside source tree required")
    run("execute.py",ROOT,revision,archive)
    latest=json.loads(run("score.py",archive))
    need(records(archive)==records(TEST/"repaired.jsonl.xz"),"main or disputed behavior changed")
    need(latest["counts"]["visible_findings"]==[1098,1098] and not latest["failures"],"repaired key mismatch")
    print(json.dumps(dict(revision=revision,counts=latest["counts"],routes=latest["routes"]),sort_keys=True))


if __name__=="__main__":
    if not __debug__ or len(sys.argv)>2:
        raise SystemExit("use unoptimized Python. Optional argument is a new path to save a current .jsonl.xz archive")
    check_freezes()
    print("Three locks, scores and the nine initial missing observations reproduced.",flush=True)
    if len(sys.argv)==2:
        check_current(Path(sys.argv[1]).resolve())
