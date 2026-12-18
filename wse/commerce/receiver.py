"""Optional, offline, synthetic admission of one repaired notice receipt.

Trusted local controls supply the exercise, grant, clock, key pins and store.
Only signed envelopes cross the simulated boundary. No secrets go to disk.
A recorded delivery never supplies business authority, acknowledgement or truth.
"""
from __future__ import annotations

from contextlib import closing, contextmanager
from dataclasses import asdict, dataclass
import os
from pathlib import Path
import re
import secrets
import sqlite3
from tempfile import TemporaryDirectory

from . import notice, wire

try:
    from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
except ImportError:
    Ed25519PrivateKey = Ed25519PublicKey = None

PROFILE = "distribution-admission/1"
ROLES = ("issuer", "audience", "register")
PERMISSIONS = ("approve", "authorize", "execute", "publish")
LIMITS = (
    ("Local Ed25519 exercise with temporary keys. Independent custody and accurate clocks are assumed.",
     "本機 Ed25519 實驗使用暫時金鑰。假設各方分別保管金鑰且時鐘正確。"),
    ("Admission covers one receipt. It proves no identity, conduct, truth, clearance or authority.",
     "僅接納一次收件紀錄。無法據此證明身分、行為、事實、放行或權限。"),
    ("Replay protection depends on one intact local database. Restoring a copy can repeat an admission.",
     "防止重複使用須仰賴同一份完整的本機資料庫。還原舊副本可能造成重複接納。"),
    ("An unseen withdrawal cannot take effect here. A signature cannot recall a copy.",
     "本機無從執行未收到的撤回通知。簽章也無法收回副本。"),
)


def _hex(value, size):
    return type(value) is str and bool(re.fullmatch(r"[a-f0-9]{" + str(size * 2) + "}", value))


def _pins(pins):
    return (type(pins) is tuple and len(pins) == len(ROLES) and
            all(_hex(k, 32) for k in pins) and len(set(pins)) == len(ROLES))


@dataclass(frozen=True)
class Grant:
    """Explicit, trusted local disclosure and inspection decision for one synthetic receipt."""
    request: str
    revision: int
    issuer: str
    audience: str
    purpose: str
    start: str
    through: str
    release: bool = False
    inspect: bool = False
    transfer_reviewed: bool = False
    history_reviewed: bool = False

    def covers(self, on):
        try:
            return (wire.token(self.request, "request") == self.request and
                    type(self.revision) is int and 0 < self.revision <= wire.MAX_INTEGER and
                    (self.issuer, self.audience, self.purpose) == (notice.SENDER, notice.RECIPIENT, notice.PURPOSE)
                    and notice.FIRST <= wire.day(self.start) <= wire.day(on) <= wire.day(self.through) <= notice.DEADLINE
                    and all(v is True for v in (self.release, self.inspect, self.transfer_reviewed, self.history_reviewed)))
        except ValueError:
            return False


@dataclass(frozen=True)
class Invitation:
    """The verifier retains this locally. Never reconstruct it from an untrusted envelope."""
    name: str
    grant: Grant
    issued: str
    nonce: str

    def valid(self):
        return (type(self.name) is str and self.name in notice.CASES and type(self.grant) is Grant and
                self.grant.covers(self.issued) and _hex(self.nonce, 16))

    def public(self):
        g = self.grant
        return dict(request=g.request, revision=g.revision, issuer=g.issuer, audience=g.audience,
                    purpose=g.purpose, issued=self.issued, through=g.through, nonce=self.nonce)


def _current(invitation, on):
    """Re-evaluate the repaired local register, including actual access and any change of notice."""
    if (type(invitation) is not Invitation or not invitation.valid() or
            not invitation.grant.covers(on) or on < invitation.issued):
        return None
    result = notice.demo(invitation.name, on, "distributor")
    stages = {r["id"]: r["state"] for r in result["agreementSteps"]}
    if any(stages[k] != "supported" for k in ("request", "dispatch", "grant", "delivery")):
        return None
    g = invitation.grant
    record = result["receipt"]
    if (record and record["request"] == g.request and record["issuer"] == g.issuer and
            record["recipient"] == g.audience and record["purpose"] == g.purpose and
            record["received"] <= invitation.issued and result["merchant"]["proposal"]["revision"] == g.revision):
        return record
    return None


def _canonical_packet(data):
    if type(data) is not bytes or len(data) > 4096:
        return None
    try:
        value = wire.decode(data)
        wire.exact(value, ("body", "signatures"), "signed packet")
        return value if wire.canonical(value) == data else None
    except ValueError:
        return None


def _valid_signatures(pins, packet, roles):
    checks = dict.fromkeys(roles, False)
    if not packet or Ed25519PublicKey is None or not _pins(pins):
        return checks
    signatures = packet["signatures"]
    if type(signatures) is not dict or signatures.keys() != set(roles):
        return checks
    message = wire.canonical(packet["body"])
    for role in roles:
        if _hex(signatures[role], 64):
            try:
                key = Ed25519PublicKey.from_public_bytes(bytes.fromhex(pins[ROLES.index(role)]))
                key.verify(bytes.fromhex(signatures[role]), message)
                checks[role] = True
            except (ValueError, InvalidSignature, UnsupportedAlgorithm):
                pass
    return checks


def _body(invitation, receipt):
    return dict(profile=PROFILE, kind="presentation", ticket=invitation.public(), receipt=receipt)


def _withdrawal(invitation, on):
    return dict(profile=PROFILE, kind="withdrawal", ticket=invitation.public(), on=on)


class Signers:
    """Three independent fixture keys in one process. They are never serialized."""

    def __init__(self):
        if Ed25519PrivateKey is None:
            raise RuntimeError("Ed25519 unavailable")
        try:
            self._keys = {r: Ed25519PrivateKey.generate() for r in ROLES}
            self.pins = tuple(self._keys[r].public_key().public_bytes_raw().hex() for r in ROLES)
        except (UnsupportedAlgorithm, AttributeError) as exc:
            raise RuntimeError("Ed25519 unavailable") from exc
        wire.need(_pins(self.pins), "distinct role keys required")

    def _sign(self, body, roles):
        data = wire.canonical(body)
        signatures = {r: self._keys[r].sign(data).hex() for r in roles}
        return wire.canonical(dict(body=body, signatures=signatures))

    def present(self, invitation, on):
        # The exercise signs only on the verified issue day. Later admission
        # still requires a matching, live grant and register record.
        receipt = _current(invitation, on)
        if receipt and on == invitation.issued:
            return self._sign(_body(invitation, receipt), ROLES)
        return None

    def withdraw(self, invitation, on):
        if (type(invitation) is Invitation and invitation.valid()
                and invitation.issued <= wire.day(on) <= notice.DEADLINE):
            return self._sign(_withdrawal(invitation, on), ("register",))
        return None


@dataclass(frozen=True)
class Anchor:
    """Public role pins and installation label held apart from the file and the presenter."""
    pins: tuple[str, str, str]
    installation: str


def _open(path):
    # No create-on-read. A missing record of prior attempts cannot mean unused.
    return sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, isolation_level=None, timeout=5)


def _report(signatures=None, current=False, fresh=False):
    signatures = signatures or dict.fromkeys(ROLES, False)
    accepted = bool(current and fresh and all(signatures.values()))
    return dict(signatures=signatures, matchesCurrentRecord=current, unspentAndActive=fresh,
                admittedOnce=accepted, currentForReview=accepted, identityEstablished=False,
                factualTruthEstablished=False, acknowledgementEstablished=False, closureEstablished=False,
                executionAuthorized=False, permissions=dict.fromkeys(PERMISSIONS, False))


class Receiver:
    """One trusted, non-forked SQLite file for all attempts at this receiving desk."""

    def __init__(self, path, anchor):
        wire.need(type(anchor) is Anchor and _pins(anchor.pins) and _hex(anchor.installation, 16),
                  "invalid receiver anchor")
        self.path = Path(path).absolute()
        self.anchor = anchor

    @classmethod
    def create(cls, path, pins):
        """Explicit installation in a trusted directory. Never silently recreate a lost file."""
        wire.need(Ed25519PublicKey is not None, "Ed25519 unavailable")
        receiver = cls(path, Anchor(pins, secrets.token_hex(16)))
        os.close(os.open(receiver.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
        with closing(_open(receiver.path)) as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE local (anchor TEXT PRIMARY KEY, highwater TEXT NOT NULL)")
            db.execute("INSERT INTO local VALUES (?, ?)", (receiver._stamp(), notice.FIRST))
            db.execute("CREATE TABLE claims (request TEXT PRIMARY KEY, ticket TEXT UNIQUE NOT NULL, "
                       "outcome TEXT, withdrawal TEXT)")
            db.commit()
        return receiver

    def _stamp(self):
        return wire.sha([PROFILE, self.anchor.installation, self.anchor.pins])

    @contextmanager
    def _locked(self, on):
        # Read current state, check clock, consume the challenge or record a
        # withdrawal, and commit under one write lock. Return only after commit.
        wire.need(notice.FIRST <= wire.day(on) <= notice.DEADLINE, "outside receiver period")
        with closing(_open(self.path)) as db:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT highwater FROM local WHERE anchor = ?", (self._stamp(),)).fetchone()
            wire.need(row and wire.day(row[0]) <= on, "wrong installation or stale receiving day")
            db.execute("UPDATE local SET highwater = ?", (on,))
            yield db
            db.commit()

    def invite(self, name, grant, on):
        invitation = Invitation(name, grant, on, secrets.token_hex(16))
        current = _current(invitation, on)
        try:
            with self._locked(on) as db:
                # Observing a later day must advance the clock even when access
                # has ended or a duplicate invitation is refused.
                if not current:
                    return None
                row = db.execute("INSERT OR IGNORE INTO claims (request, ticket) VALUES (?, ?)",
                                 (wire.sha(grant.request), wire.sha(asdict(invitation))))
            return invitation if row.rowcount == 1 else None
        except (sqlite3.Error, ValueError):
            return None

    def admit(self, invitation, raw, on):
        """Only raw is untrusted. Invalid presentations consume the expected ticket too."""
        if type(invitation) is not Invitation or not invitation.valid():
            return _report()
        packet = _canonical_packet(raw)
        checks = _valid_signatures(self.anchor.pins, packet, ROLES)
        receipt = _current(invitation, on)
        current = bool(receipt and packet and
                       wire.canonical(packet["body"]) == wire.canonical(_body(invitation, receipt)))
        accepted = current and all(checks.values())
        try:
            with self._locked(on) as db:
                updated = db.execute("UPDATE claims SET outcome = ? WHERE ticket = ? "
                                     "AND outcome IS NULL AND withdrawal IS NULL",
                                     ("admitted" if accepted else "refused", wire.sha(asdict(invitation))))
                fresh = updated.rowcount == 1
        except (sqlite3.Error, ValueError):
            fresh = False
        return _report(checks, current, fresh)

    def revoke(self, invitation, raw, on):
        """Accept only a current, separately typed withdrawal signed by the register role.

        A later withdrawal can be recorded after admission. It cannot undo past disclosure.
        """
        if type(invitation) is not Invitation or not invitation.valid():
            return False
        packet = _canonical_packet(raw)
        if not _valid_signatures(self.anchor.pins, packet, ("register",))["register"]:
            return False
        try:
            body = packet["body"]
            signed = wire.day(body.get("on")) if type(body) is dict else None
            if (not signed or not invitation.issued <= signed <= wire.day(on) or
                    wire.canonical(body) != wire.canonical(_withdrawal(invitation, signed))):
                return False
            with self._locked(on) as db:
                updated = db.execute("UPDATE claims SET withdrawal = ? WHERE ticket = ? AND withdrawal IS NULL",
                                     (on, wire.sha(asdict(invitation))))
                recorded = updated.rowcount == 1
            return recorded
        except (sqlite3.Error, ValueError):
            return False


def _fixture_grant(review, through=notice.DEADLINE):
    """The exercise assumes a separate affirmative internal decision for this exact recipient."""
    return Grant(request=review["key"], revision=review["merchant"]["proposal"]["revision"],
                 issuer=notice.SENDER, audience=notice.RECIPIENT, purpose=notice.PURPOSE,
                 start=review["asOf"], through=through, release=True, inspect=True,
                 transfer_reviewed=True, history_reviewed=True)


def demo(name="complete", on=notice.DEADLINE):
    """Return deterministic outcomes. Random keys, nonces and signatures never enter this summary."""
    review = notice.demo(name, on, "distributor")
    result = dict(version=PROFILE, synthetic=True, asOf=on, receipt=None, status="withheld",
                  admission=_report(), replay=_report(), revoked=_report(), withdrawalRecorded=False,
                  merchantHandoff=review["merchant"]["handoff"], agreementHandoff=review["handoff"],
                  permissions=dict.fromkeys(PERMISSIONS, False),
                  limits=[e for e, _ in LIMITS], limitsZh=[z for _, z in LIMITS])
    try:
        signers = Signers()
    except RuntimeError:
        result["status"] = "unavailable"
    else:
        with TemporaryDirectory() as temp:
            path = Path(temp) / "admission.sqlite"
            desk = Receiver.create(path, signers.pins)
            grant = _fixture_grant(review)
            invitation = desk.invite(name, grant, on)
            if invitation:
                packet = signers.present(invitation, on)
                first = desk.admit(invitation, packet, on)
                second = Receiver(path, desk.anchor).admit(invitation, packet, on)
                # Separate counterfactual installation, with its own challenge.
                other = Receiver.create(Path(temp) / "withdrawal.sqlite", signers.pins)
                attempt = other.invite(name, grant, on)
                prepared = signers.present(attempt, on)
                recorded = other.revoke(attempt, signers.withdraw(attempt, on), on)
                revoked = other.admit(attempt, prepared, on)
                wire.need(first["admittedOnce"] and not second["admittedOnce"] and recorded and
                          not revoked["admittedOnce"], "receiver self-check failed")
                result.update(status="admitted-once", receipt=review["receipt"], admission=first,
                              replay=second, revoked=revoked, withdrawalRecorded=recorded)
    result["digest"] = wire.sha(result)
    return wire.clean(result)
