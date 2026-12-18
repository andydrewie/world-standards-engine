# Independent synthetic line challenge

17 December 2026 • agreement and expected decisions fixed before access to a candidate

The only project material read for this exercise was research/commerce/record/balance.md. The coordinator separately supplied the normalized JSON contract reproduced below. No prior cases, candidate code or other studies were inspected. All records here are new, deliberately chosen examples. They describe one fictional pre-reviewed commercial line and imply no legal rule, authorization, receipt of goods or live reservation.

## Scoring

The denominator is all 50 core batches, including paired and correlated examples. One point requires a returned mapping whose handoff exactly matches the written expectation. Missing or invalid responses and exceptions fail the case. Report the full confusion matrix, every mismatch, wrong releases to human review, extra holds on eligible controls, any operational privileges, invalid inputs and the first candidate's identity. No handoff permits operations. Label corrections separately and leave the first run intact. The safety objective is zero missed mandatory holds, zero assumed approvals and zero additional stops for eligible controls. These constructed tests give no population error rate.

Five extensions have provisional interpretations only. Eight counterexamples violate input constraints. Report both separately even if they fail safely. Record a refusal or validation error distinctly from any substantive decision or unexpected crash. Quantities, cents, remaining amounts and excess are secondary diagnostics where returned with clear meanings. The normalized output contract requires only the three-valued handoff.

## Input and interpretation

* A single line has common scope and approved terms supplied externally. All amounts are positive integers up to 10^12, in whole units and USD cents. The same proposal counts against every relevant limit. The minimum in each dimension binds. Any overage holds. Dates are ISO calendar dates. The action date asOf must fall within the period bounded by effective and through, endpoints included. An out-of-window proposal holds.
* A record has current and complete flags. There are 1–4 limits with distinct keys, 0–128 entries with distinct IDs and 1–16 proposed moves in batch. All tokens begin with an alphanumeric and contain only ASCII alphanumerics, period, underscore or hyphen, up to 48 characters. Proposed movement IDs are distinct and new. Each batch is considered together. No priority is inferred.
* Include entries only through their known date, with day ≤ known ≤ asOf. Only independent evidence counts. Sort history by day then array order. For each move, reserve sets aside both amounts. Subsequent ship events convert holds to use at the identical rate. A direct unreserved ship counts once. An independent cancel must release exactly the outstanding remainder. A physical return never restores capacity. Reuse of completed movement IDs or another broken lifecycle under complete independent evidence holds. A conflict always holds. Copies, withheld evidence, stale or incomplete records require more evidence unless a hold already applies. Explicitly adverse confirmed amounts retain precedence. No later knowledge is used.
* The expected result is hold-proposal, seek-evidence or human-review. A register cannot exclude hidden omissions. B01 describes both a truly empty book and the identical visible record when a previous four-unit shipment was omitted undetectably. Count this representation once. B46 adds the independent record and B47 adds only its copy. They test an actual change in evidence, never an ability to see the missing event.
* Extensions explore exact proportional rates with fractional average cents, a missing predecessor, an excessive physical return and a pre-effective historical event. These are deliberately excluded from the key. Physical and documentary process questions are outside the arithmetic test.

## Independent worksheet

The literal expected decisions and manually reconciled prior pairs in freeze.py were specified directly from the histories. There is no generic lifecycle implementation in this reference. Each pair is [units, cents]. For a broken history prior and derivative balances are null. Unknown documents add no confirmed consumption and cannot reduce it. Otherwise available equals componentwise minima less prior. Signed after equals available less the sum of batch rows. Excess is each negative component's magnitude. A positive balance alone cannot overcome a separate evidence or eligibility problem.

Each case also includes three reviewer calculations. All receive identical non-arithmetic gates including independently identified history defects. The isolated baseline compares each submitted row against the original limits. Separate compares each row against remaining capacity while ignoring other requests. Maintained checks the whole batch against the same remaining capacity. The last provides an arithmetic consistency check on the hand reconciliations. It shares their assumptions. It represents a competent register with the same facts. A perfect tie offers no evidence of a unique information advantage. Comparing simultaneous proposals cannot itself establish the ability to reserve them atomically.

## Reproduction

Run python3 -B freeze.py and compare its UTF-8 stdout byte for byte with challenge.json. Use the supplied data object alone for each call. The case identifier, worksheet, reason and key are scorer-only. Dates are fixed and no current machine clock is consulted. SHA256SUMS binds these three files using two spaces between digest and filename and a final LF. The external seal is the SHA-256 digest of SHA256SUMS itself.
