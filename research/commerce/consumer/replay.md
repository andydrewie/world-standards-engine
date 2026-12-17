# Independent consumer replay, 17 December 2026

[English guide](README.md) · [繁體中文操作說明](README.zh-Hant.md)

The reader works across a process and language boundary. Its inputs are bytes, CLI schema exports and optional trusted digests. It uses no WSE Python packages, Python subprocesses, Lean bindings or network resources. The live **test harness** invokes the documented CLI to generate fictional inputs. This is independent implementation of selected wire and consistency checks. The author had worked on other WSE components. The experiment provides neither a blind third-party audit nor independent evaluation of the underlying transactions.

## Reproduce

Measured with Node 24.22.3, ICU 78.3 and Unicode 17.0. Live producer tests used Python 3.12.14 in the project environment with the existing commerce kernel. Run from the repository root.

~~~sh
node research/commerce/consumer/tests.mjs
bash research/commerce/consumer/test.sh
bash research/commerce/consumer/catalog.sh
~~~

The first command runs entirely on saved bytes. The second includes those tests, compares the three current CLI schema exports with the pinned profiles and checks fresh reports. The third streams the catalog, fails on an inconsistent entry and checks for a single reported producer implementation throughout. Source changes can require a fresh run. No command updates the fixture.

## Saved example

The fixture is the one-line output of `python3 -m wse.commerce demo export`, including the final LF. It matched two CLI captures before the evaluator changed. The working tree was shared. The identifiers below pin what was observed without assuming the entire working tree was immutable.

| Object | SHA-256 |
|---|---|
| [Request](../../../cases/commerce/export.json), raw bytes | `6e9d18a0909dfde03870a198b3c3194401c16e95511403a52e34c08672a75f14` |
| Same request, canonical JSON | `56587f1f8641138d70581a9175c7700968f3abdf668e74f9703490b94c6a61c0` |
| [Saved report](export.report.json), raw bytes | `c79da95ac1517d5425b9dab713ad415978949dd3e8574d249e60cf637c131693` |
| Saved report, canonical JSON excluding its digest | `d44045e61f7b69147c10f46448d863f294f9b5543621fba340d5e098049075ee` |
| Kernel lock reported by both producers | `6296082a8e6a5eda04d53057de6316da4d49bccd36b29bc1eddb9dda0849567d` |
| [Request schema](request.json), raw CLI export | `e85553cac1fdd8497aab1edd0e4b5cdb5becd95294934c24d246ba5cb6ebd877` |
| [Comparison schema](change.json), raw CLI export | `698b56d46062696a20f26c91f617511763ce8195477d70e6356fae700471d23b` |

The saved report includes implementation A below. Implementation B reported digest `a0fd7cd8f83ea30c6ef20edd67b70d5b776450c23f9b18a9da11e5ba16870b06` for the identical canonical request and the same overall handoff. Changing the implementation identifier alone changes the signed-off material one would need to verify. No signature was supplied in this experiment.

## Results and negative controls

| Exercise | Observed result |
|---|---|
| Saved report and request | Matched digest and canonical request, found the named check, preserved false permission fields, accepted harmless reformatting. |
| Saved-input mutations | 71 expected rejections. Includes parser boundaries, escaped duplicate keys, encoding, unsafe numbers, invalid calendar dates, incompatible versions, unknown states, authority substitutions, broken references and changes to observation provenance. |
| Live mutations and additional decisions | 21 additional expected rejections. Includes historical handoffs, an altered nested report with a recomputed outer digest, false comparison partitions, missing history, extension states, a purported bank honor determination and monetary bounds. |
| CLI failure channel | A malformed envelope exited 2 with a short diagnostic, without repeating supplied field contents. |
| Exact amounts | Generated interruption plus replacement at 9,007,199,254,740,991 cents, then the next two integers, then 36,501,000,000,000,000. Only the first travels as a JSON number. The reader retains all four distinct values. Converting the middle two directly to JS Number collapses them. |
| Visible records | A generated correction, private and future records, ten exclusion causes and a custody assertion predating a movement all survived request matching with the appropriate visible IDs. The extra request scope included integer-like keys and a supplementary-plane character, where ordinary JS object serialization can disagree with the producer. |
| Fresh retrospective analysis | An otherwise clear report after the action date returned `reassess`. |
| Historical disagreement | In `pair network`, `ear.cloud` went from open to outside. Three carried questions kept the overall handoff at `seek-evidence` although the current report alone said `human-review`. Implementation B comparison digest was `9eec2d114f1013a5a9e15ac9ba5c5350529ad451d35385227dcf6064650ce314`. |

**Deliberate counterexample.** A modified explanation with a recomputed digest passed even with the correct request supplied. The same bytes failed against the saved expected digest. Anyone able to alter both a file and its expected digest could defeat that comparison. To dispute a conclusion, preserve both source records and review their content separately. The reader checks declared links and cannot prove that omitted evidence would leave the decision unchanged.

**Reader failure retained.** While tightening checks on exclusions, one catalog run rejected `restricted`. The reader expected an explicit null ID. The exported contract permits an absent ID and the producer supplied only the reason `restricted`. The corrected check accepts this omission for that reason and rejects an unspecified ID with a fabricated reason. A fresh catalog pass then succeeded. The status of a source, a check and the final handoff are distinct. For instance the `meter` operations extension reports conflict while the associated investigation remains open.

## Full catalog

Each catalog pass consumed 18 standalone reports and 41 comparisons. In total 100 single or embedded report digests and 100 corresponding request digests were checked, plus 41 outer comparison digests. All 59 entries passed on each implementation below. Outer handoffs were 18 `human-review`, 17 `seek-evidence`, 24 `hold-proposal`. The separately generated retrospective case exercised the fourth handoff. These are synthetic exercise counts.

| Pass | Reported implementation SHA-256 | Ordered catalog SHA-256 |
|---|---|---|
| A, initial reader | `e6caf933f471a9487af80bb198a64077d12eca87df214a66a1d705103bf06c4f` | `2c67bd927199068172661ab310892af225f7d9286ebfac9d1cb86213947027ba` |
| B, final checks | `2fed3195ea94973413081d714ff2a57fad9575210417241d3a4952076efa42e0` | `6b5ef6817a2920ea29087d6095d07d9e2e93f53228ce5c33f068251e853424e6` |

The catalog digest covers one canonical JSON array in CLI list order. Each element is `[caseId, previousIdOrLiteralNone, sourceDigest]`. A case with no predecessor uses the string `none`. The final reader runs on the saved A report and on generated B outputs. Full A comparisons were consumed as streams and were never archived here.

## 重播摘要

Node 單獨讀取保存的合成報告，測試中有 71 項輸入按預期被拒。接上現行命令列產生的資料後，另有 21 項按預期被拒。兩次完整目錄試驗各含 18 份單獨報告與 41 份比較報告，共核對 100 份評估與其提案，以及 41 個最外層摘要。每次均有 18 案交由人員審查、17 案待補證、24 案暫停提案。另製的事後評估案例要求重新評估。

有一次較嚴的檢查錯把「無編號」理解為明列 null，因而誤拒一案。確認規格後，讀取程式允許受限制紀錄省略編號，重新跑過完整目錄。另一項反例仍然成立。只改寫解釋並重算摘要值，原始提案即使完全相符，內部檢查也可能通過。可信的舊摘要值有助識別這類竄改。這項重播能檢查跨程式交換及指定欄位的一致性，交易事實、證據完整性與最終權限仍須另行查核。


## Third replay · 17 December 2026

The file linked at the top is intentionally the original producer A fixture. Its external pin still identifies that particular historical output. The latest local engine has additional scope controls. To compare a fresh evaluation on the same request, run:

~~~sh
python -m wse.commerce demo export | node research/commerce/consumer/check.mjs - --request cases/commerce/export.json --challenge end-user
bash research/commerce/consumer/test.sh
bash research/commerce/consumer/catalog.sh
~~~

At producer `eca248d64c06c71c2eb4ef24aa910cc95fcc403b67f983107ecb577c5152b695` the [broader review](../extensions/README.md) included 20 standalones and 45 comparisons. All 110 inner reports and requests plus 45 envelopes matched the Node checks. Outer decisions were 21 referrals, 17 requests for evidence and 27 holds. Ordered catalog SHA-256 was `1a88dce6e0ec5112c5218c7623787c2d667bc1c3d49b4faea172a94eacfe0e4b`. This is producer C in the history of this reader. It is unrelated to the A–D access conditions.

第三次重播保留原始檔案的識別值。新版另比對 20 份單獨報告與 45 份前後比較。65 案中 21 案可送人工決策、17 案待補證、27 案暫停。兩次各自可送審的紀錄，比對後仍可能須暫停。請先讀最外層結果。

Producer D includes the [expiry correction](../extensions/). A later license description can no longer erase a known earlier expiry without the required examination. Implementation `8f4c9c4c87b334fa69fe4651a2b3cc15973d004f3ab9d10fd6e2b9536c28ab8b` returned the same 21/17/27 split and 45 comparisons among 65 entries. The independently validated ordered digest changed to `e8b267a0398969a96da43b963f7a752f6c401d704a74718e6a30a011955abe4c`. A stable count does not imply identical results. The external pin caught the deliberate self-consistent rewrite again.

第四次重播保留已知到期事實，要求另行覆核更新的許可文件。雖然 65 案的分流總數不變，新舊結果的摘要值不同。核對個案須使用相同版本及外部保存的識別值。
