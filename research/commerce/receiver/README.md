# Can a copied receipt enter the file twice?

[繁體中文](zh-Hant.md) · [Original notice comparison](../notice/README.md) · [Receiver](../../../wse/commerce/receiver.py) · [Measured controls](results.json) · [Run the tests](#reproduce)

**Two receiver processes presented the same signed receipt at the same time. Exactly one succeeded.** A second attempt after reopening the database failed. Giving a receiver a copy of the database made *before* the first use allowed another admission. A lost or forked history can defeat a one-use promise.

The practical distinction matters on the fictional AC-8 order. A signed record of a stop reaching the distributor is useful even when the answer is still **hold**. It tells the recipient which delivery record may enter this review. It cannot establish that someone read the message, resolved the concern or authorized a shipment.

This optional offline prototype builds on the [repaired notice register](../notice/README.md). It leaves the original observations and comparison untouched. All organizations, records and permissions are synthetic. No private key, network contact, signing service or production integration is needed from a user.

## What changed in the tests?

| Controlled presentation | Observed result |
| --- | --- |
| Rebuild the exact receipt from public fixture fields | The ordinary correspondence check accepts it with an empty spent list. The same check refuses it when the list records prior use, then accepts it again if the list is lost. Matching public data cannot authenticate a presenter. |
| Submit matching bytes with no signatures | The signed receiver refuses it. This attempt consumes the invitation, so a valid presentation on the same invitation also fails. |
| Present the same signed packet to two local processes | One admission, one refusal. The two processes use separate connections to the same SQLite file. They do not receive the private keys. |
| Reopen that file and replay the same packet | Refused despite the three valid signatures. |
| Submit after a signed withdrawal reaches the receiver | Refused even though the original signatures still verify. An unreported withdrawal remains invisible. |
| Fail the database commit during acceptance | No admission is reported. A retry after recovery succeeds once. |
| Lose the database | Refused. Opening for verification never creates a replacement. |
| Restore an earlier copy with an unused invitation | **Admitted again.** The earlier copy contains the same installation label and unused challenge. A stable external record of the latest state would be needed to detect this rollback. |

The [measured comparison](verify.py) includes eight existing notice cases. Six have a currently inspectable receipt and an explicit second grant for this exercise. Each admits once, rejects replay, and rejects a packet after a signed withdrawal in a separate counterfactual run. The `sent` and `revoked` cases withhold the receipt. No attempt to revoke an issued invitation is counted in those two cases.

| Notice case | Signed receipt | Distributor agreement | Merchant assessment |
| --- | --- | --- | --- |
| Sent without delivery, access revoked | Withheld | Ask for evidence | Human review |
| Stop delivered | Admitted once | Hold | Human review |
| End-use conflict | Admitted once | Hold | Hold |
| Routine order, corrected false alarm | Admitted once | Human review | Human review |
| Unreported change, unreported withdrawal | Admitted once | Human review | Human review |

The last two hidden cases still give exactly the routine result. The additional signatures cannot supply a missing fact. No incidence rate, saved loss or measured business advantage follows.

## What exactly is checked?

1. **Local authority.** The custodian supplies an independently expected exercise, request, issuer, audience, purpose, revision and date range. It must affirm inspection, release, transfer review and history review separately. The example assumes these decisions. Recheck the current notice, effective delivery and permission at invitation, signing and admission. A change of notice or loss of access can invalidate signed bytes.
2. **Bounded statement.** Each invitation has a randomly generated 128-bit challenge. Its public fields include the opaque agreement request, revision, issuer, audience, purpose, issue date, inclusive expiry and challenge. The presentation contains that ticket and the original small receipt. It excludes merchant terms, customer identities, internal findings, scenario labels and private register hashes.
3. **Signatures.** Use the optional `cryptography` package's Ed25519 implementation. Three distinct fixture keys represent issuer, audience and register. Each signs the same canonical UTF-8 JSON body, which identifies the profile and operation. Verify against separately pinned public keys. The audience signature represents a test key's participation in this presentation. It supplies no evidence of a human acknowledgement. The register key separately signs withdrawals for the exact ticket and dated withdrawal operation.
4. **Input controls.** Accept at most 4,096 bytes. Reject duplicate members, malformed UTF-8, alternate encodings, additional fields, role substitution and unexpected values. Compare the exact [canonical bytes](../../../wse/commerce/wire.py) with the independently expected record. A correctly signed change of purpose or revision still fails.
5. **One recorded attempt.** An exclusive installation step creates a database in a trusted directory. A separate local anchor binds the installation label and ordered public keys. Each request can obtain one invitation in that installation. SQLite `BEGIN IMMEDIATE` serializes attempts. A conditional update requires the exact invitation, no prior attempt and no recorded withdrawal. Success is reported only after commit. The clock cannot move backwards. A refused duplicate invitation or expired access still advances the known day.
6. **Withdrawal and limits.** A withdrawal recorded first prevents admission. A later one can be recorded but cannot undo a past disclosure. An invalid presentation can exhaust a legitimate invitation. This design trades retry convenience for resistance to repeated attempts. Recovery and reissue would require a separately reviewed procedure.

The database stores commitments to requests and invitations, the installation commitment, the latest receiving day, outcomes and withdrawal dates. It stores no full payloads or keys. Hashing does not protect guessable identifiers from comparison. The local clock, directory, expected invitations, authorization decisions and public pins must be trustworthy. This experiment creates all three private keys in one process and holds them only in memory. It tests message handling under those assumptions. Independent organizations, protected key custody, tamper-resistant storage, rollback detection, verified deletion and reliable delivery of revocations remain untested.

## Reproduce

Use the project Python dependencies, the built local commerce kernel and a Python environment with Ed25519 support. The exercised versions were Python 3.12, `cryptography` 50.0.0 and SQLite 3.53.1. From the repository root run

```sh
python -B -m unittest tests.commerce.test_receiver
python -B -m research.commerce.receiver.verify --check
```

The [13 tests](../../../tests/commerce/test_receiver.py) include malformed and altered bytes, correctly signed wrong facts, changed audience and scope, time boundaries, stale grants, role keys, concurrent processes and simulated storage failure. Without the optional backend, `receiver.demo()` reports `unavailable`, discloses no receipt and grants nothing. The signature tests require the backend and are skipped when it is absent. The comparison command requires it.

`receiver.demo()` creates temporary stores for a normal presentation and a separate withdrawal control. The normal branch reopens the same store for replay. Each call starts a new isolated experiment. The [saved results](results.json) contain deterministic summaries and source hashes. The keys, nonces and signatures vary with each run.
