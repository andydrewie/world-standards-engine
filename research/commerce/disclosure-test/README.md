# Which desk can see the notice?

[繁體中文](zh-Hant.md) · [Saved observations](observations.json) · [Dated notice agreement](../notice/README.md) · [Four-file review](../record/reconciliation.md)

**Product review on 17 December 2026, using fictional records.** On 2 December the exporter knows it has sent a stop. The distributor has no delivery record. Its assessment asks the authorized inbox to confirm delivery. The original browser finding gave away the contents anyway. A second ambiguity concerned the nearby download. Both were corrected and replayed in English and Traditional Chinese.

## What the reviewer saw

| Distributor's view | First observation | Repeat |
|---|---|---|
| Sent, 2 December | The heading said “The exporter sends a stop”. The desk had no receipt, no recorded stop and a delivery question. | The heading identifies the distributor and date. The exercise name appears separately with a full-story warning. |
| Corrected, 1 December | The result heading announced a false alarm would be resolved on 15 December. | The desk is asked to match the request to the order. |
| Hidden concern, 15 December | The heading named an unreported concern. The underlying reports for complete, hidden and hidden-withdrawal were identical for each desk and date. | Only the training selector describes the full story. No fact is added to the finding. |
| Download under “Visible receipt” | “Save JSON” saved 199,256 bytes for the sent case even without a receipt. The complete case saved 199,270 bytes. Both included the merchant terms and agreement. | The label explicitly identifies an internal file including the agreement and terms. Its filename includes the desk. It still saves the full internal report. |

These were local downloads. There was no transmission to a buyer. The full scenario selector remains visible to someone operating the exercise. **This workstation assumes a trusted operator.** A role selector supplies a dated view and cannot enforce real segregation of duties.

## Boundaries checked

* **Restricted inputs.** Nine pairs varied private or future evidence, custody, operations, opinions and stock counts. Thirty-six additional pairs covered nine linked examples, private or future records, and compact or detailed output. In all 45 pairs only input and report digests changed. Neither language's terminal brief included the private marker. A visible correction explicitly citing a private predecessor retained the handle while excluding the predecessor's text. The model assumes inspection rights for that metadata.
* **One common reviewer.** Nine additional controls added records to an unchanged authorized base. A private addition indicated restriction only in the originating desk's detailed exclusions. A future addition changed only fingerprints. Neither supplied a common objection. Corresponding visible additions raised a review issue and required a fresh check of the changed terms. The visible account, screening and sale objections appeared in the common review and the originating full report. Other standalone desks did not acquire the objection ID. The independent bank deadline remained 24 November. A compact joint report still contains internal record IDs.
* **Two notice desks.** The 21 named scenarios over 15 days and two desks yielded 630 views and 1,260 terminal summaries. There were 400 receipt-bearing views and 230 without a receipt. Testing the last visible receipt per scenario and request produced 23 matching contexts. The checker refused 115 wrong-recipient attempts plus 69 mismatches of purpose, request or previous use. In the retained-stop scenario a local hold survived the later loss of permission to inspect the original.
* **Separate recipient permission.** The candidate notice receipt has eight business fields covering request, issuer, recipient, purpose, action, notice, correction reference and arrival date. It can reveal a stop. At the deadline the separate signed exercise admitted 13 receipts once and withheld eight. Repeat and revoked attempts failed. Twelve unsuitable grants were refused. The distinct custody exercise returned only a random case token, date and condition in the two eligible tests. Ten others returned only a withholding signal. Proof, reasons and local review data stay separate.
* **Actual browser controls.** The repeat covered ten dated notice views and 16 downloads. The private marker remained in the original submitted inputs. It was absent from the resulting findings and assessments. The tests compared each saved report with live CLI output and checked the warning for the authorized joint reviewer.

## Reproduce from the project root

~~~sh
d=research/commerce/disclosure-test
python3 -B "$d/verify.py"
python3 -B "$d/verify.py" --live
python3 -B "$d/verify.py" --signed
python3 -B "$d/browser.py"
~~~

The first command needs only the Python standard library. It checks the retained observations against a bundled SHA-256 and internal counts. A bundled hash can detect accidental changes. It cannot authenticate an author or recreate the old browser. The scripts print to stdout and leave the repository unchanged.

The other commands require the commerce environment and built local kernel. `--live` runs the file and notice checks. `--signed` uses the selected interpreter's optional `cryptography` package and temporary local stores. These flags can be combined. [browser.py](browser.py) uses the project's Playwright test environment, starts the application on loopback and accepts temporary downloads. Set `WSE_CHROMIUM_BIN` as in the existing browser tests if needed. It exercises the current application without pinning its HTML or digest. The tested browser was Chromium 156.0.8078.79.

## How far the result travels

The [saved record](observations.json) retains the first and repeat observations, dated source anchors, selected outcomes and counts. The anchors describe a shared working tree. They do not certify every file present during either run. An initial probe supplied mixed-case operations identifiers. Three cases were rejected by the input contract. The [corrected exercise](boundaries.py) uses uppercase identifiers. Only valid pairs enter the 45 comparisons. The live UI replay also passed after the dated map and capital views were added.

The tests cover these records and roles. A digest of the full submission can distinguish two candidate files even when their visible findings agree. Keep inputs, summaries, hashes and joint reports inside authorized review. Neither a receipt nor a matching signature establishes that a person read the notice, acted on it, closed the matter or had authority to release goods or funds. The exercise assumes trusted timing, grants and installation history. It supplies no assurance about real user accounts, transport, source truth or hidden events.
