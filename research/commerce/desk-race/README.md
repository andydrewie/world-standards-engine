# Two reviewers, one remaining balance

**Private synthetic machine trial · 17 December 2026** · [繁體中文](README.zh-Hant.md) · [Source protocol](../record/concurrency.md) · [Independent lock](protocol.md) · [Frozen decisions](lock.json)

**A current register made the difference.** In each run WSE and an independently programmed single-writer worksheet agreed on all 93 distinct requests in their actual inclusion order. Reading the opening alone missed 25 required holds on the first run and 26 on the second. The first scorer failed, and a strict exception check failed on both runs. No test conferred power to authorize, publish or execute anything.

## How the order changes value

An exporter has 800 devices and USD 4 million of reviewed room remaining. The three proposed files concern different devices. Each fits separately. The prices below are invented payoffs from preserving the opportunity for a human decision. Assume they are additive and independent.

| Filing | Devices | Holder allocation | Conditional benefit |
| --- | ---: | ---: | ---: |
| stock | 800 | $4,000,000 | $600 |
| sample | 1 | $5,000 | $450 |
| series | 799 | $3,995,000 | $900 |

The first two are submitted concurrently in the `contested` test. The third follows. In the [first capture](first.jsonl), the sample entered first. The large stock order was held. The series then fit exactly. The resulting USD 1,350 matches the highest feasible benefit across all eight simultaneous subsets. In the [replay](replay.jsonl) of the **same program**, the stock order won and both others were held. The difference is **USD 750**, with exactly the same total admitted units and cents. Two fixed serial orders reproduce the two possibilities. Their payoffs cannot be added. Assuming every favorable stale reading could be combined would propose 1,600 units against 800 and USD 8 million against USD 4 million.

A lock serializes conflicting submissions. It cannot tell who should go first. If timing and rights permit joint review, compare feasible combinations before assigning priority. Actual prices, dependencies, decision deadlines and priority authority would need separate evidence.

## Decisions, refusals and timing

One fresh local SQLite file per group. The [generator](stimuli.py) covers grant and internal limits, exact fits, one-unit and one-cent overruns, prior shipments replacing reservations, cancellations and returns, hidden or expired opinions, a record arriving on the cutoff, a refusal, another scope, overlapping serial intervals, repeated invoices and a batch whose last member fails. A stop or an unresolved question consumes nothing. All debits are simulated demands pending a separate human decision.

| Measure | First | Same build, revised scorer |
| --- | ---: | ---: |
| Authorized synthetic manifests | 32 | 32 |
| Calls, including 20 exact retries | 113 | 113 |
| Distinct requests within manifests | 93 | 93 |
| WSE and ordered worksheet, refer / hold / inquire | 52 / 34 / 7 | 51 / 35 / 7 |
| Opening-only comparison, refer / hold / inquire | 76 / 9 / 8 | 76 / 9 / 8 |
| Opening-only referrals that require a hold | 24 | 25 |
| Opening-only inquiry that requires a hold | 1 | 1 |
| Correctly refused malformed or incompatible manifests | 15 / 15 | 15 / 15 |
| Integrity probes refused with the exact prespecified exception classes | 7 / 8 attempted | 10 / 11 attempted |

The [worksheet](workbook.py) reads the same packets. It checks each varied field independently, uses a running sum, compares inclusive serial endpoints, and updates only after an eligible filing. It assumes unchanged facts from the common seed. It does not call WSE to decide or assign an order. The stale comparator also handles a duplicated invoice inside one submission and counts each retry once, but it never updates the opening. The latter models a stale view. No screen or human operator was timed.

For example, `cent-only` leaves 280,000,017 cents after the first proposal. A 480-unit request for one cent more fails. Replacing it with a request for exactly that amount succeeds. In `internal-units`, an unanswered valuation remains open even when a consumed internal limit separately forces a hold. In `batch-last-repeats`, the last member repeats a prior order. A corrected batch can still use all the room the failed attempt would have occupied.

The [supplemental portfolio calculation](statistics_check.py) combines the stale referrals by docket. Eleven exceed an amount or quantity limit alone, nine repeat an identifier or overlap serials alone, one does both and eleven do neither. No ordered worksheet portfolio exceeds either limit or repeats the checked identities. These altered and repeated scenarios are dependent. They cannot estimate real incident rates.

Nine waves had overlapping call intervals in each run, with 22 calls in separate forked processes per run. The other 91 calls ran singly. First-run median times were 544 ms for grouped calls and 373 ms for single calls. In the replay they were 540 and 390 ms. These monotonic intervals include input preparation and assessment under different journal sizes. They measure neither production latency nor a speed advantage. The trial froze 43 possible first-inclusion sequences across the 32 groups. Only `contested` and `endpoint` changed sequence between captures. The latter swapped two compatible requests.

## Failures retained

1. I compared entire audit envelopes with and without a separately supplied head. All 32 first comparisons failed. A [separate serial reconstruction](audit_first.py) regenerated both saved fingerprints and every original receipt in each observed order. [Only the external-comparison marker changed](diagnosis.json). The [second collector](collector2.py) checks this marker separately, verifies receipt contents and predecessor links and compares the rest. The candidate and frozen keys did not change.
2. My [first collector](collector.py) did not forward a keyword argument to a refusal check. It stopped before testing the older head and edited data. The second collector completed both. The original TypeError remains visible.
3. Trying to initialize an occupied file raises `FileExistsError`. The protocol specified only `ValueError` or `RuntimeError`. This leaves **one strict failure**. The file and prior decisions were preserved. All eleven attempted operations on the second run were refused without an extra debit.

On the replay a worker interrupted while waiting on an external write lock left no entry. Another exited immediately after commit without reporting back. Retrying produced the original receipt and a single debit. A one-byte edit to the recorded head passed SQLite's physical integrity check and was rejected on audit and submission. An old, internally consistent copy passed without an independent latest head and failed with it. No test covered arbitrary power loss, a sustained lock timeout, two independently operated databases or a custodian able to replace every reference.

## Reproduce locally

The same machine assessor wrote the generator, worksheet and answer key. It knew the design and earlier single-batch rules before the freeze. The [lock](lock.json) was made against `ea83762` before inspecting or running the candidate. The scorer and its correction followed the lock. This is a code-level comparison using synthetic evidence and no practitioner review. Ordinary transactional software can also impose a single inclusion order.

Run from the repository root with its Python dependencies. The short check regenerates cases, compares the saved decisions to the keys and requires the documented failures to remain visible. It makes no submissions.

~~~sh
trial=research/commerce/desk-race
python -B "$trial/verify.py"
python -B "$trial/statistics_check.py"
~~~

For a fresh machine run, use the local development history, Python 3.12 on Linux with process forking and SQLite strict tables, and the existing Lean commerce build. The exercises create and remove private temporary databases. Choose a new output filename with `--save` if you want a separate capture. Existing files are never overwritten by that option.

~~~sh
revision=f77cc853ef74195d57ad7c6ae4ecc891541816f1
python -B "$trial/challenge.py"
python -B "$trial/replay.py" --revision "$revision"
python -B "$trial/audit_first.py"
~~~

Use `run.py` with the same revision to reproduce the first assessor's errors. Use `replay.py --live` for the current checkout. Read the reported errors even on successful process exit. New process order, timings, temporary paths and receipt digests can vary. The [evidence fingerprints](sha256.txt) protect comparisons only when the reference itself is independently held.
