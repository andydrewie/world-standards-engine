# Replay a supplier review

[Use the local editor](../../docs/TREASURY.md) · [Request](../../cases/treasury/limit.json) → [Retained result](limit.json) · [Separate register statement](../../cases/treasury/register.json) · [JSON Schema](../../docs/treasury-v1.json) · [Challenge results](../../research/treasury/README.md)

The simulated advance is on hold on 16 December. On the following day a receiver must obtain a current file. The original result remains a record of what was known.

## Run from the repository root

Use this candidate with Python 3.12, Bash and [Elan](../../docs/REPOSITORY_SETUP.md#run-a-reviewed-checkout). The wrapper prepares the environment and builds the three Lean executables. Use a fresh temporary directory and keep the trusted input separate.

~~~sh
out=$(mktemp -d)
scripts/review --treasury cases/treasury/limit.json > "$out/decision.json"
scripts/review --treasury cases/treasury/limit.json --verify "$out/decision.json"
. .venv/bin/activate
python -m wse.treasury_recheck cases/treasury/limit.json "$out/decision.json" --on 2026-12-16 --statement cases/treasury/register.json
python -m wse.treasury_recheck cases/treasury/limit.json "$out/decision.json" --on 2026-12-17 --statement cases/treasury/register.json
python -m wse.treasury_recheck cases/treasury/limit.json "$out/decision.json" --on 2026-12-16
python -m wse.treasury --example change | python -m wse.treasury -
~~~

`--verify` requires the complete result to match a fresh run. The receiver additionally checks the independently supplied statement. Expect `hold-proposal`, `reassess` and `reassess` respectively from the three receiver commands. The last command asks for fresh evidence after a payee change. Use `--example` to write a request before evaluation.

| Example | Dated status | Handoff for that file | Why |
|---|---|---|---|
| `initial` | `human-review` | `human-review` | Original terms, twelve supported native questions plus the supplemental buyer checks |
| `change` | `investigate` | `seek-evidence` | Only five original conditions still have support for the new payee |
| `limit` | `hold` | `hold-proposal` | Gross exposure exceeds the ceiling by USD 10,000 |
| `renewed` | `human-review` | `human-review` | Evidence was supplied for the changed instruction at the original amount |
| `conflict` | `hold` | `hold-proposal` | The supplied opinions dispute whether payment discharges the debt |
| `withdrawn` | `investigate` | `seek-evidence` | The account confirmation was withdrawn |

## Local exchange

The local web server serves a same-origin editor at `/treasury/`. Submit a UTF-8 JSON object to `POST /api/treasury` with content type `application/json` and the loopback origin. The [request](../../cases/treasury/limit.json) and full [result](limit.json) use `treasury-request/1` and `treasury-result/1`. The original eight [workflow routes](../../docs/ROUTE.md) are unchanged. The separate `/api/treasury-lab` and `/api/treasury-open` endpoints support the editor. They can create branches of the fictional file.

- The request wraps a native advance packet, a dated list of buyer dossiers, a profile and a register claim. Each new dossier preserves the prior reference. Do not trim later records to recover an earlier view. Use one record date per dossier revision. Enter all currency amounts as whole USD cents. Encode unknown quantities explicitly where allowed.
- Use the **outer `handoff`** to identify the next action on this submission. Read `status` as the dated answer. An inner `base` result is limited to the original conditions. `blocking`, `open` and `manualSources` identify unresolved matters. `checks` adds the buyer's structured evidence. `followUp.matters` groups related requests by task while keeping every reason. Historical matters are for reference. Review the corresponding evidence before reusing any work.
- The recipient at `/treasury/receive.html` sends `POST /api/treasury-recheck`. Send `op` equal to `receive`, a date `on` in YYYY-MM-DD, and the three original UTF-8 JSON documents as strings in `request`, `saved` and `statement`. A missing statement uses JSON `null` in the envelope. A file containing the four characters `null` is invalid. The separate statement uses `treasury-register/1`. Each document is strictly decoded. Preserve duplicate keys for rejection.
- The `treasury-recheck/1` response carries the dated payment in `savedPayment`, the saved and current handoffs, unchanged restrictions, the reasons for reassessment and identifying hashes. Even a valid referral cannot authorize action. All permissions remain false. Never fall back to an earlier answer on timeout, unknown version, malformed data, missing build, unexpected rights or failed comparison.
- The request limit is 2 MiB, saved result 16 MiB and separate statement 16 KiB. The server also limits the full encoded envelope to 24 MiB. The CLI writes results to standard output and errors to standard error. Exit 2 denotes rejected input or comparison, 1 denotes unavailable engine and 0 denotes a completed evaluation, which may still be a hold or reassessment.

## Three integrity questions

**Does it have the expected shape?** The [schema](../../docs/treasury-v1.json) checks the exchange and closed outer fields. Only the runtime checks sequencing, buyer-specific terms, source rules, nested native records, claims, hashes and arithmetic completely. Strict input rejects floats, duplicate members and non-finite numbers. A schema pass alone carries no conclusion.

**Can this installation reproduce it?** The canonical bytes are the UTF-8 encoding of Python JSON with sorted keys, unchanged string content, no ASCII escaping and no extra spaces. The `digest` covers its object excluding that one field. The file identity covers the profile, complete packet and dossiers. The request includes the cutoff and register declaration as well. The rendered JSON file may have whitespace, so its byte hash differs from the canonical digest. Three compiled executable hashes and the installed module hashes bind this review to the build. A new build can produce different bytes. Recreate the exercise on the new installation, preserve both receipts and investigate differences. Never edit a reference digest to force a match. The [test](../../tests/atlas/test_treasury_api.py) separately compares substantive content across compiler outputs. This test cannot make an old receipt usable.

**Can the institution rely on the statement?** The authenticated appointment of the custodian, active file, trusted date, independently obtained evidence, materiality, legal applicability and decision authority remain external. A digest alone cannot answer any of these questions. The [receiver challenge](../../research/treasury/receiver/README.md) includes examples deliberately exposing that boundary.

The case uses fictional accounts and people. The original film, public site, pilot paperwork and actual authorizations sit outside this interface.
