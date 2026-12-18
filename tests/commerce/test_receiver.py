"""Synthetic, local-only receiver tests. All private keys are ephemeral."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch
import json
import sqlite3

from research.commerce.receiver.verify import controls
from wse.commerce import notice as n, receiver as r
from wse.commerce.wire import canonical, decode, sha

DAY, NEXT, LATER = "2026-12-07", "2026-12-08", "2026-12-12"


class OptionalReceiver(TestCase):
    def test_no_cryptography_no_receipt_or_public_fallback(self):
        with patch.object(r, "Ed25519PrivateKey", None):
            result = r.demo()
        self.assertEqual(result["status"], "unavailable")
        self.assertIsNone(result["receipt"])
        self.assertFalse(any(result["admission"]["signatures"].values()))
        self.assertFalse(result["admission"]["admittedOnce"])
        self.assertFalse(any(result["permissions"].values()))


@skipUnless(r.Ed25519PrivateKey is not None, "optional cryptography required for signature exercises")
class SignedAdmission(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.signers = r.Signers()
        cls.review = n.demo("complete", DAY, "distributor")
        cls.grant = r._fixture_grant(cls.review)

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.number = 0

    def desk(self):
        self.number += 1
        return r.Receiver.create(self.folder / f"receiver-{self.number}.sqlite", self.signers.pins)

    def ready(self, name="complete", grant=None, day=DAY):
        desk = self.desk()
        invitation = desk.invite(name, grant or self.grant, day)
        self.assertIsNotNone(invitation)
        payload = self.signers.present(invitation, day)
        self.assertIsInstance(payload, bytes)
        return desk, invitation, payload

    def test_controls_two_independent_processes_and_history_loss(self):
        measured = controls()
        self.assertEqual(measured["publicCorrespondence"], dict(copied=True, spent=False, afterHistoryLoss=True))
        self.assertEqual(measured["admission"],
                         dict(simultaneous=[False, True], reopened=False, missingStore=False, priorCopy=True,
                              unsigned=False, retryAfterInvalid=False))

    def test_deterministic_summary_preserves_holds_and_gaps(self):
        standard = r.demo()
        self.assertEqual(standard, r.demo())
        self.assertEqual(standard, r.demo("hidden"))
        self.assertEqual(standard, r.demo("hidden-withdrawal"))
        self.assertEqual(standard["digest"], sha({k: v for k, v in standard.items() if k != "digest"}))
        self.assertIsNone(r.demo("sent")["receipt"])
        self.assertEqual(r.demo("expired")["status"], "withheld")
        for name in ("merchant-hold", "delivered"):
            result = r.demo(name)
            self.assertEqual(result["agreementHandoff"], "hold-proposal")
            self.assertTrue(result["admission"]["admittedOnce"])
            for stage in ("admission", "replay", "revoked"):
                row = result[stage]
                self.assertTrue(all(row["signatures"].values()))
                self.assertFalse(any(row["permissions"].values()))
                for field in ("identityEstablished", "factualTruthEstablished", "closureEstablished",
                              "acknowledgementEstablished", "executionAuthorized"):
                    self.assertFalse(row[field])
            self.assertFalse(result["replay"]["admittedOnce"])
            self.assertFalse(result["revoked"]["admittedOnce"])

    def test_grant_must_be_explicit_and_current_for_this_recipient(self):
        desk = self.desk()
        for flag in ("release", "inspect", "history_reviewed", "transfer_reviewed"):
            for invalid in (False, None, 1, "yes"):
                self.assertIsNone(desk.invite("complete", replace(self.grant, **{flag: invalid}), DAY))
        for edit in (dict(request="other"), dict(revision=True), dict(revision=2), dict(purpose="reuse"),
                     dict(issuer="another"), dict(audience="operator"), dict(start=NEXT), dict(through="2026-12-06")):
            self.assertIsNone(desk.invite("complete", replace(self.grant, **edit), DAY))
        for name in ("sent", "no-grant", "changed-user", "merchant-hold", "impostor", "expired"):
            self.assertIsNone(desk.invite(name, self.grant, DAY))
        one = desk.invite("complete", self.grant, DAY)
        self.assertIsNotNone(one)
        self.assertIsNone(desk.invite("complete", self.grant, DAY))
        self.assertIsNone(self.signers.present(one, NEXT))

    def test_recorded_day_moves_forward_even_on_refused_invitation(self):
        desk, invitation, signed = self.ready("revoked")
        self.assertIsNone(desk.invite("revoked", self.grant, LATER))
        old = r.Receiver(desk.path, desk.anchor).admit(invitation, signed, DAY)
        self.assertTrue(all(old["signatures"].values()))
        self.assertFalse(old["admittedOnce"])
        now = desk.admit(invitation, signed, LATER)
        self.assertFalse(now["matchesCurrentRecord"])
        self.assertFalse(now["admittedOnce"])
        other, waiting, proof = self.ready()
        self.assertIsNone(other.invite("complete", self.grant, NEXT))
        self.assertFalse(other.admit(waiting, proof, DAY)["admittedOnce"])
        self.assertTrue(other.admit(waiting, proof, NEXT)["admittedOnce"])

    def test_inclusive_expiry_and_reopened_merchant_scope(self):
        end = replace(self.grant, through=NEXT)
        valid, first, raw = self.ready(grant=end)
        self.assertTrue(valid.admit(first, raw, NEXT)["admittedOnce"])
        late, second, signed = self.ready(grant=end)
        denied = late.admit(second, signed, LATER)
        self.assertTrue(all(denied["signatures"].values()))
        self.assertFalse(denied["admittedOnce"])
        old, before, packet = self.ready("corrected")
        self.assertFalse(old.admit(before, packet, n.DEADLINE)["admittedOnce"])
        updated = r._fixture_grant(n.demo("corrected", n.DEADLINE, "distributor"))
        current = old.invite("corrected", updated, n.DEADLINE)
        self.assertNotEqual(current.grant.request, before.grant.request)
        self.assertTrue(old.admit(current, self.signers.present(current, n.DEADLINE), n.DEADLINE)["admittedOnce"])

    def test_swapped_revision_foreign_subject_and_issuer(self):
        desk, old, earlier = self.ready()
        revised = r._fixture_grant(n.demo("merchant-hold", DAY, "distributor"))
        other = desk.invite("merchant-hold", revised, DAY)
        self.assertNotEqual(old.grant.request, other.grant.request)
        swapped = desk.admit(other, earlier, DAY)
        self.assertTrue(all(swapped["signatures"].values()))
        self.assertFalse(swapped["matchesCurrentRecord"])
        self.assertFalse(swapped["admittedOnce"])
        self.assertFalse(desk.admit(other, self.signers.present(other, DAY), DAY)["admittedOnce"])
        self.assertTrue(desk.admit(old, earlier, DAY)["admittedOnce"])
        alt, attempt, expected = self.ready()
        wrong = r.Signers().present(attempt, DAY)
        result = alt.admit(attempt, wrong, DAY)
        self.assertTrue(result["matchesCurrentRecord"])
        self.assertFalse(any(result["signatures"].values()))
        self.assertFalse(alt.admit(attempt, expected, DAY)["admittedOnce"])

    def test_noncanonical_or_malformed_packet_burns_one_invitation(self):
        edits = (
            lambda p: p + b" ",
            lambda p: json.dumps(decode(p), indent=2).encode(),
            lambda p: b'{"body":null,' + p[1:],
            lambda p: p.replace(b'"revision":1', b'"revision":1.0'),
            lambda p: p.replace(b'"revision":1', b'"revision":true'),
            lambda p: canonical(dict(decode(p), claims="secret")),
            lambda p: b'{"signatures":{},"body":{}}',
            lambda p: b"!" * 4097,
            lambda p: b"\xff",
            lambda p: p.decode(),
            lambda p: None,
        )
        for alter in edits:
            desk, request, packet = self.ready()
            changed = alter(packet)
            self.assertNotEqual(changed, packet)
            answer = desk.admit(request, changed, DAY)
            self.assertFalse(answer["admittedOnce"])
            self.assertNotIn(b"secret", canonical(answer))
            self.assertFalse(desk.admit(request, packet, DAY)["admittedOnce"])

    def test_signing_wrong_content_does_not_authorize_it(self):
        for field, changed in (("issuer", "other"), ("audience", "other"), ("purpose", "publish"),
                               ("revision", True), ("nonce", "0" * 32), ("through", NEXT)):
            desk, request, signed = self.ready()
            body = decode(signed)["body"]
            body["ticket"][field] = changed
            signed = self.signers._sign(body, r.ROLES)
            result = desk.admit(request, signed, DAY)
            self.assertTrue(all(result["signatures"].values()))
            self.assertFalse(result["matchesCurrentRecord"])
            self.assertFalse(result["admittedOnce"])
        for field, changed in (("notice", "stop"), ("corrects", "other"), ("action", "fund"),
                               ("claims", "private"), ("received", DAY)):
            desk, request, signed = self.ready()
            body = decode(signed)["body"]
            body["receipt"][field] = changed
            bad = desk.admit(request, self.signers._sign(body, r.ROLES), DAY)
            self.assertFalse(bad["admittedOnce"])
            self.assertNotIn(b"private", canonical(bad))

    def test_missing_role_changed_bytes_and_key_substitution(self):
        for role in r.ROLES:
            for invalid in (None, "not-hex", "00" * 64):
                desk, request, proof = self.ready()
                changed = decode(proof)
                if invalid is None:
                    changed["signatures"].pop(role)
                else:
                    changed["signatures"][role] = invalid
                result = desk.admit(request, canonical(changed), DAY)
                self.assertFalse(result["signatures"][role])
                self.assertFalse(result["admittedOnce"])
        desk, request, proof = self.ready()
        changed = decode(proof)
        changed["body"]["receipt"]["notice"] = "stop"
        self.assertFalse(any(desk.admit(request, canonical(changed), DAY)["signatures"].values()))
        with self.assertRaises(ValueError):
            r.Receiver(desk.path, replace(desk.anchor, pins=(desk.anchor.pins[0],) * 3))
        other, attempt, signed = self.ready()
        substituted = r.Receiver(other.path, replace(other.anchor, pins=r.Signers().pins))
        self.assertFalse(substituted.admit(attempt, signed, DAY)["admittedOnce"])
        self.assertTrue(other.admit(attempt, signed, DAY)["admittedOnce"])

    def test_separate_scoped_signed_revocation_and_unseen_withdrawal(self):
        desk, request, packet = self.ready()
        other, old, second = self.ready()
        withdrawal = self.signers.withdraw(request, NEXT)
        self.assertFalse(desk.revoke(request, packet, NEXT))
        self.assertFalse(desk.revoke(request, withdrawal, DAY))
        self.assertFalse(other.revoke(old, withdrawal, NEXT))
        self.assertFalse(desk.revoke(request, r.Signers().withdraw(request, NEXT), NEXT))
        bad = decode(withdrawal)
        bad["body"]["on"] = DAY
        self.assertFalse(desk.revoke(request, canonical(bad), NEXT))
        self.assertTrue(desk.revoke(request, withdrawal, NEXT))
        reopened = r.Receiver(desk.path, desk.anchor)
        self.assertFalse(reopened.revoke(request, withdrawal, NEXT))
        denied = reopened.admit(request, packet, NEXT)
        self.assertTrue(all(denied["signatures"].values()))
        self.assertFalse(denied["admittedOnce"])
        unreported = self.signers.withdraw(old, NEXT)
        self.assertTrue(other.admit(old, second, NEXT)["admittedOnce"])
        self.assertTrue(other.revoke(old, unreported, LATER))
        self.assertFalse(other.admit(old, second, LATER)["admittedOnce"])

    def test_storage_failure_never_returns_a_success_before_commit(self):
        desk, request, packet = self.ready()
        connection = r._open(desk.path)

        class SimulatedFault:
            execute = connection.execute
            close = connection.close

            @staticmethod
            def commit():
                raise sqlite3.OperationalError("synthetic commit failure")

        with patch.object(r, "_open", return_value=SimulatedFault()):
            denied = desk.admit(request, packet, DAY)
        self.assertTrue(all(denied["signatures"].values()))
        self.assertFalse(denied["admittedOnce"])
        # The failed transaction rolled back. A retry can win once storage recovers.
        self.assertTrue(desk.admit(request, packet, DAY)["admittedOnce"])
        self.assertFalse(desk.admit(request, packet, DAY)["admittedOnce"])

    def test_database_excludes_payload_and_private_keys(self):
        desk, request, packet = self.ready()
        self.assertTrue(desk.admit(request, packet, DAY)["admittedOnce"])
        with self.assertRaises(FileExistsError):
            r.Receiver.create(desk.path, desk.anchor.pins)
        contents = desk.path.read_bytes()
        for item in (request.nonce, request.grant.request, "maker", "reseller", "AC-8", "PO-800",
                     *desk.anchor.pins, *decode(packet)["signatures"].values()):
            self.assertNotIn(item.encode(), contents)
        self.assertNotIn(b"AC-8", packet)
        self.assertNotIn(b"PO-800", packet)
        self.assertNotIn(b"merchant", packet)
