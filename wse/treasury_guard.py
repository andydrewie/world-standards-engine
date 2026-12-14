"""Send only three typed flags to Lean. No handoff can authorize an action."""

import subprocess

from .records import ROOT, digest
from .service import EngineUnavailable, _binary_digest

BIN = ROOT / ".lake/build/bin/wse-treasury"
LOCK = ROOT / "research/treasury/guard-targets.sha256"
_REPLIES = {
    (name + "\n").encode("ascii"): name
    for name in ("reassess", "hold-proposal", "seek-evidence", "human-review")
}


def decide(historical: bool, blocked: bool, incomplete: bool) -> str:
    flags = (historical, blocked, incomplete)
    if any(type(flag) is not bool for flag in flags):
        raise ValueError("Treasury routing requires three booleans.")
    try:
        result = subprocess.run(
            [str(BIN), *(str(flag).lower() for flag in flags)],
            stdin=subprocess.DEVNULL, capture_output=True, timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        raise EngineUnavailable("Cannot run the Lean treasury guard.") from None
    if result.returncode or result.stderr or result.stdout not in _REPLIES:
        raise EngineUnavailable("Invalid Lean treasury guard response.")
    return _REPLIES[result.stdout]


def provenance() -> dict[str, str]:
    """Identify the installed executable and target lock for a replay receipt."""
    try:
        st = BIN.stat()
        binary = _binary_digest(BIN, (st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns))
        lock = digest(LOCK.read_bytes())
    except OSError:
        raise EngineUnavailable("Cannot identify the Lean treasury guard.") from None
    return {"ruleSemantics": "treasury-handoff/1", "targetLockSha256": lock, "binarySha256": binary}
