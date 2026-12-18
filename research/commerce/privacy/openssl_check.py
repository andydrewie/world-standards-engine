"""Separate local receiver for synthetic signatures, using OpenSSL's CLI.

The public-key bytes and the expected request are pinned before issuance. This
reader builds the signing input separately and sends no data off this machine.
"""
import base64
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess

from wse.commerce.privacy import Grant, ReleaseDesk, case_token


def verify(pins, request, packet):
    result = {}
    # Ed25519 SubjectPublicKeyInfo DER prefix (RFC 8410 §10.1). Only public keys
    # and synthetic messages touch the temporary directory, never private keys.
    prefix = bytes.fromhex("302a300506032b6570032100")
    preceding = {}
    with TemporaryDirectory() as work:
        dest = Path(work)
        for role in ("issuer", "holder", "register"):
            pub = prefix + bytes.fromhex(pins[role])
            pem = b"-----BEGIN PUBLIC KEY-----\n" + base64.b64encode(pub) + b"\n-----END PUBLIC KEY-----\n"
            (dest / "public.pem").write_bytes(pem)
            message = ["commerce-custody/1", role, request["audience"], request["purpose"],
                       request["on"], request["nonce"], packet["statement"], dict(preceding)]
            (dest / "message").write_text(json.dumps(message, separators=(",", ":"), sort_keys=True),
                                          encoding="ascii")
            (dest / "proof").write_bytes(bytes.fromhex(packet["proof"][role]))
            run = subprocess.run(
                ["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", "public.pem",
                 "-rawin", "-in", "message", "-sigfile", "proof"],
                cwd=work, capture_output=True, check=False, timeout=10,
            )
            result[role] = run.returncode == 0
            preceding[role] = packet["proof"][role]
    return result


def check():
    day = "2026-12-17"
    grant = Grant("buyer", "review", "2026-12-18", inspect=True, disclose=True,
                  transfer_reviewed=True, history_reviewed=True)
    desk = ReleaseDesk(case_token(), day, "conflict", grant, "2026-12-19")
    pins = desk.pins
    q = desk.challenge("buyer", "review", day)
    expected = dict(audience="buyer", purpose="review", on=day, nonce=q.nonce)
    packet = desk.issue(q, day)
    if "proof" not in packet:
        raise RuntimeError("No signed synthetic packet. Check the optional signature provider.")
    altered = dict(packet, statement=dict(packet["statement"], condition="supported"))
    observations = dict(
        asIssued=verify(pins, expected, packet),
        wrongAudience=verify(pins, dict(expected, audience="assessor"), packet),
        wrongCondition=verify(pins, expected, altered),
    )
    for key, checks in observations.items():
        if len(checks) != 3 or any(result != (key == "asIssued") for result in checks.values()):
            raise ValueError("Cross-reader disagreement", observations)
    return observations


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
