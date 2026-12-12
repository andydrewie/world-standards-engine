# Would a proposal team bring a second case?

Compare one production change prepared two ways. The first outcome worth seeking is a reviewer who can explain why a commitment needs to wait, who can resolve it and what changed. The next is a team that voluntarily brings a different proposal. **There is no company-use evidence in this kit.** The two text files and [worked comparison](example.json) are invented, including the times and answers. No company or individual is enrolled.

## Rehearse offline

From the repository root with Python 3.12, run

~~~sh
python -m research.commitment.pilot.score research/commitment/pilot/example.json --freeze
python -m research.commitment.pilot.score research/commitment/pilot/example.json
python -m unittest discover -s research/commitment/pilot
~~~

The [first packet](initial.txt) calls for three issues in the meeting brief. Reconcile the roster, resolve the shift dispute and obtain buyer consent. The fictitious process involves no onward licence. Power is supported. The funding issue remains disputed. The [second packet](change.txt) affects only roster and shift. Both need another look even if the new evidence resolves them.

In the exercise, the usual brief misses buyer consent and raises an incorrect licence warning. The assisted brief catches all three but takes **23 extra person-minutes** to prepare. Its funding warning cannot yet be scored. The assisted revision takes four fewer person-minutes. The comparison tells a reviewer where to ask questions. It says nothing about actual performance.

## Run a paired review

Try the same recurring change with up to three willing teams initially. Keep a separate record for each case and report every attempted pair, including incomplete cases and withdrawals. Even three completed pairs cannot establish a market or a productivity multiplier.

1. **Agree on the work.** Ask the preparer and reviewer to reconstruct the last difficult proposal. What came back, which objection held it up, which late fact caused rework, what already worked well and what must the existing board portal retain? Record the question, alternatives, affected stakeholders, agreed stop conditions and exact handoff. Include the eventual reviewer and owners for conditions after a decision.
2. **Protect the packet.** Obtain organizational permission covering purpose, processing, sanitization, rights, retention and deletion. Use only approved anonymized material in an approved isolated environment. Keep all records, identity keys, reviews and permissions outside this repository. Never upload them to the public reader. If the research app is unsuitable, use fabricated examples. Preserve existing authorization and safety controls.
3. **Freeze the comparison.** For a historical replay a custodian prepares two dated packets. Include only material actually available by the initial cutoff. Withhold the later change and the outcome. Two independent reviewers settle the reference questions from that first packet before seeing the change, then identify what the change should reopen. Record disagreement as unknown. Preserve dated reasons and receipts in the local adjudication file. Keep the reference answers hidden from preparers.
4. **Run both paths.** Give comparable, separate preparers the same initial packet, deadline and existing controls. Assign the assisted path by lot where feasible. Save the original outputs before disclosing the change to both. Include intake, checking, corrections and training overhead in staff effort. Keep an activity log. Record a recommendation, challenges, exact simulated resolution, conditions and later review separately. Test whether a reviewer can locate each change and its consequence in the revised brief. Note staff, order and learning effects.
5. **Review blind.** Remove method labels from both sets of briefs. Match each concrete warning and reopening to one issue ID. Record additional observations under new IDs so they surface for review. Ask a blinded reader to identify the alternatives and explain the decisive difference. Preserve dissent. Investigate every material miss, false reassurance and unexpected warning before any reliance. Preserve the original locked comparison if new evidence requires a correction.
6. **Check return use.** Agree on a follow-up date in advance. Distinguish positive feedback, a request and actual delivery of another authorized case. Ask who will sponsor the next review, provide staff and permit access. Record budget separately. Verify these facts directly and preserve a declined or unanswered invitation in the private log. Never treat a demo, repeated run, different version of the same case or supplied ID as evidence of adoption.

## Record the pair

Copy [template.json](template.json) outside the checkout. See [example.json](example.json) for field shapes. Use opaque local IDs of 1–48 ASCII letters, digits, underscores or hyphens. Do not put names or source text in this file.

- **Reference.** Set `kind` to `synthetic` or `authorized`. Provide case ID, permission and adjudication references and one disputed issue ID. Under `issues`, `required` means the initial brief should flag an unresolved material prerequisite. `affected` means the second packet requires reconsideration. Use true, false or null independently. Maintain the complete register, including unaffected controls.
- **Time.** Use dates in the same declared local time zone. Each `additions` entry gives a document's first **known** date and SHA-256 of the shared sanitized bytes. Record corrections as new documents. The later packet adds to the initial one. The scorer accepts two distinct daily cutoffs. Same-day event ordering requires separate review.
- **Lock.** Run the first command above on your file with only the reference completed. Keep the printed `reference` digest separately with the dated independent review. Have each preparer confirm the packet against the manifest and record the corresponding `initial` and `change` receipts in their arm. Score the completed file with `python -m research.commitment.pilot.score FILE --expect DIGEST` using that retained digest. The scorer checks declared knowledge windows, reference consistency and matching manifest receipts. It cannot inspect external files, authenticate permission or detect that someone saw later information.
- **Observations.** Supply arrays of distinct IDs for initial `warnings` and later `reopened`. An empty array records an observed absence. Leave incomplete cases unscored. Use total person-minutes for preparation and revision, elapsed minutes from the same dispute prompt to documented resolution for `resolvedMinutes`, and null if unresolved or unmeasured. Set `clarity` to `clear` only if the reader can explain the alternatives and key trade-off, `unclear` for an unsuccessful attempt or null if untested.
- **Results.** For each arm and stage, `foundOfRequired` shows hits over adjudicated positives. `incorrectOfAdjudicatedReports` shows false reports over all reports with settled answers. Pairs are integer numerators and denominators. A zero denominator means unavailable. Disputed and out-of-register reports stay visible and unscored. Investigate them separately. Retain counts by issue alongside time and clarity.
- **Follow-up.** Record local references to documented commitments or leave them null. Use the different proposal's case ID for `secondPacket`. The synthetic report suppresses follow-up. In an authorized comparison the tool only indicates whether references were supplied. It never certifies those signals.
