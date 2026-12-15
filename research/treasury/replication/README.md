# Reproduce the independent treasury challenges

A reviewer can now inspect both calls behind an incorrect referral, reconstruct the inputs and score the same cases again. The case authors were machine reviewers. They worked with fictional payment records and an invented buyer policy. A referral only sends the proposal to a person. None of these results authorizes a payment.

## Check the historical record

From the repository root, use Python 3.12 and its standard library. This check reads the archived results without executing the evaluator.

~~~sh
python -m research.treasury.replication.verify
~~~

[The verifier](verify.py) checks the [file hashes](SHA256SUMS), scores the captured replies against the existing frozen expectations and compares the results with the published reports. A successful check reproduces the original failures too. It can detect inconsistent evidence. It cannot authenticate a party or establish that the recorded source files were the ones actually running.

| Study | Observations to inspect | What changed |
|---|---|---|
| [79 original requests](../challenge/README.md) | [Router](records/route.json.xz) and [buyer interface](records/treasury.json.xz), two captures each | Both interfaces matched 79/79 handoffs and 73/79 full judgments. The [later reading](../challenge/corrigendum.json) resolves six differences about time, minimum excess and evidence reuse. Keep both scores. |
| [14 replacement histories](../challenge/continuity.md) | [Before and after](records/continuity.json.xz) | Nine of 13 ineligible histories reached referral. Omitting a denial from the next file could remove it. The repair rejected each of the nine inconsistent histories and retained legitimate withdrawals. |
| [66 buyer cases](../crosscheck/README.md) | [51 main](records/main.json.xz) and [15 role cases](records/roles.json.xz) | Eight of 47 ineligible requests reached referral. One of 29 mandatory reasons disappeared. After correction all 66 cases matched. |
| [40 transfers](../receiver/README.md) | [Receiver comparisons](records/receiver.json.xz), [first replies](records/first-responses.json.gz) and [revised replies](records/revised-responses.json.gz) | The first run accepted a malformed statement and referred a case with a placeholder custodian. The repeat rejected both. |

The counts overlap. Repeated calls and supplementary comparisons do not enlarge the samples. A zero denominator means there were no observations. No staff effort, adoption or field accuracy was measured.

### Inspect two discrepancies

In buyer case `x05`, cash was already one cent below the minimum. Even zero additional spending would leave a deficit. The early evaluator kept the immediate hold but lost the stress shortfall when the expense schedule was missing. Compare `x07`, where cash equals the minimum and the missing schedule leaves stress unresolved.

In transfer `r35`, the receiver accepted `na` as a distinct custodian. In `r34`, it treated a supplied JSON `null` as an absent statement. A typed Python `None` loses that distinction. The reviewer therefore compared the file through the CLI and application handler, with a direct function comparison on the other 39 cases.

~~~sh
python - <<'PY'
from research.treasury.replication.verify import RECORDS, read
buyer = read(RECORDS / "main.json.xz")
receiver = read(RECORDS / "receiver.json.xz")
for run in ("first", "revised"):
    x05 = next(r for r in buyer[run]["results"] if r["id"].startswith("x05-"))
    print(run, x05["id"], x05["observed"]["blocking"], x05["differences"])
    replies = read(RECORDS / f"{run}-responses.json.gz")
    for row in receiver[run]["results"]:
        if row["id"] in {"r34", "r35"}:
            reply = replies[row["hashes"]["api"]]
            print(run, row["id"], reply.get("handoff"), reply.get("error"))
PY
~~~

### What the build fingerprints reveal

In the first role run, `a15` changed between calls. The only differences were the party module fingerprint and the enclosing digest. An edit to an imported file can change the source hash while an existing process still runs the old code. The first run scored 11/15. An isolated rerun on the same revision reproduced all first replies and scored 12/15. The corrected version scored 15/15. The [decision record](../decisions.md) and [live edit tests](../../../tests/atlas/test_treasury_receiver.py) explain the response. Keep the checkout fixed and restart the evaluator after source changes.

Each XZ file contains one UTF-8 JSON object. The router, buyer interface and continuity entries use the capture names in [the reports](../challenge/evidence/). Their canonical digests match those reports. Buyer and transfer entries have `before` and `after` fingerprints and per-case `results`. Buyer entries also retain both `responses`. The buyer label `archived` denotes the isolated replay of the original code. Transfer entries refer to [first](records/first-saved.json.gz) and [revised](records/revised-saved.json.gz) saved payments by case name and to replies by canonical SHA-256. The gzip files contain JSON. All payment, account and employee identifiers in these records are synthetic.

## Run the current evaluator

Use a Git checkout and the [project environment](../../../docs/REPOSITORY_SETUP.md) with all three Lean binaries built. Run from the repository root.

~~~sh
python -m research.treasury.replication.verify --live
python -m unittest tests.atlas.test_treasury_challenge -v
~~~

The [live runner](rerun.py) stages the original [main](methods/prepare_main.py), [role](methods/prepare_roles.py) and [transfer](methods/prepare_receiver.py) builders in temporary directories. It compares the regenerated cases with the public freezes before invoking the [buyer](methods/replay.py) and [transfer](methods/evaluate.py) drivers. The role builder uses the native record constructor to renew the underlying declarations. The other two builders use only the standard library. New timestamps vary. The original transfer freeze predates the addition of `savedPayment` to the schema. The runner checks the old and new schema fingerprints separately. It leaves the original judgments intact. The separate unit test runs the original 79 requests on both interfaces and the 14 histories.

Three supplemental checks reuse the transfer data.

- [Read back the dated payment](methods/identity.py). All nine [fields](records/payment-expected.json) matched on each of the 26 returned transfers, [234 comparisons](records/dated-results.json). In `r13` the earlier cutoff still showed USD 25,000 despite the later increase. In `r18` the saved amount remained USD 50,000 despite a statement for a lower amount.
- [Vary missing amounts](methods/boundaries.py). An unknown limit or earlier balance left the comparison open. When the advance alone exceeded the limit by one cent, the lower bound still required a hold. [All three readbacks](records/boundary-results.json) matched.
- [Present an old receipt](methods/rollover.py). The replacement evaluator [rejected all 14 earlier receipts](records/rollover-results.json) before using the statement. Exact replay cannot establish that a register is current, that custody was independent or that the supplier controls the account. Those questions require separate evidence.
