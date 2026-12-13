"""Check production assets and all filmed decisions without rendering on CI."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import json
import re
import wave

from research.chain.scenarios import cases

ROOT = Path(__file__).resolve().parents[1] / "film"
PRODUCT = "4bf05a06ff82df5204fcf3781b820f62c4074ca1"


def read(name):
    return json.loads((ROOT / name).read_bytes())


def check():
    for name, digest in read("records/files.json").items():
        assert sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
    subprocess.run([sys.executable, ROOT / "audio/captions.py", "--check"], check=True)
    for track in ("music", "foley", "narration"):
        with wave.open(str(ROOT / f"audio/stems/{track}.wav")) as wav:
            assert wav.getparams()[:4] == (2, 2, 48000, 2880000)
    plan = read("edit/plan.json")
    ledger = (ROOT / "records/CLAIMS.md").read_text()
    receipt = read("captures/receipt.json")
    delivery = read("records/render.json")
    assert receipt["source"] == delivery["source"] == PRODUCT
    assert len(delivery["distributions"]) == 6
    assert plan[0][1] == 0 and plan[-1][2] == 1800
    assert all(a[2] == b[1] for a, b in zip(plan, plan[1:]))
    assert len(delivery["assets"]) == 2*len(plan)
    for shot in delivery["assets"]:
        key, start, end, _, claims, scene = next(row for row in plan if row[0] == shot["shot_id"])
        assert [shot[x] for x in ("actionIn", "actionOut", "claimIds", "branch")] == [start, end, claims, scene]
        assert all("| " + tag + " |" in ledger for tag in claims)
        assert delivery["distributions"][shot["master"]]["sha256"] == shot["sha256"]
        assert shot["sourceCommit"] == PRODUCT
        for path, h in shot["files"].items():
            assert sha256((ROOT / path).read_bytes()).hexdigest() == h
    page = (ROOT.parent / "player/index.html").read_text()
    script = re.findall(r'<div class="script" lang="en">(.*?)</div>', page, re.S)[0]
    assert " ".join(re.sub("<[^>]+>", " ", script).split()) == " ".join(line[2] for line in read("audio/lines.json"))
    records = cases()
    expected = {"base": ("yes",12,12), "tested": ("open",15,16),
                "refused": ("no",15,16), "written": ("yes",16,16)}
    for key, (answer, n, total) in expected.items():
        assert records[key]["packet"] == read(f"captures/{key}.json")
        brief = records[key]["brief"]
        assert brief["answer"] == answer and not any(brief["permissions"].values())
        assert (brief["support"]["supported"], brief["support"]["total"]) == (n, total)
        assert all(brief[field] == value for field, value in receipt["scenarios"][key].items() if field != "checks")
        assert receipt["scenarios"][key]["checks"] == [
            {"id": row["id"], "state": row["state"]} for row in brief["evidence"]]
        if key in ("refused", "written"):
            assert records[key]["packet"]["steps"][:-1] == records["tested"]["packet"]["steps"]
    assert records["tested"]["packet"]["steps"][:-2] == records["base"]["packet"]["steps"]
    checks = {k: {e["id"]: e["state"] for e in records[k]["brief"]["evidence"]} for k in expected}
    assert all(row["pack"] == "yes" for row in checks.values())
    assert [checks[k]["consent"] for k in ("tested","refused","written")] == ["unknown","no","yes"]
    captures = receipt["captures"]
    assert len(captures) == 16
    assert {(x["branch"], x["width"], x["lang"]) for x in captures} == {
        (k, w, lang) for k in expected for w in (390,1100) for lang in ("en","zh-Hant")}
    for cap in captures:
        assert sha256((ROOT / "captures" / cap["image"]).read_bytes()).hexdigest() == cap["sha256"]
    print("One Change · edit, sources, four native assessments, sixteen captures, score and captions agree")


if __name__ == "__main__":
    check()
