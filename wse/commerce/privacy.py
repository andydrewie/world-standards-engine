"""Offline custody-condition exercise. No network, real identities or authority.

Only the three values in a statement are business content for the recipient.
A separate proof uses independently generated demonstration keys. Never expose the
local report, key management state, full evaluation or experimental ledger.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
import json
import re
import secrets

from . import wire

try:
    from cryptography.exceptions import InvalidSignature, UnsupportedAlgorithm
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
except ImportError:  # The main evaluator has no dependency on this optional exercise.
    Ed25519PrivateKey = None


PROFILE = "commerce-custody/1"
QUANTITY = "commerce-quantity/1"
CONDITIONS = wire.STATES
ROLES = ("issuer", "holder", "register")
ROUTES = (("buyer", "review"), ("assessor", "inspect"))
QUANTITY_ROUTES = (("buyer", "capacity"), ("lender", "capacity"))
PERMISSIONS = ("approve", "authorize", "execute", "publish")
LIMITS = (
    "Synthetic keys in one process. No real identity, current legal standing or factual truth established.",
    "An issued answer can be copied. No confidentiality, unlinkability or protection after restart.",
    "A condition finding cannot authorize a commitment, onward disclosure or execution.",
)


def _day(value):
    return date.fromisoformat(wire.day(value))


def _hex(value, length=32):
    return type(value) is str and len(value) == length and bool(re.fullmatch("[0-9a-f]+", value))


def case_token():
    """Mint an opaque reference locally. Never hash a guessable internal identifier."""
    return secrets.token_hex(16)


def _shape(value, names):
    return type(value) is dict and set(value) == set(names)


def _statement(token, day, state):
    _day(day)
    if not _hex(token) or type(state) is not str or state not in CONDITIONS:
        raise ValueError("invalid condition record")
    return {"caseToken": token, "asOf": day, "condition": state}


@dataclass(frozen=True)
class Grant:
    """A custodian-supplied fixture. True means reviewed and affirmatively supported.

    These are out-of-band operator inputs, never fields accepted from the requester.
    """

    audience: str
    purpose: str
    expires: str  # Exclusive, civil day.
    inspect: bool = False
    disclose: bool = False
    transfer_reviewed: bool = False
    history_reviewed: bool = False

    def covers(self, audience, purpose, day):
        return ((audience, purpose) == (self.audience, self.purpose)
                and (audience, purpose) in ROUTES + QUANTITY_ROUTES and day < _day(self.expires)
                and all(value is True for value in (
                    self.inspect, self.disclose, self.transfer_reviewed, self.history_reviewed)))


@dataclass(frozen=True)
class Request:
    """The verifier keeps this exact challenge separately. It is never chosen by the presenter."""

    audience: str
    purpose: str
    on: str
    nonce: str
    threshold: int | None = None
    adjustment: int | None = None

    def valid(self):
        if type(self.audience) is not str or type(self.purpose) is not str or not _hex(self.nonce):
            return False
        route = self.audience, self.purpose
        if route in ROUTES:
            return self.threshold is None and self.adjustment is None
        return (route in QUANTITY_ROUTES and type(self.threshold) is int and 10 <= self.threshold <= 18
                and type(self.adjustment) is int and abs(self.adjustment) <= 2)


def _message(role, request, statement, proof):
    # Restrict the alphabet and sign the whole typed context. Later signatures
    # bind the preceding ones. Neither private fields nor their digests enter.
    previous = {key: proof[key] for key in ROLES[:ROLES.index(role)]}
    scope = PROFILE if request.threshold is None else [QUANTITY, request.threshold, request.adjustment]
    return wire.canonical([scope, role, request.audience, request.purpose, request.on,
                           request.nonce, statement, previous])


def check_signatures(pins, request, statement, proof):
    """Offline proof checks only. The pins, request and expected subject come from the verifier."""
    invalid = dict.fromkeys(ROLES, False)
    if (Ed25519PrivateKey is None or type(request) is not Request or not request.valid()
            or not _shape(statement, ("caseToken", "asOf", "condition"))
            or not _shape(proof, ROLES) or not _shape(pins, ROLES)
            or not all(_hex(sig, 128) for sig in proof.values())
            or not all(_hex(pin, 64) for pin in pins.values()) or len(set(pins.values())) != 3):
        return invalid
    try:
        _statement(statement["caseToken"], statement["asOf"], statement["condition"])
        if (_day(statement["asOf"]) > _day(request.on)
                or (request.threshold is not None and statement["condition"] not in ("supported", "block"))):
            return invalid
        checks = {}
        for role in ROLES:
            key = Ed25519PublicKey.from_public_bytes(bytes.fromhex(pins[role]))
            try:
                key.verify(bytes.fromhex(proof[role]), _message(role, request, statement, proof))
                checks[role] = True
            except InvalidSignature:
                checks[role] = False
        return checks
    except (ValueError, UnsupportedAlgorithm):
        return invalid


class ReleaseDesk:
    """One synthetic file, a trusted local reader, serial calls and no persistent storage.

    Generate issuer, holder and current-register keys separately for the exercise.
    The grant, public pins, active file and monotonic local day must stay with the
    trusted operator. A real deployment would require independent custody.
    """

    def __init__(self, token, as_of, condition, grant, retain_until, *, _quantity=None):
        self._record = _statement(token, as_of, condition)
        self._day = _day(as_of)
        self._retire = _day(retain_until)
        self._quantity = _quantity
        self._grants = grant if type(grant) is tuple else (grant,)
        routes = ROUTES if _quantity is None else QUANTITY_ROUTES
        if not self._grants or len(self._grants) > len(routes):
            raise ValueError("invalid grant count")
        seen = set()
        for g in self._grants:
            if (type(g) is not Grant or (g.audience, g.purpose) not in routes
                    or not self._day < _day(g.expires) <= self._retire or g.audience in seen):
                raise ValueError("invalid grant scope or interval")
            seen.add(g.audience)
        self._state = "active"
        self._events = []
        self._contacts = set()
        self._challenges = {}
        self._pins = {}
        self._keys = {}
        if Ed25519PrivateKey is not None:
            try:
                keys = {role: Ed25519PrivateKey.generate() for role in ROLES}
                pins = {r: key.public_key().public_bytes_raw().hex() for r, key in keys.items()}
                if len(set(pins.values())) == len(ROLES):
                    self._keys, self._pins = keys, pins
            except (UnsupportedAlgorithm, AttributeError):
                pass
        self._log("file-opened", record=dict(self._record))

    @classmethod
    def quantity_file(cls, token, as_of, initial, prior, grants, retain_until, *, history_complete=False):
        """A separate question profile. All recipients share one persistent-in-session inference test."""
        ledger = QueryLedger(initial, prior, history_complete=history_complete)
        return cls(token, as_of, "open", grants, retain_until, _quantity=ledger)

    @property
    def pins(self):
        return dict(self._pins)

    def _log(self, event, **details):
        self._events.append(dict(on=self._day.isoformat(), event=event, **details))

    def _advance(self, on):
        try:
            day = _day(on)
        except ValueError:
            return False
        if day < self._day or self._state == "retired":
            return False
        if day > self._day:
            self._challenges.clear()
        self._day = day
        if day >= self._retire:
            self._state = "retired"
            self._record = self._quantity = None
            self._grants = ()
            self._keys.clear()
            self._pins.clear()
            self._contacts.clear()
            self._events.clear()
            self._log("local-session-closed")
            return False
        return True

    def _ready(self, request):
        return (self._state == "active" and bool(self._keys) and request.valid()
                and any(g.covers(request.audience, request.purpose, self._day) for g in self._grants))

    def challenge(self, audience, purpose, on, *, threshold=None):
        """A random question is issued even to an unapproved audience. It grants no access."""
        adjustment = self._quantity.adjustment if self._quantity is not None else None
        request = Request(audience, purpose, on, secrets.token_hex(16), threshold, adjustment)
        if self._advance(on) and request.valid():
            self._challenges[request.nonce] = ("waiting", request, None)
        return request

    def _consume(self, request, on, stage):
        if not self._advance(on) or type(request) is not Request or not request.valid():
            return None
        ticket = self._challenges.pop(request.nonce, None)
        if on == request.on and ticket and ticket[:2] == (stage, request) and self._ready(request):
            return ticket
        return None

    def issue(self, request, on):
        """Return the fixed recipient projection plus a detached proof, or the same denial."""
        if self._consume(request, on, "waiting"):
            record = dict(self._record)
            if self._quantity is not None:
                answer = self._quantity.ask(request.audience, request.threshold)
                self._log("joint-history-check", audience=request.audience,
                          threshold=request.threshold, adjustment=request.adjustment,
                          answer=answer, remaining=self._quantity.remaining)
                if answer is None:
                    return {"withheld": True}
                record["condition"] = "supported" if answer else "block"
            proof = {}
            for role in ROLES:
                message = _message(role, request, record, proof)
                proof[role] = self._keys[role].sign(message).hex()
            if all(check_signatures(self._pins, request, record, proof).values()):
                self._challenges[request.nonce] = ("issued", request, record["condition"])
                self._contacts.add(request.audience)
                self._log("issued", audience=request.audience, purpose=request.purpose)
                return {"statement": record, "proof": proof}
        if self._state != "retired":
            self._log("withheld")
        return {"withheld": True}

    def verify(self, request, packet, on):
        """A trusted verifier consumes the challenge once, including on an invalid presentation."""
        ticket = self._consume(request, on, "issued")
        if type(packet) is bytes:
            try:
                packet = wire.decode(packet) if len(packet) <= 4096 else None
            except ValueError:
                packet = None
        statement, proof = (packet["statement"], packet["proof"]) if _shape(
            packet, ("statement", "proof")) else (None, None)
        checks = check_signatures(self._pins, request, statement, proof)
        current = bool(ticket and all(checks.values())
                       and statement == {**self._record, "condition": ticket[2]})
        if self._state != "retired":
            self._log("review-only" if current else "unusable")
        return dict(signatures=checks, freshAndPermitted=bool(ticket), currentForReview=current,
                    identityEstablished=False, factualTruthEstablished=False,
                    complianceEstablished=False, executionAuthorized=False,
                    permissions=dict.fromkeys(PERMISSIONS, False))

    def dispute(self, on):
        """Hold on challenge. Existing recipients may require a correction or restriction notice."""
        if not self._advance(on) or self._state != "active":
            return False
        self._state = "disputed"
        self._challenges.clear()
        self._log("investigate-and-assess-notice", reviewRecipients=sorted(self._contacts))
        return True

    def correct(self, as_of, condition, on, *, owner_reviewed=False, history_reviewed=False,
                public_adjustment=None):
        """A separate human review must include the joint inference and notification consequences."""
        if (not self._advance(on) or self._state != "disputed"
                or owner_reviewed is not True or history_reviewed is not True):
            return False
        revised = _statement(self._record["caseToken"], as_of, condition)
        if _day(as_of) > self._day:
            return False
        if self._quantity is not None:
            if condition != "open" or type(public_adjustment) is not int or abs(public_adjustment) > 2:
                return False
            self._quantity.correct(public_adjustment)
            self._log("public-adjustment-from-initial", adjustment=public_adjustment)
        elif public_adjustment is not None:
            return False
        self._challenges.clear()
        self._record = revised
        self._state = "active"
        self._log("corrected", record=dict(revised), reviewRecipients=sorted(self._contacts))
        return True

    def revoke(self, on):
        if not self._advance(on) or self._state not in ("active", "disputed"):
            return False
        self._state = "revoked"
        self._challenges.clear()
        self._log("revoked", reviewRecipients=sorted(self._contacts))
        return True

    def retire(self, on):
        """Check the retention clock explicitly. No background worker or physical wipe is implied."""
        self._advance(on)
        return self._state == "retired"

    def internal_history(self, on):
        """Private review only. The operator must be authorized to inspect the file."""
        if self._advance(on) or self._state == "retired":
            return json.loads(wire.canonical(self._events))
        return []


def _withhold(reason):
    return {"recipient": {"withheld": True},
            "local": {"profile": PROFILE, "synthetic": True, "limits": list(LIMITS),
                      "status": "withheld", "reasons": [reason],
                      "permissions": dict.fromkeys(PERMISSIONS, False)}}


def disclose(case_token, as_of, condition, *, audience="buyer", purpose="review"):
    """A one-shot fictional local demonstration. Never use a fresh desk to reset a real history."""
    try:
        day = _day(as_of)
        end = (day + timedelta(days=1)).isoformat()
        sample = Grant("buyer", "review", end, inspect=True, disclose=True,
                       transfer_reviewed=True, history_reviewed=True)
        desk = ReleaseDesk(case_token, as_of, condition, sample, end)
        request = desk.challenge(audience, purpose, as_of)
        packet = desk.issue(request, as_of)
        review = desk.verify(request, packet, as_of)
        if review["currentForReview"]:
            return {"recipient": packet["statement"],
                    "local": {"profile": PROFILE, "synthetic": True, "verification": review,
                              "status": "review-only", "reasons": [],
                              "permissions": dict.fromkeys(PERMISSIONS, False),
                              "nonce": request.nonce, "proof": packet["proof"], "pins": desk.pins,
                              "limits": list(LIMITS)}}
    except (ValueError, OverflowError):
        pass
    return _withhold("unavailable-or-not-permitted")


class _Permission:
    """Synthetic one-use, in-memory operator input. Never serialized or sent to a verifier."""
    __slots__ = ("_scope",)

    def __init__(self, packet):
        self._scope = wire.sha(wire.clean(packet))

    def consume(self, packet):
        expected, self._scope = self._scope, None
        if expected is None:
            return None
        data = wire.decode(wire.canonical(wire.clean(packet)))
        return data if expected == wire.sha(data) else None


def synthetic_permission(packet):
    """Simulate affirmative review for one exact fixture, date and buyer role.

    This action assumes the human inspection, disclosure, joint history and
    transfer reviews in the exercise. It cannot override the receipt controls.
    """
    return _Permission(packet)


def _review_file(packet):
    from . import evaluate
    return evaluate(packet)["checks"]


def custody_preview(packet, *, permission=None):
    """Re-evaluate the local fixture. No other condition or aggregate conclusion is disclosed."""
    if type(permission) is not _Permission:
        return _withhold("permission-required")
    try:
        data = permission.consume(packet)
        if data is None:
            return _withhold("permission-mismatch-or-used")
        day = wire.day(data["asOf"])
        if data["actionDate"] != day:
            return _withhold("different-action-day")
        receipts = [r for r in data["evidence"] if r["link"] == "custody"]
        events = data["custody"]["events"] if data["custody"] else []
        if not receipts or not events:
            return _withhold("missing-custody-records")
        if (any(e["access"] != "review" for e in events)
                or any(r["access"] != "review" or r["disclose"] != "buyer" for r in receipts)):
            return _withhold("custody-access-or-disclosure")
        checks = [row for row in _review_file(data) if row["id"] in ("custody", "custody-chain")]
        required = {row["id"]: row for row in checks}
        if (len(checks) != 2 or len(required) != 2
                or any(row["state"] != "supported" for row in checks)):
            return _withhold("custody-unresolved")
        # Trust the evaluator to select active receipts. Check that every
        # cited ID points to an allowed custody record in this same snapshot.
        refs = required["custody"]["refs"]
        authorized = {r["id"]: r["role"] for r in receipts}
        # findings.check serializes a sorted ID set. Chronology belongs to
        # evidence.custody's reconciliation, independently of JSON array order.
        chain = sorted(event["id"] for event in events)
        if (type(refs) is not list or len(refs) != len(set(refs))
                or len(authorized) != len(receipts) or not set(refs) <= authorized.keys()
                or {authorized[k] for k in refs} != {"claimant", "verifier"}
                or len(chain) != len(set(chain)) or required["custody-chain"]["refs"] != chain):
            return _withhold("receipt-scope-mismatch")
        return disclose(case_token(), day, required["custody"]["state"])
    except (TypeError, KeyError, ValueError, OverflowError, RecursionError):
        return _withhold("unusable-record")
    except (ImportError, OSError, RuntimeError):
        return _withhold("evaluator-unavailable")


def custody_demo():
    """Compare the default intake to a separate fictional, explicitly permitted copy."""
    from .examples import example
    original = example("export")
    amended = wire.decode(wire.canonical(original))
    for row in amended["evidence"]:
        if row["link"] == "custody":
            row["disclose"] = "buyer"
    report = {}
    for name, fixture in (("original", original), ("amended", amended)):
        answer = custody_preview(fixture, permission=synthetic_permission(fixture))
        report[name] = dict(status=answer["local"]["status"], reasons=answer["local"]["reasons"],
                            fields=sorted(answer["recipient"]), condition=answer["recipient"].get("condition"))
    if report["original"]["status"] != "withheld" or report["amended"]["condition"] != "supported":
        report["error"] = "integration-check-incomplete"
    return report


class QueryLedger:
    """Synthetic sealed-quantity exercise. Assume the recipients share every answer.

    The public possible set is the intersection of all known prior observations,
    including linked periods. Its members are distinct initial quantities. A
    correction is public and additive for every member. Neither premise is
    justified by a name match, the custody signature or a single disclosure.
    """

    MENU = frozenset(range(10, 18))
    AUDIENCES = ("buyer", "lender")

    def __init__(self, initial, prior, *, history_complete=False):
        if (type(initial) is not int or initial not in self.MENU
                or type(prior) is not frozenset or not prior <= self.MENU
                or any(type(n) is not int for n in prior) or initial not in prior):
            raise ValueError("invalid fictional population")
        self._initial = initial
        self._possible = prior
        self._complete = history_complete is True
        self._delta = 0
        self._events = []

    @property
    def remaining(self):
        """Internal audit count. Never include this result in a recipient answer."""
        return len(self._possible) if self._complete else None

    @property
    def adjustment(self):
        return self._delta

    @property
    def history(self):
        return tuple(self._events)

    def correct(self, adjustment):
        """A known correction to every candidate, leaving old messages fixed."""
        if type(adjustment) is not int or abs(adjustment) > 2:
            raise ValueError("unsupported correction")
        self._delta = adjustment
        self._events.append(("public-change-from-initial", adjustment))

    def ask(self, audience, threshold):
        """True or false for a permitted question, None for every refusal.

        The decision to withhold considers *all* possible answers before looking
        up the hidden value. An impossible branch imposes no minimum.
        """
        if (type(audience) is not str or audience not in self.AUDIENCES
                or type(threshold) is not int or not 10 <= threshold <= 18):
            self._events.append(("unsupported", None))
            return None
        result = None
        if self._complete and len(self._possible) >= 2:
            yes = frozenset(x for x in self._possible if x + self._delta >= threshold)
            no = self._possible - yes
            if len(yes) != 1 and len(no) != 1:
                result = self._initial in yes
                self._possible = yes if result else no
        self._events.append((audience, threshold, result))
        return result


def demonstration():
    """Return reproducible internal checks. Keys, signatures, token and nonce are ephemeral."""
    day, end = "2026-12-17", "2026-12-19"
    grant = Grant("buyer", "review", end, inspect=True, disclose=True,
                  transfer_reviewed=True, history_reviewed=True)
    desk = ReleaseDesk(case_token(), day, "open", grant, end)

    def presentation():
        challenge = desk.challenge("buyer", "review", day)
        return challenge, desk.issue(challenge, day)

    challenge, first = presentation()
    if "proof" not in first:
        return {"profile": PROFILE, "synthetic": True, "error": "signature-provider-unavailable"}
    checks = desk.verify(challenge, first, day)
    replay = desk.verify(challenge, first, day)
    pending, old = presentation()
    desk.dispute(day)
    desk.correct(day, "conflict", day, owner_reviewed=True, history_reviewed=True)
    superseded = desk.verify(pending, old, day)
    question, replacement = presentation()
    desk.revoke(day)
    withdrawn = desk.verify(question, replacement, day)
    history = desk.internal_history(day)
    ledger = QueryLedger(14, QueryLedger.MENU, history_complete=True)
    ledger.ask("buyer", 14)
    ledger.ask("lender", 15)
    ledger.correct(-1)
    ledger.ask("buyer", 14)
    return dict(profile=PROFILE, synthetic=True, payloadFields=sorted(first["statement"]),
                first=checks, replay=replay, superseded=superseded, withdrawn=withdrawn,
                privateEvents=[e["event"] for e in history], retired=desk.retire(end),
                quantityExercise=dict(privateHistory=list(ledger.history), possible=ledger.remaining),
                limits=list(LIMITS))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run local custody privacy demonstrations.")
    parser.add_argument("--custody", action="store_true", help="Re-evaluate synthetic commerce files")
    report = custody_demo() if parser.parse_args().custody else demonstration()
    print(json.dumps(report, indent=2))
    raise SystemExit(int("error" in report))
