# Usability review of the supplier handoff

**Task.** The first reviewer is unavailable. Can a colleague identify which payment is under review, the binding restriction, the evidence that survives, the next owner and whether the saved result still applies? The exercise used fictional records and bilingual local Chromium. It included source inspection, automated journeys, a separate machine review and inspection of captured layouts. No human participant or production bank system was involved.

## Findings and corrections

| Priority | Earlier observation | Accepted behavior on the tested paths |
|---|---|---|
| Stop | From the original request, flag a new revision and return to the previous view. An old referral became current again. | Date navigation reuses the current reference. A register warning cannot be undone by returning to an older day. |
| Stop | An invalid file left the prior action and exports visible. A visual repair still left the prior referral in a live status announcement. | Selection, loading and errors no longer offer the old answer. The accessibility tree drops the old referral. Deliberate recovery restores the prior state. Draft errors return to a draft. |
| High | A disagreement with zero open questions appeared to be awaiting authorization. | Show the hold and both conflicting records. The stale view calls for reassessment. A request for additional authorization does not resolve either problem. |
| High | The first payment identifiers appeared over 1,500 pixels into a narrow page. | The first result now includes payee, account token, instruction and due date. In one independent 320 px replay they ended within 734 px. The receiver repeats the exact identifiers from the cutoff. |
| High | Keyboard focus fell back to the document after review. | Remove the inert state before focusing the labeled result. The independent check observed a 3 px focus outline. |
| Medium | The mobile print label split a word across three lines and a missing arrow glyph rendered as a box. | File actions wrap as whole buttons and the link uses an inline vector. All three actions were 44 px high on the reviewed narrow layouts. |

## Evidence and limits

The [test](../../tests/treasury/check_ui.py) drives the local chooser, six fictional scenarios, three alternatives, cent-level edits, evidence changes, history, rejected imports, recovery, export comparison and the second reviewer's desk. Run it from the project environment with Playwright and Chromium installed.

~~~sh
python -m tests.treasury.check_ui --captures "$(mktemp -d)"
PYTHONPATH=. python docs/media/treasury-flow/check.py
~~~

The final captured pass used English and Traditional Chinese at 320, 390, 768 and 1,366 CSS pixels. Across eight combinations the runner made 120 layout assertions and counted 168 local review requests. The wider set of actions ran at 390 and 1,366. At 320 and 768 it checked the editor tabs, opened all details, checked file actions and compared both receiver dates. No view exceeded the one-pixel tolerance. No off-origin request was attempted by the tested pages. This is a browser observation, not a network audit of the host.

The independent reviewer checked the Chromium accessibility tree, keyboard operation, rejection and dated navigation in both languages. Further work includes physical phones, VoiceOver, a second browser engine, large text, OS-specific date and file controls, and a real handoff under time pressure. Correct geometry cannot show whether a reviewer understands the result. The [pilot](README.md#the-next-test) measures that separately.

## An additional failure on changing language

On commit `d6026da`, the reviewer could select the increased advance while viewing a prior referral. A language switch discarded the unreviewed file and put the old referral back on screen and in the accessibility tree. We reproduced that transition in both directions at widths of 320 and 1366 CSS pixels. It did not alter the underlying evaluation. A receiver could nonetheless misread the old instruction. In a separate check the native file picker shortened two filenames until only part of the distinguishing text was visible.

A keyboard and axe-core 4.10.3 audit of 48 local and offline views found three additional presentation issues. Some supporting panels appeared as nested complementary landmarks, the receiving page skipped a heading level and the offline reader left its brand outside a landmark. These were best-practice flags. Some colors required manual inspection. Passing automated checks alone cannot establish accessibility.

### Additional conditions set before the repair

1. Switch languages twice after choosing a new file. Preserve the selected bytes and show the full name as text. Keep the prior summary, exports and live instruction out of view and out of the accessibility tree. Require an explicit return or successful evaluation before bringing a decision back. Prevent tab, scenario and earlier-term controls from replacing the file silently.
2. Check the next desk after changing languages. Preserve the three file selections and the date. Clearing a selection removes its displayed name and invalidates any comparison. A name is a local aid only. File names never become evidence or enter the decision request.
3. Retest the heading order, landmarks, keyboard focus, mobile widths and both languages. Check the same submitted bytes with the local evaluator. A different, missing or rejected record must never revive the previous instruction.
4. Keep the original failure evidence. The private verification packet carries the original `pending01/report.json` (SHA-256 `8adccbb98f41ce15d296666d1e4d13e40e68dc66778dd6cd77b8b67ff6d25d87`) and `access01/audit.json` (`24cfa76835bbc84f84f607c073ecd1ed42873964a3b902921c4a531d5cd7c16f`).

### Recheck after the repair

The test first failed against the old interface in `a3fcb93` because the scenario selector remained enabled. After the repair the same scenario passed. The separate reproduction checked selection, translation and return across two languages and two widths. All twelve observations retained the new filename and hid both the prior instruction and exports. Opening the selected USD 50,000 example then produced the hold in each of the four combinations. A deliberate return was tested separately. The receiver kept the original controls and date.

The new assessment covered 56 keyboard and axe observations. It added the selected and cleared states to the original 48. No automated rule violations, outside elements or browser errors were reported. On four overview screens axe could not judge the two decorative arrows. Their computed foreground and background were #006654 and #fffefa, giving a contrast ratio of 6.87 to 1. The text on either side carries the meaning. We also inspected the 320-pixel screens after correcting a sliver of duplicated filename beside the native button. A real phone and assistive technology remain open checks.

In the separate verification archive, see `tests/pending04/report.json` (SHA-256 `854f9b9eae360b7969813b38dd6c836033cc752fe4477f0812747ce2f68f750a`) and `tests/access04/audit.json` (`f6e22663ea30bca79955b6215946287dd5a4e726bde08f12d7959141c1d1f949`).
