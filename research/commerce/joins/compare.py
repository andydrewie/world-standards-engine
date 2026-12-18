"""Compare saved and optional fresh synthetic reviews without updating any first record."""
from pathlib import Path
import json,subprocess,sys

HERE=Path(__file__).resolve().parent
def rows(text):
    return {r["case"]:r for r in map(json.loads,text.splitlines()) if "case" in r}

def main(live=False, require=False):
    mismatches=[]
    for name in ("joins","ceilings","streams","copies"):
        saved=rows((HERE/("first.jsonl" if name=="joins" else name+"-first.jsonl")).read_text())
        data=rows(subprocess.check_output([sys.executable,"-B",str(HERE/(name+".py"))],text=True)) if live else saved
        assert saved.keys()==data.keys()
        for key,r in data.items():
            if saved[key]["result"]["input"]!=r["result"]["input"] or saved[key]["expected"]!=r["expected"]:
                raise ValueError("fixture changed "+key)
        failed=[r for r in data.values() if r["expected"]!=r["actual"]]
        mismatches.extend(r["case"] for r in failed)
        print(name, "differences", len(failed), "of",len(data))
        for r in failed:
            print("  ",r["case"],"expected",r["expected"],"observed",r["actual"])
    if require and mismatches:
        raise SystemExit(1)
    if live and mismatches!=["copy-reverse"]:
        raise ValueError("the ledger of differences changed, inspect before attributing")
    if not live and len(mismatches)!=20:
        raise ValueError("first comparison damaged")
if __name__=="__main__":
    if sys.argv[1:] not in ([],["--rerun"],["--rerun","--require-pass"]): raise ValueError("use --rerun or no argument")
    main("--rerun" in sys.argv,"--require-pass" in sys.argv)
