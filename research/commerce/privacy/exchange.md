# What the signed answer establishes

**Private laboratory protocol · 17 December 2026 · G7** · [Results](README.md) · [Business and legal review](review.md) · [Source notes](sources.json)

A recipient asks one narrow question. A custodian decides whether it may be answered. A verifier checks a fresh challenge and the exact message. Someone with independent access to the underlying records can still dispute the answer.

| Question | What this exercise checks | What remains open |
|---|---|---|
| Does the presenter possess a key? | The holder signs the fresh verifier challenge, request context, statement and issuer proof under a separately pinned key. | Who operates that key, whether it was copied, control of the underlying record and possession of physical goods. |
| Is this the issuer’s statement? | Ed25519 verifies the signed bytes against an expected public key. The register role signs the same context and preceding proofs. | Real-world issuer identity, right to speak, validity of the original evidence and completeness of the register. |
| Does a specified condition hold? | The commerce adapter repeats the evaluation and requires two particular findings. The quantity model separately computes a threshold on a supplied fictional quantity. | A signature does not prove a calculation. No zero-knowledge proof or theorem about this Python adapter is supplied. Any formal result must identify its own premises, definition and code boundary. |
| Did this happen? | An authorized reviewer can compare movement records to the lot, dates and other evidence. | False originals, substitution, partial movement history, disputed title, collusion and changing authority. A signature on a false statement can verify. |
| May someone act? | The local verification report keeps all action permissions false. | A current responsible human and the external authorization process. |

## Three distinct entry points

**1. Commerce custody preview.** The [adapter](../../../wse/commerce/privacy.py) accepts a complete, local synthetic packet. The operator separately issues a one-use in-memory permission with `synthetic_permission(packet)` for a single buyer-role review. Creating it explicitly simulates favorable human judgments on inspection, selective disclosure, previous observations and transfer constraints. This is a research assumption. The permission holds an internal fingerprint of the exact input. No fingerprint is sent to the recipient. A changed file, even one changed outside the custody facts, needs new permission. That conservative rule concerns the scope of this permission alone.

The adapter takes a local snapshot. It requires equal action and knowledge days, review access to every movement, and both review access and buyer disclosure authority on every linked custody receipt. A receipt marked `none` prevents this release even if other receipts support the conclusion. Later, historical or superseded records on the file cannot relax that restriction. The adapter calls the commerce evaluator, requires exactly one supported `custody` check and one supported `custody-chain` check, verifies the receipt references belong to the authorized set and include both roles, and checks the complete list of event IDs in the canonical sorted order used by the evaluator. The evaluator owns active receipt selection and the chronological reconciliation. The preview cannot authorize an unrelated proposal, and another obstacle need not change this scoped answer.

The function `custody_preview(packet, permission=...)` returns two views. Only `recipient` is the three-field business projection, or exactly `{"withheld":true}`. The outer record and `local` are restricted to the trusted operator. The latter contains a short reason on refusal, or the demonstration verification record, public pins, nonce and detached proof on success. **Never forward this outer record.** Never trust pins supplied by the presenter. The preview verifies its own presentation locally and consumes the challenge. A later, independent verifier needs its own challenge and an independently trusted registry.

| Private reason | Human response |
|---|---|
| `permission-required`, `permission-mismatch-or-used` | Establish a fresh, properly scoped grant through the file owner. |
| `different-action-day` | Request a contemporaneous review with an explicit cutoff. |
| `custody-access-or-disclosure` | Check rights on the linked receipts and the separate inspection channel. Seek a narrower independent attestation if that is allowed. |
| `missing-custody-records`, `custody-unresolved`, `receipt-scope-mismatch` | Reconcile the actual sequence, sources, corrections and coverage. Keep the disputed result out of use. |
| `unusable-record`, `evaluator-unavailable`, `unavailable-or-not-permitted` | Check input validity, evaluator availability, grant and cryptographic support. No unsupported fallback. |

A recipient sees the difference between an answer and a refusal. This can reveal something about the file, authority or system state. Returning a constant refusal hides the private code only. The preview does **not** compute a safe inference budget for arbitrary company records. The operator must have justified the complete history and observable decision to release. Withhold if that review is missing.

**2. Isolated signed-record exercise.** `disclose(case_token, as_of, condition)` tests the recipient boundary for all five commerce states under an invented one-shot buyer grant. It accepts no source file and makes no evidence evaluation. Use `custody_preview` for the actual two-check linkage. `case_token()` draws 16 random bytes. Supply an independent opaque token per purpose and relationship. The shape check cannot prove randomness. An identifier, a truncated file digest or a hash of a short list of candidate values can be guessable. Even a random alias can correlate repeated use.

**3. Signed quantity exercise.** `ReleaseDesk.quantity_file(...)` creates one joint history over linked observations. Every authorized recipient uses this same desk. It issues a signed state only after evaluating both possible responses against the prior possibilities. The question and public correction are supplied context. `supported` means that the stipulated quantity reaches this threshold. `block` means it falls short. Neither state says anything about another condition. The separate [simulation](transcripts.py) counts observed answers including refusals, and the [tests](../../../tests/commerce/test_privacy.py) exercise the link from this guard to actual signatures. Repeated answers that have already been issued still constrain the guard after correction.

## Signed message profile

No key material, names, location, quantity, prices, internal links, timestamps beyond the business date, source text, medical data, stable document digest, confidence score or detailed reason belongs in a business statement. The document has exactly three fields.

| Field | Representation and interpretation |
|---|---|
| `caseToken` | 32 lowercase hexadecimal characters. An independently assigned alias in this synthetic context. The trusted verifier keeps its mapping separately. |
| `asOf` | Canonical civil day, YYYY-MM-DD. A correction can have a later local recording day. |
| `condition` | One of the [wire states](../../../wse/commerce/wire.py). Its exact meaning comes from the expected profile and question. |

A signed packet is the object with exactly `statement` and `proof`. A refusal has neither. For a successful packet, the detached proof contains precisely `issuer`, `holder` and `register`, each a 64-byte Ed25519 signature encoded in 128 lowercase hex characters. The public pins are three distinct, operator-provisioned raw public keys in lowercase hex. They are deliberately absent from the signed packet.

The local verifier constructs a [Request](../../../wse/commerce/privacy.py) with audience, purpose, local review day and a fresh random 128-bit nonce. It knows the expected case and question before accepting any presentation. Supported role and purpose pairs for a custody exercise are buyer with review and assessor with inspect. For the quantity exercise either buyer or lender uses capacity. A grant is scoped to one pair, has an exclusive expiry day and requires affirmative inspection, disclosure, transfer and previous-history decisions. A review that is pending or adverse must never be recorded as true.

Build this JSON array in the displayed order. Encode it using UTF-8, compact separators, sorted object keys, no trailing newline, no floats and the prescribed ASCII field values.

~~~text
[scope, role, audience, purpose, on, nonce, statement, preceding]
~~~

For custody the scope is the string `commerce-custody/1`. For quantity it is the array `["commerce-quantity/1", threshold, adjustment]`. The adjustment is an integer from −2 through 2 relative to the original quantity. The signature role order is issuer, holder, register. The `preceding` object starts empty, then contains the issuer signature, then both the issuer and holder signatures. The register role countersigns a currently allowed presentation. The reader’s status check still depends on the live in-memory desk.

The verifier accepts a typed object or up to 4,096 bytes of UTF-8 JSON through the strict commerce decoder. Ambiguous or duplicate JSON fields fail. Supplying a dictionary produced by an earlier permissive parser loses duplicate detection. The local verifier consumes a valid outstanding ticket on the first presentation attempt, including a bad packet. Day rollover, challenge of the finding, corrections, revocation and retirement invalidate open tickets. An old signature can remain mathematically valid.

### Challenge and remedy

1. The custodian calls `dispute(on)` when a responsible reviewer challenges a finding. The desk pauses use, drops pending challenges and records the roles that may need a notice. A cryptographic nonce challenge and a human objection serve different purposes.
2. The owner reviews the evidence through an authorized channel, records the dissent in the controlled case file, examines downstream reliance, checks rights and assesses notices. Keep the original dated finding available only within its permitted interval. No notice goes out automatically.
3. Call `correct(..., owner_reviewed=True, history_reviewed=True)` only to exercise both affirmative reviews. For the quantity model use state `open` with the publicly known adjustment. The old possibilities remain narrowed. Obtain a new challenge. Call `revoke(on)` to stop further use of that desk. An objection cannot reopen a revoked record.
4. The exclusive retention day applies at the next dated call, including an explicit `retire(on)`. The local desk drops keys, pins, records, detailed history, recipient roles and the quantity ledger. It keeps a closure event. This is logical removal within one object. It cannot erase another person’s copies, prior downloads, interpreter memory, snapshots or backup media. A custodian must handle them separately and document any lawful hold. Never take a closed or missing history as consent to start a fresh one.

## Verification and remaining trust

The [OpenSSL reader](openssl_check.py) independently encodes the expected request and proof context. It succeeded on all three signatures and rejected all six altered audience or condition checks. The Python cryptography library 50.0.0 reported OpenSSL 4.0.1 as its backend. The separate CLI reported OpenSSL 3.5.7. Both share OpenSSL ancestry. The check exercises a second encoding and verification path. Professional assurance is still outstanding. No test keys are persisted. The temporary receiver files contain only a synthetic message, a signature and a public key.

The test assumes serial calls, an honest local operator and clock, a single current file, genuine independently provisioned verification pins, protected challenge state and complete history. A process restart loses that state. There is no user login, remote endpoint, trusted timestamp, network confidentiality, distributed status service, HSM, defense against a compromised host or proof of delivery. Timing, query selection, key choice, eligibility, audit logs, amendment schedules and reports from other systems can all expose information outside the finite model. Before any operational trial, independently review those channels, stop conditions, separation of duties, durable challenge and release history, rights workflows and key rotation.
