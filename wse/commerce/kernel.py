"""Execute the local Lean decision primitives. An unavailable kernel has no permissive fallback."""
from __future__ import annotations

from datetime import date
from hashlib import file_digest, sha256
from pathlib import Path
import subprocess

from .wire import STATES, need

ROOT = Path(__file__).resolve().parents[2]
EXE = ROOT / ".lake/build/bin/wse-commerce"
LOCK = ROOT / "research/commerce/record/kernel.sha256"
PIN = "6296082a8e6a5eda04d53057de6316da4d49bccd36b29bc1eddb9dda0849567d"
CODES = {"supported": "y", "open": "u", "block": "b", "conflict": "x", "outside": "o"}
ROUTES = ("hold-proposal", "seek-evidence", "reassess", "human-review")
WINDOWS = ("current", "withdrawn", "later", "not-effective", "expired")


class KernelUnavailable(RuntimeError):
    pass


def attested_sources():
    try:
        lock = LOCK.read_bytes()
        if sha256(lock).hexdigest() != PIN:
            raise KernelUnavailable("commerce source lock changed")
        for row in lock.decode("ascii").splitlines():
            digest, path = row.split(maxsplit=1)
            with (ROOT / path).open("rb") as fp:
                if file_digest(fp, "sha256").hexdigest() != digest:
                    raise KernelUnavailable("changed commerce kernel sources")
    except OSError as exc:
        raise KernelUnavailable("incomplete kernel source package") from exc


def _number(value):
    return "-" if value is None else str(int(value))


def _date(value):
    return "-" if value is None else str(date.fromisoformat(value).toordinal())


def _exec(rows, allowed):
    if not rows:
        return []
    attested_sources()
    try:
        proc = subprocess.run([str(EXE), *rows], timeout=10, capture_output=True, check=True, cwd=ROOT)
        received = proc.stdout.decode("ascii").splitlines()
    except (OSError, UnicodeError, subprocess.SubprocessError) as exc:
        raise KernelUnavailable("Build the local kernel with lake build wse-commerce") from exc
    if proc.stderr or len(received) != len(rows) or any(v not in allowed for v in received):
        raise KernelUnavailable("unexpected commerce kernel output")
    return received


def currency(records, effective, known):
    prefix = ["w", _date(effective), _date(known)]
    return _exec([".".join(prefix + [_date(row[f]) for f in
                                     ("validFrom", "validThrough", "recordedOn", "withdrawnOn")])
                  for row in records], WINDOWS)


def reconcile(flags):
    return _exec(["v." + ".".join(map(_number, row)) for row in flags],
                 ("supported", "open", "conflict", "block"))


def reserve(cash, cost, floor, amount, complete):
    return _exec(["m." + ".".join(map(_number, (cash, cost, floor, amount, complete)))],
                 ("supported", "open", "block"))[0]


def directives(required, forbidden):
    return _exec([f"d.{int(required)}.{int(forbidden)}"], ("supported", "block", "conflict"))[0]


def unchanged(comparisons):
    rows = [".".join(["b", _number(scope), _number(basis), _number(valid), CODES[old], CODES[new]])
            for scope, basis, valid, old, new in comparisons]
    return [value == "1" for value in _exec(rows, ("0", "1"))]


def route(checks, retrospective, *, gain=0, previous=None):
    need(checks and all(c["state"] in STATES for c in checks), "missing evaluable status")
    need(type(gain) is int and gain >= 0 and (previous is None or previous in ROUTES), "bad prior")
    codes = "".join(CODES[c["state"]] for c in checks)
    response = _exec([f"r.{int(retrospective)}.{gain}.{previous or '-'}.{codes}"],
                     [r + "/0000" for r in ROUTES])[0]
    handoff, flags = response.split("/")
    return handoff, dict(zip(("approve", "authorize", "execute", "publish"),
                             [f == "1" for f in flags], strict=True))
