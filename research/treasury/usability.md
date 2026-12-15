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
