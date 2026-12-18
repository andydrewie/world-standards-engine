"""Locate the reviewed project without embedding deployment paths."""
import os,sys
from pathlib import Path
sys.dont_write_bytecode=True
BASE=Path(__file__).resolve().parent
def project():
    supplied=os.environ.get('WSE_REVIEW_ROOT')
    candidates=[Path(supplied)] if supplied else [*BASE.parents,Path.cwd(),*Path.cwd().parents]
    for p in candidates:
        if (p/'wse/commerce/regulation.py').is_file() and (p/'research/commerce/regimes/sources.json').is_file():
            return p.resolve()
    raise RuntimeError('Run from the reviewed project or set WSE_REVIEW_ROOT to its root.')
ROOT=project()
