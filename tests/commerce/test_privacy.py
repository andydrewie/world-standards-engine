"""Critical internal checks for the synthetic, local recipient boundary."""
from dataclasses import replace
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from wse.commerce import privacy as p
from research.commerce.privacy import transcripts


DAY, NEXT, END, ERASE = "2026-12-17", "2026-12-18", "2026-12-19", "2026-12-20"
TOKEN = "87d21b886c994e2b8053f0176e5f853d"  # Fictional opaque alias.
POLICY = p.Grant("buyer", "review", END, inspect=True, disclose=True,
                 transfer_reviewed=True, history_reviewed=True)
HELD = {"withheld": True}


def desk(grant=POLICY):
    return p.ReleaseDesk(TOKEN, DAY, "supported", grant, ERASE)


def present(source, on=DAY, audience="buyer", purpose="review"):
    challenge = source.challenge(audience, purpose, on)
    return challenge, source.issue(challenge, on)


class RecipientBoundary(unittest.TestCase):
    def test_exact_payload_and_negative_authority_for_every_condition(self):
        for state in ("supported", "open", "conflict", "block", "outside"):
            data = p.disclose(TOKEN, DAY, state)
            self.assertEqual(data["recipient"], {"asOf": DAY, "caseToken": TOKEN, "condition": state})
            info = data["local"]
            self.assertEqual(set(info["proof"]), {"issuer", "holder", "register"})
            self.assertEqual(len(set(info["pins"].values())), 3)
            self.assertTrue(all(len(v) == 128 for v in info["proof"].values()))
            checks = info["verification"]
            self.assertTrue(checks["currentForReview"])
            self.assertTrue(all(checks["signatures"].values()))
            for assertion in ("identityEstablished", "factualTruthEstablished",
                              "complianceEstablished", "executionAuthorized"):
                self.assertIs(checks[assertion], False)

    def test_denials_have_one_projection_and_no_echo(self):
        for token, day, state, audience, purpose in [
                ("a-secret", DAY, "open", "buyer", "review"),
                ("1" * 64, DAY, "open", "buyer", "review"),
                (TOKEN, "20261217", "open", "buyer", "review"),
                (TOKEN, "2026-11-31", "open", "buyer", "review"),
                (TOKEN, DAY, {"price": "a-secret"}, "buyer", "review"),
                (TOKEN, DAY, "approved", "buyer", "review"),
                (TOKEN, DAY, "open", "lender", "review"),
                (TOKEN, DAY, "open", "buyer", "training"),
                (TOKEN, DAY, "conflict", "assessor", "inspect")]:
            data = p.disclose(token, day, state, audience=audience, purpose=purpose)
            self.assertEqual(data["recipient"], HELD)
            self.assertNotIn("a-secret", json.dumps(data))

    def test_grants_are_positive_and_separable(self):
        self.assertEqual(present(desk(p.Grant("buyer", "review", END)))[1], HELD)
        for field in ("inspect", "disclose", "history_reviewed", "transfer_reviewed"):
            for value in (False, None, "unknown", 1):
                source = desk(replace(POLICY, **{field: value}))
                self.assertEqual(present(source)[1], HELD, (field, value))
        inspector = desk(replace(POLICY, audience="assessor", purpose="inspect"))
        self.assertEqual(present(inspector)[1], HELD)
        question, packet = present(inspector, audience="assessor", purpose="inspect")
        self.assertTrue(inspector.verify(question, packet, DAY)["currentForReview"])

    def test_missing_crypto_fails_closed(self):
        with patch.object(p, "Ed25519PrivateKey", None):
            self.assertEqual(p.disclose(TOKEN, DAY, "open")["recipient"], HELD)
            self.assertEqual(present(desk())[1], HELD)

    def test_signed_binding_to_request(self):
        source = desk()
        q, packet = present(source)
        pins = source.pins
        def inspect(request):
            return p.check_signatures(pins, request, packet["statement"], packet["proof"])
        self.assertTrue(all(inspect(q).values()))
        for change in [dict(purpose="inspect"), dict(audience="assessor"),
                       dict(audience="assessor", purpose="inspect"), dict(on=NEXT),
                       dict(nonce="0" * 32)]:
            changed = replace(q, **change)
            self.assertFalse(all(inspect(changed).values()))
            self.assertFalse(source.verify(changed, packet, DAY)["currentForReview"])

    def test_pin_replacement_downgrade_and_role_confusion(self):
        source, other = desk(), desk()
        q, packet = present(source)
        for substituted in [other.pins, {}, {**source.pins, "attacker": "0" * 64},
                            {**source.pins, "holder": source.pins["issuer"]}]:
            self.assertFalse(all(p.check_signatures(substituted, q, packet["statement"],
                                                    packet["proof"]).values()))
        exported = source.pins
        exported.update(other.pins)
        self.assertTrue(source.verify(q, packet, DAY)["currentForReview"])

    def test_mutations_and_extra_fields_invalidate_presentation(self):
        variants = [("statement", "caseToken", "f" * 32), ("statement", "asOf", "2026-12-16"),
                    ("statement", "asOf", NEXT), ("statement", "condition", "open"),
                    ("statement", "notes", "a-secret"), ("proof", "algorithm", "none")]
        for role in ("issuer", "holder", "register"):
            variants.extend([("proof", role, None), ("proof", role, "00" * 64),
                             ("proof", role, "not-hex")])
        for part, field, value in variants:
            source = desk()
            req, packet = present(source)
            if value is None:
                del packet[part][field]
            else:
                packet[part][field] = value
            check = source.verify(req, packet, DAY)
            self.assertFalse(check["currentForReview"], (part, field, value))
            self.assertNotIn("a-secret", json.dumps(check))
        source = desk()
        req, packet = present(source)
        self.assertFalse(source.verify(req, dict(packet, approved=True), DAY)["currentForReview"])

    def test_replay_swapped_nonce_and_invalid_presentation_consume_ticket(self):
        source = desk()
        q1, record = present(source)
        q2, fresh = present(source)
        self.assertEqual(record["statement"], fresh["statement"])
        self.assertNotEqual(record["proof"], fresh["proof"])
        self.assertFalse(source.verify(q2, record, DAY)["currentForReview"])
        self.assertFalse(source.verify(q2, fresh, DAY)["currentForReview"])
        self.assertTrue(source.verify(q1, record, DAY)["currentForReview"])
        self.assertFalse(source.verify(q1, record, DAY)["currentForReview"])
        self.assertEqual(source.issue(q1, DAY), HELD)
        self.assertEqual(source.issue(replace(q1, nonce="f" * 32), DAY), HELD)

    def test_late_correction_requires_new_challenge_and_owner_review(self):
        source = desk()
        old, dated = present(source)
        self.assertFalse(source.correct(DAY, "block", DAY, owner_reviewed=True, history_reviewed=True))
        self.assertTrue(source.dispute(DAY))
        pending = source.challenge("buyer", "review", DAY)
        self.assertEqual(present(source)[1], HELD)
        self.assertFalse(source.correct(DAY, "block", DAY))
        self.assertFalse(source.correct(DAY, "block", DAY, owner_reviewed=True))
        self.assertFalse(source.correct(NEXT, "block", DAY, owner_reviewed=True, history_reviewed=True))
        self.assertTrue(source.correct(DAY, "block", DAY, owner_reviewed=True, history_reviewed=True))
        self.assertEqual(source.issue(pending, DAY), HELD)
        stale = source.verify(old, dated, DAY)
        self.assertTrue(all(stale["signatures"].values()))
        self.assertFalse(stale["currentForReview"])
        newer, changed = present(source, NEXT)
        self.assertEqual(changed["statement"], {"caseToken": TOKEN, "asOf": DAY, "condition": "block"})
        self.assertTrue(source.verify(newer, changed, NEXT)["currentForReview"])
        history = source.internal_history(NEXT)
        self.assertEqual(history[0]["record"], dated["statement"])
        self.assertEqual([e["reviewRecipients"] for e in history if e["event"] == "corrected"],
                         [["buyer"]])
        history.clear()
        self.assertTrue(source.internal_history(NEXT))

    def test_withdrawal_keeps_historical_signature_without_current_reliance(self):
        source = desk()
        req, record = present(source)
        self.assertTrue(source.revoke(DAY))
        stale = source.verify(req, record, DAY)
        self.assertTrue(all(stale["signatures"].values()))
        self.assertFalse(stale["currentForReview"])
        self.assertEqual(present(source, NEXT)[1], HELD)
        self.assertFalse(source.dispute(NEXT))
        self.assertFalse(source.correct(NEXT, "supported", NEXT, owner_reviewed=True, history_reviewed=True))

    def test_time_boundaries_and_terminal_retirement(self):
        source = desk()
        old, dated = present(source)
        self.assertFalse(source.verify(old, dated, NEXT)["currentForReview"])
        self.assertEqual(present(source, DAY)[1], HELD)
        self.assertNotEqual(present(source, NEXT)[1], HELD)
        self.assertEqual(present(source, END)[1], HELD)
        self.assertFalse(source.retire(END))
        self.assertTrue(source.retire(ERASE))
        self.assertEqual(source.pins, {})
        self.assertEqual(source.internal_history(ERASE), [
            {"event": "local-session-closed", "on": ERASE}])
        self.assertEqual(present(source, DAY)[1], HELD)
        self.assertEqual(source.internal_history(DAY), source.internal_history(ERASE))


class CombinedObservation(unittest.TestCase):
    def test_two_recipients_correction_and_safe_alternative(self):
        for quantity in (14, 15, 16, 17):
            ledger = p.QueryLedger(quantity, p.QueryLedger.MENU, history_complete=True)
            self.assertIs(ledger.ask("buyer", 14), True)
            self.assertIs(ledger.ask("buyer", 14), True)
            self.assertIsNone(ledger.ask("lender", 15))
            self.assertEqual(ledger.remaining, 4)
            past = ledger.history
            ledger.correct(-1)
            self.assertIsNone(ledger.ask("buyer", 14))
            self.assertEqual(ledger.history[:len(past)], past)
            self.assertEqual(ledger.remaining, 4)
            self.assertIs(ledger.ask("lender", 15), quantity >= 16)
            self.assertEqual(ledger.remaining, 2)

    def test_prior_or_link_already_exposes_quantity(self):
        for prior, complete, remaining in [(frozenset({14}), True, 1),
                                           (p.QueryLedger.MENU, False, None)]:
            ledger = p.QueryLedger(14, prior, history_complete=complete)
            self.assertIsNone(ledger.ask("buyer", 12))
            self.assertEqual(ledger.remaining, remaining)
        with self.assertRaises(ValueError):
            p.QueryLedger(14, frozenset({13, 15}), history_complete=True)

    def test_unsupported_questions_do_not_change_support(self):
        ledger = p.QueryLedger(14, p.QueryLedger.MENU, history_complete=True)
        for audience, term in [("buyer", 9), ("lender", 19), ("assessor", 14),
                               ("buyer", 14.0), ("buyer", "14"), ("buyer", True)]:
            self.assertIsNone(ledger.ask(audience, term))
            self.assertEqual(ledger.remaining, 8)

    def test_naive_denial_is_itself_a_singleton(self):
        for policy, message in [("answer-all", (True, False)),
                                ("separate-books", (True, False)),
                                ("inspect-actual-branch", (True, None))]:
            observed = transcripts.oracle((14, 15), policy)
            self.assertEqual([n for n, row in observed.items() if row == message], [14])

    def test_every_exercised_transcript_against_independent_direct_grouping(self):
        measured = transcripts.measure()
        results = measured["counts"]
        self.assertEqual(measured["fileSchedules"], 5832)
        self.assertEqual(measured["requestedAnswers"], 17496)
        self.assertEqual(results["guarded"]["singletons"], 0)
        self.assertGreater(results["guarded"]["answers"], results["withhold-all"]["answers"])
        self.assertTrue(all(record["wrongAnswers"] == 0 for record in results.values()))
        for baseline in ("answer-all", "separate-books", "inspect-actual-branch"):
            self.assertGreater(results[baseline]["singletons"], 0)
        self.assertEqual(json.loads(json.dumps(measured)), json.loads(Path(transcripts.REPORT).read_text()))


class SignedQuantity(unittest.TestCase):
    grants = (replace(POLICY, purpose="capacity"),
              replace(POLICY, purpose="capacity", audience="lender"))

    def file(self, value, complete=True):
        return p.ReleaseDesk.quantity_file(TOKEN, DAY, value, p.QueryLedger.MENU,
                                           self.grants, ERASE, history_complete=complete)

    @staticmethod
    def query(source, amount, audience="buyer", on=DAY):
        q = source.challenge(audience, "capacity", on, threshold=amount)
        return q, source.issue(q, on)

    def test_observable_refusal_and_balanced_split(self):
        for value in range(14, 18):
            source = self.file(value)
            q, packet = self.query(source, 14)
            self.assertEqual(packet["statement"], {"caseToken": TOKEN, "asOf": DAY, "condition": "supported"})
            self.assertTrue(source.verify(q, packet, DAY)["currentForReview"])
            self.assertEqual(self.query(source, 15, "lender")[1], HELD)
            self.assertEqual(self.query(source, 15, "buyer")[1], HELD)
            q, packet = self.query(source, 16, "lender")
            self.assertEqual(packet["statement"]["condition"], "supported" if value >= 16 else "block")
            self.assertTrue(source.verify(q, packet, DAY)["currentForReview"])
            self.assertEqual([e["remaining"] for e in source.internal_history(DAY)
                              if e["event"] == "joint-history-check"], [4, 4, 4, 2])

    def test_signed_quantity_cannot_become_a_different_question(self):
        source = self.file(14)
        q, packet = self.query(source, 14)
        self.assertEqual(present(source)[1], HELD)
        for changed in [replace(q, threshold=15), replace(q, adjustment=1),
                        replace(q, purpose="review", threshold=None, adjustment=None)]:
            checks = p.check_signatures(source.pins, changed, packet["statement"], packet["proof"])
            self.assertFalse(any(checks.values()))
        self.assertEqual(self.query(self.file(14, False), 14)[1], HELD)

    def test_correction_does_not_reset_shared_knowledge(self):
        source = self.file(14)
        q, packet = self.query(source, 14)
        self.assertTrue(source.dispute(DAY))
        self.assertFalse(source.correct(DAY, "supported", NEXT, owner_reviewed=True, history_reviewed=True))
        self.assertTrue(source.correct(DAY, "open", NEXT, owner_reviewed=True,
                                       history_reviewed=True, public_adjustment=-1))
        self.assertFalse(source.verify(q, packet, NEXT)["currentForReview"])
        self.assertEqual(self.query(source, 14, "lender", NEXT)[1], HELD)
        q, packet = self.query(source, 15, "lender", NEXT)
        self.assertEqual(packet["statement"]["condition"], "block")
        self.assertTrue(source.verify(q, packet, NEXT)["currentForReview"])
        self.assertTrue(source.revoke(NEXT))
        last = source.internal_history(NEXT)[-1]
        self.assertEqual(last["reviewRecipients"], ["buyer", "lender"])
        self.assertEqual(self.query(source, 15, "lender", NEXT)[1], HELD)

    def test_conflicting_grants_cannot_be_combined(self):
        with self.assertRaises(ValueError):
            p.ReleaseDesk.quantity_file(TOKEN, DAY, 14, p.QueryLedger.MENU,
                (self.grants[0], replace(self.grants[0], inspect=False)), ERASE, history_complete=True)

    def test_byte_equal_transcripts_under_fixed_context(self):
        # Hold all public context and key draws fixed across alternative worlds.
        # These disposable keys and simulated nonces are confined to this test.
        keys = [p.Ed25519PrivateKey.generate() for _ in range(3)]
        messages = []
        for value in (14, 15, 16, 17):
            with patch.object(p, "Ed25519PrivateKey") as provider:
                provider.generate.side_effect = keys
                source = self.file(value)
            with patch.object(p.secrets, "token_hex", side_effect=["b" * 32, "c" * 32]):
                _, visible = self.query(source, 14)
                _, denied = self.query(source, 15, "lender")
            self.assertEqual(denied, HELD)
            self.assertEqual(visible["statement"]["condition"], "supported")
            messages.append(json.dumps([visible, denied], sort_keys=True))
        self.assertEqual(len(set(messages)), 1)

    def test_external_observation_breaks_incomplete_prior(self):
        # If the outside observer knows {10, 14}, a 'yes' for 14 identifies 14.
        possible = frozenset({10, 14})
        assumed = p.QueryLedger(14, p.QueryLedger.MENU, history_complete=True)
        answer = assumed.ask("buyer", 14)
        self.assertEqual({v for v in possible if (v >= 14) == answer}, {14})
        actual = p.QueryLedger(14, possible, history_complete=True)
        self.assertIsNone(actual.ask("buyer", 14))
        self.assertEqual(actual.remaining, 2)

    def test_all_nonempty_subsets_with_adaptive_questions(self):
        from research.commerce.privacy import adaptive
        measured = adaptive.measure()
        self.assertEqual(measured["priors"], 255)
        self.assertEqual(measured["files"], 1024)
        self.assertEqual(measured["alreadyUnique"], 8)
        self.assertEqual(measured["exposedByNewAnswers"], 0)
        self.assertEqual(measured["incorrect"], 0)
        self.assertGreater(measured["answered"], 0)


class ByteReceiver(unittest.TestCase):
    def test_one_complete_json_packet_and_duplicate_name_denial(self):
        for mutation in ("valid", "duplicate", "malformed", "excess"):
            source = desk()
            question, packet = present(source)
            body = json.dumps(packet).encode()
            if mutation == "duplicate":
                body = b'{"proof":{},' + body[1:]
            elif mutation == "malformed":
                body += b"\x80"
            elif mutation == "excess":
                body += b" " * 4096
            self.assertIs(source.verify(question, body, DAY)["currentForReview"], mutation == "valid")
            self.assertFalse(source.verify(question, packet, DAY)["currentForReview"])


class IsolatedAdapter(unittest.TestCase):
    """Authority and release controls in isolation. These simulated checks do not test evaluation."""

    @staticmethod
    def sample():
        from wse.commerce.examples import example
        packet = example("export")
        for row in packet["evidence"]:
            if row["link"] == "custody":
                row["disclose"] = "buyer"
        return packet

    @staticmethod
    def simulated():
        return [
            dict(id="custody", state="supported", refs=["custody-claimant-1", "custody-verifier-1"]),
            dict(id="custody-chain", state="supported", refs=["E-1", "E-2", "E-3"]),
            dict(id="different-issue", state="block", refs=["sensitive-info"]),
        ]

    def test_default_no_permissions_and_source_denial(self):
        from wse.commerce.examples import example
        data = example("export")
        with patch.object(p, "_review_file") as evaluate:
            for permission in (None, True, {"disclose": "buyer"}, p.synthetic_permission(data)):
                response = p.custody_preview(data, permission=permission)
                self.assertEqual(response["recipient"], HELD)
            evaluate.assert_not_called()

    def test_permission_bound_to_exact_input_and_one_use(self):
        data = self.sample()
        grant = p.synthetic_permission(data)
        data["proposal"]["roles"]["buyer"] = "another-party"
        with patch.object(p, "_review_file", return_value=self.simulated()) as evaluate:
            self.assertEqual(p.custody_preview(data, permission=grant)["recipient"], HELD)
            evaluate.assert_not_called()
            data = self.sample()
            prior = json.dumps(data)
            grant = p.synthetic_permission(data)
            good = p.custody_preview(data, permission=grant)
            self.assertEqual(json.dumps(data), prior)
            self.assertEqual(set(good["recipient"]), {"asOf", "caseToken", "condition"})
            self.assertEqual(good["recipient"]["condition"], "supported")
            self.assertEqual(good["recipient"]["asOf"], data["asOf"])
            self.assertNotIn("sensitive-info", json.dumps(good))
            self.assertNotIn(p.wire.sha(data), json.dumps(good))
            self.assertEqual(p.custody_preview(data, permission=grant)["recipient"], HELD)
            evaluate.assert_called_once()

    def test_every_linked_permission_necessary(self):
        for change in ("one receipt", "one event", "private review", "wrong day"):
            data = self.sample()
            row = next(r for r in data["evidence"] if r["link"] == "custody")
            if change == "one receipt":
                row["disclose"] = "none"
            elif change == "one event":
                data["custody"]["events"][-1]["access"] = "private"
            elif change == "private review":
                row["access"] = "private"
            elif change == "wrong day":
                data["asOf"] = DAY
            with patch.object(p, "_review_file") as evaluate:
                answer = p.custody_preview(data, permission=p.synthetic_permission(data))
                self.assertEqual(answer["recipient"], HELD)
                evaluate.assert_not_called()

    def test_adverse_or_uncertain_mandatory_support_and_identity_checks(self):
        data = self.sample()
        broken = [self.simulated()[1:], self.simulated()[:1], self.simulated() * 2]
        for i in (0, 1):
            for status in ("open", "conflict", "block", "outside", "unexpected"):
                sample = self.simulated()
                sample[i]["state"] = status
                broken.append(sample)
            for altered in ([], ["custody-verifier-1"], ["E-2", "E-1", "E-3"],
                            ["custody-claimant-1", "unrelated"], ["E-1", "E-3"]):
                sample = self.simulated()
                sample[i]["refs"] = altered
                broken.append(sample)
        for unsupported in broken:
            with patch.object(p, "_review_file", return_value=unsupported):
                result = p.custody_preview(data, permission=p.synthetic_permission(data))
                self.assertEqual(result["recipient"], HELD)

    def test_unavailable_engine_and_invalid_input_hide_private_reasons(self):
        data = self.sample()
        for error in (ValueError, RuntimeError, OSError, ImportError):
            with patch.object(p, "_review_file", side_effect=error("do-not-display")):
                result = p.custody_preview(data, permission=p.synthetic_permission(data))
                self.assertEqual(result["recipient"], HELD)
                self.assertNotIn("do-not-display", json.dumps(result))
