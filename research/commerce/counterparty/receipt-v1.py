"""Historical probe. Run against f511c5df and retain this script in a separate directory."""
from hashlib import sha256
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import json
import runpy
import sys

from wse.commerce import engine, examples, kernel, wire

HERE = Path(__file__).resolve().parent
digest = lambda data: sha256(data).hexdigest()
out = {
    "version": "agency-probe/1",
    "evaluatorCommit": "f511c5df269790b799ac92b05b4ad8c5ac8f52f8",
    "probe": digest((HERE / "probe-v1.py").read_bytes()),
    "authorFixtures": digest(Path(examples.__file__).read_bytes()),
    "implementation": engine.source_manifest(),
    "leanExecutable": digest(kernel.EXE.read_bytes()),
    "calls": [],
}
evaluate = engine.evaluate


def witnessed(request):
    result = evaluate(request)
    out["calls"].append({
        "requestSha256": result["requestSha256"],
        "resultDigest": result["digest"],
        "handoff": result["handoff"], "blocking": result["blocking"], "open": result["open"],
        "permissions": result["permissions"],
        "selected": {a["id"]: [a["state"], a["reason"], a["refs"], a["excluded"]]
                     for a in result["checks"] if a["id"] in {"account", "ownership", "collection"}},
    })
    return result


engine.evaluate = witnessed
try:
    stream = StringIO()
    with redirect_stdout(stream):
        runpy.run_path(str(HERE / "probe-v1.py"))
    out["stdoutSha256"] = digest(stream.getvalue().encode())
    out["stdoutMatched"] = stream.getvalue() == (HERE / "first.txt").read_text()
finally:
    engine.evaluate = evaluate

print(json.dumps(out, sort_keys=True, indent=2))
