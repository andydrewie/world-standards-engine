"""Replay pinned early projections on their original inputs and compare a separate current capture.

Use a complete private history. No network or writes to the study directory.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OLD="c4edd61fcae007f70fce8c703df6864e63618692"
NOW="884cf67d4fb4fcb9117dde45087e84a9be4b303f64618375366b088b4e811f2e"


def need(test, message):
    if not test:
        raise ValueError(message)


def run(root, name, *args):
    env={k:v for k,v in os.environ.items() if k not in ("PYTHONPATH","PYTHONHOME","WSE_REVIEW_ROOT")}
    env["WSE_REVIEW_ROOT"]=str(root)
    return subprocess.check_output([sys.executable,"-B",HERE/(name+".py"),*args],cwd=root,env=env)


def earlier():
    with tempfile.TemporaryDirectory(prefix="prior-scope-") as directory:
        d=Path(directory)
        git=["git","--no-replace-objects","archive","--format=tar",OLD,"adapters","wse","engine",
             "lean-toolchain","research","catalog","cases","schemas","runs"]
        with subprocess.Popen(git,cwd=ROOT,stdout=subprocess.PIPE) as archive:
            with tarfile.open(fileobj=archive.stdout,mode="r|") as reader:
                for token in reader:
                    need(token.isfile() or token.isdir(),"Unexpected archive member")
                    reader.extract(token,d,filter="data")
            need(archive.wait()==0,"Cannot reconstruct study checkout")
        # The same compiled and independently tested Lean decision primitives
        # are used in both trials. Compare every locked source before reuse.
        lock="research/commerce/record/kernel.sha256"
        need((d/lock).read_bytes()==(ROOT/lock).read_bytes(),"historic core lock differs")
        for row in (d/lock).read_text().splitlines():
            h, file=row.split(maxsplit=1)
            for base in (ROOT,d):
                need(hashlib.sha256((base/file).read_bytes()).hexdigest()==h,"core mismatch: "+file)
        exe=Path(".lake/build/bin/wse-commerce")
        (d/exe).parent.mkdir(parents=True)
        (d/exe).symlink_to(ROOT/exe)
        print(run(d,"check").decode().strip())
        for name, out in (("scope","scope"),("role_scope","role_scope"),
                          ("dates","dates"),("draft","proposed")):
            need(run(d,name)==(HERE/(out+".json")).read_bytes(),"exact historic replay changed: "+name)


def current():
    expected=(HERE/"role_scope_current.json").read_bytes()
    need(hashlib.sha256(expected).hexdigest()==NOW,"updated role review changed")
    for name, out in (("scope","scope"),("role_scope","role_scope_current"),
                      ("dates","dates"),("draft","proposed")):
        need(run(ROOT,name)==(HERE/(out+".json")).read_bytes(),"exact current replay changed: "+name)
    left=json.loads((HERE/"role_scope.json").read_bytes())
    right=json.loads(expected)
    for data in (left,right):
        modules=data.pop("modules")
        need(len(modules)==5,"missing module checks")
    need(len(left["results"])==len(right["results"])==6,"cases changed")
    for key, a in left["results"].items():
        b=right["results"][key]
        need(a.pop("outputDigest")!=b.pop("outputDigest"),"missing revision distinction")
    need(left==right,"new decision, scope, role finding or input")
    print("Both editions match their exact recorded results. The six decision projections agree across editions.")


if __name__=="__main__":
    earlier()
    current()
