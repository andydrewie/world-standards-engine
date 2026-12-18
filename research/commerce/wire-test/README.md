# 59 minutes left on the clock, one minute too late for the wire

[繁體中文](zh-Hant.md) · [Design](design.md) · [Register](register.csv) · [Notice and authority](notice.md) · [Replay](replay.md)

A fictional lender must wire by 1 p.m. New York time. Suppose its first irreversible action was the noon wire and the separate report reaches the desk at 1:10. At 12:01 a credible insurance objection reaches the reviewer. **The desk has 59 minutes until the contractual deadline. It has already missed the wire by one minute.** At that moment the reviewer cannot tell whether the transfer occurred. Escalate the objection. Keep actual settlement unknown until a permitted report arrives. Lender funding, agent receipt, credit to the borrower and a right to suspend are separate questions.

## With only the date, no rule can always tell

Keep the lender's narrow supporting file complete. Compare two wire times, noon and 1 p.m. For each, vary only when one adverse review reaches the lender. It arrives one minute before, in the same minute, one minute later, with no reliable minute, or without review access. Record five observations per history. Receipt in the query minute counts for the desk. Only a strictly earlier minute passes the separate retrospective timing test. All cases and times are invented.

| At the last whole minute before the wire, ten histories | Correct routes | Missed holds | Extra holds | Evidence requests |
| --- | ---: | ---: | ---: | ---: |
| Maintained register with authorized times | 10 | 0 | 0 | 0 |
| Candidate, same inputs | 10 | 0 | 0 | 0 |
| Assume all accessible June 4 information already known | 4 | 0 | 6 | 0 |
| Withhold all June 4 information until timing established | 0 | 2 | 0 | 10 |

The two extreme date-only policies remove **all** June 4 observation times, including confirmation of favorable evidence. The conservative version asks for evidence on every file. Its two missed hold labels do not imply funds were released. Treating everything as known also prematurely claims ten settlement reports. Across all 50 observations, the two date-only approaches agree on 34 and zero routes respectively.

Even using the best date-only rule cannot fully repair this. At 11:59 the one-minute-early objection demands a hold. The simultaneous and late objections are still unseen. Removing times makes their day-level records identical. The date-only objection shares that record too. One common decision must miss at least one of those four. At 12:59 the same argument applies to the second group. The two private files remain separate. **At least two errors in ten are unavoidable for any deterministic date-only classifier on these histories.** Returning every file to human review attains that numerical bound by missing both holds. These designed counts have no population interpretation.

## What could have reached the agent?

Of ten histories, two warnings reach the reviewer strictly early, two tie and two are late. Two have an unknown minute and two remain private. Assume for a separate time test that the specified wire is also the latest useful action boundary. Count whole minutes from warning to effective receipt by the agent, including review, authorization and transmission. The actual legal cutoff may be earlier or different.

| Assumed total elapsed minutes | Before 1 p.m. among six timed alerts | Strictly before actual wire among six | If both date-only times were later established |
| --- | ---: | ---: | ---: |
| 0 | 4 | 2 | 2–4 |
| 1 | 3 | 0 | 0–2 |
| 2 | 3 | 0 | 0–2 |

A one-minute delay turns both original strict positives into ties. Moving the useful boundary one minute earlier also erases both, even at zero elapsed minutes. The [post hoc calculation](lag.json) checks each possible whole minute of the day for each unplaced observation. Both endpoints are feasible with independent assignments. Until those times are verified, neither unplaced file qualifies. Private information stays excluded. Zero elapsed whole minutes is an optimistic convention. No authorization, filing, effective objection, actual prevention or monetary benefit was observed.

## How the files scored

The [predeclared challenge](cases.jsonl) adds 47 terms and visibility controls to the 50 observations and includes 14 malformed files. On the 97 valid readings both the independently programmed conventional worksheet and the candidate matched all 45 holds, 8 inquiries and 44 referrals. Both matched balances, signed minutes left and settlement knowledge. The same visible material produced stable reports in 26 repeated views across 71 distinct groups. No tested result granted authority. Both rejected all 14 malformed records. The author of the manual key also constructed the conventional register.

**A separate failure remains in the record.** After dispatching the locked run, I found that the first implementation accepted 160 timed receipts and rejected valid sets of 161 and 200. The two underlying lists together permit 160 evidence records and 40 supplemental statements. The [first run](edge-first.json) and [corrected run](edge-fixed.json) are preserved. All three sizes now pass. The original 111 outcomes were unchanged. The first score predates this additional boundary test.

The demonstrated gain comes from knowing what could be reviewed when. A conventional register had the same result. The comparison establishes no faster intervention, additional right or commercial advantage for a shared network. For a buyer, verify the earliest reversible cutoff, who had access, who could sign and how quickly effective delivery could be established before pricing timelier evidence.
