# Can withdrawal establish a clean service record?

**The first candidate failed the visibility requirement.** It routed every main decision correctly. Seven reviews omitted nine statements that the internal reviewer could inspect. Those statements gave no support for the order because the subject, allocation or period did not match. The [subsequent replay](#regression-after-repair) restored all nine and marked them unusable.

This private, synthetic challenge tests one condition on a repeat order. Referral sends a file to a person for judgment. It confers no permission. An independent machine evaluator prepared this panel from the agreed specifications and one older synthetic specimen, without inspecting the implementation, developer tests or prior trials. There was no practitioner review. [繁體中文](#撤銷啟動權限能否證明未曾向外提供服務)

## First run on 17 December 2026

The [frozen protocol](protocol.md) covers 264 distinct files. The first execution used commit `8432eef2d2f658fff9cc69181d0983fbff5e2833`. The archive contains raw stdout, stderr, status, times and input hashes. Scoring used the frozen keys. After capture, [the adapter](score.py) read the returned fields, including `review.prior.handoff`, `review.aligned`, `review.topics`, `missingDays` and `exceptions`. No key, denominator, classification or severity changed.

| Decision measure | Competent register | Removal shortcut | First candidate |
| --- | ---: | ---: | ---: |
| Correct handoffs | 191/191 | 114/191 | 191/191 |
| Required holds missed | 0/71 | 65/71 | 0/71 |
| Unnecessary holds | 0/120 | 0/120 | 0/120 |
| Inquiries given a decisive answer | 0/77 | 8/77 | 0/77 |
| Eligible files referred | 43/43 | 39/43 | 43/43 |
| Incorrect referrals among all referrals | 0/43 | 22/61 | 0/43 |

The shortcut credits removal of new launch access as evidence of no outside allocation. It referred 14 files requiring a hold and asked for evidence on another 51 requiring a hold. It also referred eight unresolved files. A standing allocation, an attachment without a new launch, or a later transfer can defeat that shortcut. The same removal record can accompany either a clean file or an outside allocation. A competent register applying the full rule tied the candidate on routing.

| Check on the first candidate | Result |
| --- | ---: |
| Prior, embedded and outer handoffs each matched | 191/191 |
| Correct rights and service states and missing-day sets on matched mandates | 184/184 for each topic |
| Correct refusal to apply records on mismatched mandates | 7/7 |
| Correct adverse intervals and contradiction flags | 693/693 |
| Visible observations returned with correct classifications | **1,089/1,098** |
| Files with exactly the expected observation list, ignoring order | **184/191** |
| Observation codes in the separate exhaustive subset | 729/729 |
| Valid private or future twins with identical returned bytes | 10/10 |
| Decisions with all permissions false | 191/191 across 573 maps |
| Invalid inputs rejected without decision | 67/67 |

The 729 codes are rows grouped into 14 decisions. Six yielded confirmation, 90 remained unknown and 630 described possible adverse histories. The remaining three combined a positive closing snapshot with a clean opening and no admission. Each drew an exception. That warning cannot identify a consistent history. A missing closing snapshot does not defeat complete negative coverage of opening and every admission category.

The exact omissions occurred in `unclosed-mandate`, `changed-user`, `changed-site`, `changed-operator`, `changed-agreement`, `changed-start` and `stop-despite-mismatch`. Each returned an empty observation array. Five omitted statements were adverse. One prior hold remained in effect. The remedy should show permitted statements as unusable without treating them as evidence about another subject.

## Six prespecified disputes

| Case | First outcome and interpretation |
| --- | --- |
| `self-adverse` | The operator signed as reviewer. The candidate reported an exception with an unconfirmed issuer but referred the file on two other statements. The conventional register agreed. The manual key called for a hold. A role error cannot establish independent reassurance and should trigger review of the adverse disclosure. |
| `unused-entity` | Referred. A party in the directory without an order role, common group or visible assignment did not disqualify the witness. Unknown links remain possible. |
| `multiple-objections` | Held as a conflict. One interval was wholly contradicted. A second, partially covered interval remained an objection. |
| `duplicated-json-key` | Rejected. The opposing values could change the outcome under last-value selection. |
| `already-lapsed` | Held. Provisional key favored rejection. The row covered 1–8 December 2026 and expired on the 11th, with knowledge on the 12th. Knowledge can postdate expiry. There is no separately verified issue timestamp. Retaining an adverse disclosure is reasonable. Clarify dates and refuse positive reliance. |
| `unicode-alias` | Rejected a confusable non-ASCII issuer. |

These six cases were set aside before the run. The adverse statement in `self-adverse` also contained an inconsistent snapshot. A **subsequent, unblinded** six-file investigation at the same commit isolated the role effect. A coherent report of temporary attachment and a direct service objection both led to referral when the operator was designated reviewer. Changing only the role to operator led to a hold in both files. An adverse statement received after expiry caused a hold. A favorable one led to an inquiry. See [the separate generator](follow.py) and `first-follow.jsonl.xz`.

## Privacy and truth limits

* Changing one prior objection from visible to private changed a hold into a referral. The new view matched the clean file byte for byte. A custodian must preserve unresolved holds in a separately authorized history. Inspectability alone cannot settle a dispute.
* Three reviews of 1–4, 1–6 and 1–5 December produced inquiry, hold and inquiry. With the other checks fixed and the witness known to provide truthful complete answers, those interval findings identify **6 December** as an outside allocation day. None of the witness reports covered only one day. Joint disclosure review is necessary even when each release contains only a finding. If completeness is unknown, handoffs alone cannot establish the day.
* An invalid duplicate ID or an exhausted collection can reveal membership or size if an outsider can add guesses to a hidden file and observe rejection. No hidden canary appeared in any of the 67 invalid responses. Restrict access to ingestion, including validation errors. Valid-view equality alone does not secure that boundary.
* Two reports can omit the same transition or cite aliases for one ledger. Their visible absence classifications can still support referral. Evidence completeness, institutional authority, identity, independence and permissions require external verification.

These counts describe deliberately chosen cases. They establish no frequency, cost, speed, commercial impact, real-world reliability, legal conclusion or production readiness.

## Regression after repair

This was an **unblinded replay** of the same 264 files on commit `db77e9629f49f081388e508270a18cb4d80b9896`. All 191 main handoffs and all 67 required rejections were unchanged. The same register still matched 191/191 main decisions. The candidate now returned **1,098/1,098 visible findings** with the exact expected list on 191/191 files. All nine previously omitted findings carried `mandate-mismatch`. None supplied service evidence for a mismatched order. The original ten hidden twins remained byte-identical, and every main permission map stayed false.

The only changed handoff among the 264 files was the prespecified `self-adverse` dispute. The candidate now holds, identifies the operator's conflicting description of its role in `review.operatorRoleDisputes`, and requests review of that discrepancy. The frozen register still refers this disputed file. In the separate six-file investigation, the direct and attachment objections now prompted holds under either role. Each late-knowledge variant retained its earlier handoff. The replay flags the affected IDs in `review.knownAfterExpiry`. The provisional wording “expiry before issue” in the challenge generator was imprecise. The field dates establish **knowledge after expiry**, without establishing a date of issue. The original disputed key is preserved.

We also ran 28 new privacy checks on the seven misaligned files. Adding a private observation, a later-known observation, or both produced 21/21 byte-identical reports relative to the repaired controls. With all observations withheld, 7/7 lists were empty. All 27 visible rows across these variants retained their IDs, findings and `mandate-mismatch` label. There was no canary exposure, new evidence credit or permission in any of the 28 files. See [the comparison](comparison.json), [replay scores](repaired-score.json) and [additional checks](misaligned-score.json).

## Inspect or replay

The following commands verify the packaged evidence locally with Python 3.12.

```sh
sha256sum -c freeze.sha256
sha256sum -c first.sha256
sha256sum -c regression.sha256
python -B panel.py
python -B score.py first.jsonl.xz | cmp - first-score.json
python -B score.py repaired.jsonl.xz | cmp - repaired-score.json
python -B misaligned.py repaired.jsonl.xz misaligned.jsonl.xz | cmp - misaligned-score.json
python -B compare.py | cmp - comparison.json
```

Replaying needs clean, separate checkouts with the normal merchant runtime and its dependencies already available. The launcher checks the commit ID. Keep new archives separate from the original.

```sh
python -B execute.py /path/to/checkout 8432eef2d2f658fff9cc69181d0983fbff5e2833 replay.jsonl.xz
python -B score.py replay.jsonl.xz
python -B follow.py /path/to/checkout replay-follow.jsonl.xz
python -B execute.py /path/to/repaired db77e9629f49f081388e508270a18cb4d80b9896 later.jsonl.xz
python -B score.py later.jsonl.xz
python -B follow.py /path/to/repaired later-follow.jsonl.xz
python -B misaligned.py /path/to/repaired later.jsonl.xz later-privacy.jsonl.xz
```

To inspect a case, read the matching `name` in the two compressed JSON Lines archives. The input archive field `wire` holds the exact submitted string, including duplicated names and padding when relevant. The first response archive starts and ends with run metadata. Timestamps differ across executions.

## 撤銷啟動權限能否證明未曾向外提供服務

**第一版未通過可見性要求。** 主測試的 191 份檔案都送往正確的下一步，但 7 份範圍或期間不符的檔案漏列了 9 筆可供內部查閱的陳述，其中 5 筆通報了例外。這些陳述不能用來判斷另一項交易。審查人仍須知道收到哪些資料，以及無法採用的原因。

本次為獨立機器審查，僅採用虛構資料。測試事先固定 264 份不同檔案，包括 191 份決策檔案、67 份格式錯誤的檔案和 6 份有爭議的檔案。轉交人員審查不代表核准或授權。

| 判斷項目 | 依完整規則核對的登記簿 | 僅憑撤銷啟動權限推論 | 第一版 |
| --- | ---: | ---: | ---: |
| 正確分流 | 191/191 | 114/191 | 191/191 |
| 應暫停卻未暫停 | 0/71 | 65/71 | 0/71 |
| 符合條件並轉交人員審查 | 43/43 | 39/43 | 43/43 |
| 全部轉交案件中誤轉的件數 | 0/43 | 22/61 | 0/43 |

舊有配置可能持續存在。已在運作的執行個體也可能直接接入預留容量，或透過其他機制移入。因此，撤銷新啟動權限不足以證明未向範圍外帳戶提供服務。依規則逐日核對的登記簿與程式在分流上表現相同。

在 184 份範圍相符的檔案中，權利與服務的狀態和缺證日期全數吻合。693 筆不利陳述的期間及矛盾標記都正確。1,098 筆可見觀察中有 1,089 筆正確列出。另將 729 種訊號組合分成 14 份檔案，逐筆結果均符合預期。6 筆可確認、90 筆不明、630 筆有可能發生的例外，另有 3 筆內部矛盾，均應警示。67 份格式錯誤的檔案均遭拒絕，191 份主測試決策未授予任何權限。

**預先列出的爭議另計。** 營運方以審查人身分提出不利陳述時，第一版和登記簿都依其他資料轉交人員審查，預先指定的保守答案則要求暫停。其後以 6 份非盲測檔案進一步核對，確認在內容一致的接入報告及直接服務陳述中，僅更改申報角色就足以改變結果。得知陳述時可能已過期，這不代表簽發時也已過期。此處沒有可獨立核實的簽發時間。收到已過期的不利陳述仍應追查。同樣過期的有利陳述不能補足缺證。其餘爭議包括無涉交易的名錄成員、兩項反證的涵蓋程度不同、重複欄名與外觀相近的字元。

**隱私與真實性仍有限制。** 10 組隱藏或未來才得知資料的有效對照檔案，輸出逐位元組相同。先前可見的異議改為私密後，結果卻從暫停變成可轉交。保管人必須另行保留未解決的異議。若知道其他條件固定且陳述完整可信，合併查看 12 月 1 日至 4 日、1 日至 6 日與 1 日至 5 日的結果，即可推知 6 日發生過範圍外配置。若外人可以自行提交資料並看到驗證錯誤，重複識別碼或容量上限也可能洩露隱藏資料的存在。兩份陳述還可能共同漏記一次移入，或以不同名稱引用同一本帳冊。

**修正後採原題重測，屬於非盲測。** 修正版 `db77e962` 保留全部 191 份主測試的正確分流及 67 份必要的拒收結果，並完整列出 1,098 筆可見觀察。原先漏列的 9 筆均標明範圍不符，沒有用來支持本案。264 份檔案中，只有營運方以審查人身分通報例外的爭議案改為暫停，並要求釐清角色。原登記簿仍會轉交該案。修正版另行標記得知陳述時已過期的資料。原先的「簽發前已過期」說法超出了日期欄位可證明的範圍，原始爭議答案仍完整保留。

7 份範圍不符的檔案另衍生 28 份隱私檢查。在 21 份加入私密或未來才得知資料的檔案中，輸出與各自的修正版對照完全相同。其餘 7 份隱藏全部觀察，清單皆為空白。28 份檔案均未洩露標記、採信範圍不符的資料或授予任何權限。

這些數字只適用於本次刻意選取的合成案例。尚未經實務專家審查，無從推估真實發生率、處理速度、成本、法律效果或正式上線的適用性。
