"""Recheck current CLI streams, adjudication, bindings and controls without editing the trial."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import subprocess
import sys
import adjudicate
from grade import HOME, load, worksheet_comparison


def run():
    first,journal=adjudicate.check_files()
    cases,key,pairs=(load(name) for name in ("cases.json","answers.json","pairs.json"))
    assert worksheet_comparison(cases,key,pairs)==first["baseline"]
    for table in ("AUDIT.sha256","REPORT.sha256"):
        for entry in (HOME/table).read_text().splitlines():
            digest,name=entry.split(None,1)
            assert hashlib.sha256((HOME/name).read_bytes()).hexdigest()==digest,name
    assert journal.keys()==cases.keys()
    for script,args in (("grade.py",["--review","first"]),("adjudicate.py",["--review"]),("contrasts.py",[])):
        subprocess.run([sys.executable,"-B",script,*args],check=True,cwd=HOME,stdout=subprocess.DEVNULL)
    def assess(k):
        result=subprocess.run([sys.executable,"-B","-m","wse.commerce","draw-review","-"],
                              input=cases[k].encode(),capture_output=True,cwd=HOME.parents[2],timeout=60)
        observed=journal[k]
        assert hashlib.sha256(result.stdout).hexdigest()==observed["outHash"],k
        assert hashlib.sha256(result.stderr).hexdigest()==observed["errHash"],k
        assert result.returncode==observed["rc"],k
        if result.returncode:
            status=adjudicate.rejection(result.returncode,result.stdout,result.stderr,observed)
            assert status["sameAsFirst"] and status["errorOnly"] and status["flagCount"]==4,k
        return int(result.returncode==0)
    with ThreadPoolExecutor(3) as pool:
        good=sum(pool.map(assess,cases))
    assert good==99 and len(cases)-good==97
    print("Frozen first score and separate adjudication reproduced. Live streams identical on 99 valid and 97 malformed files.")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Assertions required")
    run()
