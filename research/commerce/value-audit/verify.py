"""Check the captured audit first, then re-evaluate from this checkout."""
from pathlib import Path
import hashlib
import subprocess
import sys

HOME = Path(__file__).resolve().parent
manifest = (HOME/"FILES.sha256").read_bytes()
if hashlib.sha256(manifest).hexdigest() != "4349f90212d3fce47f1b13871816e1873fc4fd9e68f563c9e63c288b42f6043e":
    raise SystemExit("Unexpected value-audit manifest")
for line in manifest.decode().splitlines():
    digest, name = line.split("  ")
    if hashlib.sha256((HOME/name).read_bytes()).hexdigest() != digest:
        raise SystemExit("Changed historical file " + name)
current = subprocess.check_output([sys.executable,"-B",HOME/"audit.py","--root",HOME.parents[2]])
if current != (HOME/"result.json").read_bytes():
    raise SystemExit("New results differ from the retained financial pressure test")
print("Replay agrees byte for byte on the 176 paired views and conditional sensitivities.")
