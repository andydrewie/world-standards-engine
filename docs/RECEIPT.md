# Did the correction arrive before the meeting?

[Compare the logs](https://andydrewie.github.io/world-standards-engine/receipt/) · [繁體中文](#會前收到更正了嗎) · [Fictional input](../cases/receipt/meeting.json) · [Local check](../wse/receipt.py) · [Tests](../tests/atlas/test_receipt.py)

**The secretary’s inbox received the correction seven minutes after the meeting began.** Preserve the meeting record. Ask the secretary to submit the corrected quote for a separate review.

On 3 February 2027 a fictional committee met at **10:00 UTC+08:00**. The supplier issued revision B of quote Q-318 at 09:42 and listed 09:00 as its effective time. The secretary’s inbox (`SEC-4`) received the old revision A at 09:15. Purchasing (`BUY-2`) received B at 09:51. Only `LOG-16` records B arriving at `SEC-4`, at 10:07.

## What did the records show?

The question concerns the first delivery of one revision to one recipient. A receipt documents delivery to the named destination. It cannot establish that a committee member read, understood, accepted or acted on the quote. Ask the secretary for the minutes to check what the committee considered.

These are alternative fictional log extracts for the same meeting. The comparison uses **strictly before 10:00** for both delivery and entry in the pre-meeting log. A tie is a separate result. The exercise sets no policy for admitting late evidence.

| Try a log | Records entered before 10:00 | All supplied records |
| --- | --- | --- |
| [Late receipt](https://andydrewie.github.io/world-standards-engine/receipt/?case=late) | No matching record | B arrived at 10:07 |
| [Early receipt](https://andydrewie.github.io/world-standards-engine/receipt/?case=early) | B arrived at 09:57 | Same |
| [Exactly at the cutoff](https://andydrewie.github.io/world-standards-engine/receipt/?case=at) | No matching record | B arrived at 10:00 |
| [Missing time](https://andydrewie.github.io/world-standards-engine/receipt/?case=unknown) | No matching record | A 10:07 entry omits the arrival time |
| [Late entry](https://andydrewie.github.io/world-standards-engine/receipt/?case=delayed) | No matching record | The 10:07 entry reports arrival at 09:57 |
| [Conflicting entries](https://andydrewie.github.io/world-standards-engine/receipt/?case=conflict) | B arrived at 09:57 | Two first-arrival claims disagree. Reconcile the original logs. |

## Replay locally

Use Python 3.12 with the [project dependencies](../requirements.txt) installed. Run from the repository root. The timestamp check requires no Lean build, network access or credentials. The browser test uses [Playwright and Chromium](REPOSITORY_SETUP.md#processor-and-test-modes).

~~~sh
python -m wse.receipt cases/receipt/meeting.json
python -m wse.receipt - < cases/receipt/meeting.json
python -m unittest tests.atlas.test_receipt -v
~~~

Read `beforeCutoff` and `allRecords` separately in the JSON result. For the example they return `missing` and `after`. The second view cites `LOG-16` at 02:07 UTC, which is 10:07 UTC+08:00. Each row retains its original offsets, receipt and log timing, and any fields that differ from the target. The other possible states are `before`, `at`, `unknown` and `conflict`. A missing record leaves delivery unresolved. Exit code 0 means the check ran, including unresolved outcomes. Invalid input exits with code 2.

On the [prepared page](https://andydrewie.github.io/world-standards-engine/receipt/), open **Download and replay the check**. Download both JSON files and use the displayed command to check the input. Compare the result with the downloaded output. The [page builder](../wse/receipt_site.py) pins the fictional input and the complete set of results. The page accepts no uploads.

## Check a different record

Copy the input to authorized local storage. Keep the same field names and `schema` value `wse-receipt/1`. Supply references to reviewed evidence. The software never retrieves the underlying messages.

- `meeting` names the meeting `ref`, exact `recipient` and mandatory `cutoff`. Identify a particular inbox or recipient. Use a separate packet for another destination.
- `document` identifies the document `ref`, target `revision` and `correctsRevision` (null for an original). Supply `issuedAt` for the release of that revision and `effectiveAt` for its stated effect. Either can be null. Earlier effect supplies no receipt evidence.
- `records` holds up to 512 log entries, including an empty list if none are available. Each row needs a unique evidence `ref`, the `document` reference, `revision`, `recipient`, reported first arrival `receivedAt` and entry time `recordedAt`. Use null for an unknown time. A sender’s dispatch time cannot fill either field. A row cannot record an arrival before it happened.
- Use timestamps such as `2027-02-03T09:57:00+08:00` or `2027-02-03T01:57:00Z`. Include seconds and optionally one to six fractional digits. Use `Z` or a numeric UTC offset up to ±14:00. Unknown offsets (`-00:00`), missing zones, dates alone and leap seconds are rejected. Clocks and offsets must be trustworthy. Never add invented times to day-level evidence.
- Identifiers use 1–80 ASCII letters, digits, dots, underscores or hyphens. Start with a letter or digit. Replace local missing-value codes before use. The [shared validator](../wse/atlas.py) rejects common placeholders. Evidence references must be unique even ignoring case. Document, revision and recipient match exactly.

Only matching entries recorded strictly before the cutoff contribute to `beforeCutoff`. Entries recorded at or after the cutoff, or with unknown entry times, can contribute only to `allRecords`. All matching claims must concern the **same first delivery**. Exclude repeated sends. Distinct reported arrival instants or an arrival before the stated release put the finding in conflict. If an entry omits the arrival time, the log time still sets an upper bound. A log before issue or before a claimed first delivery creates a conflict. A log time alone never supplies a missing arrival time. Check for other channels and disputes before relying on a result.

Preserve each input, output and code revision separately. Append new evidence, keep original entry times and open a new review for a revised document. The SHA-256 digest covers the [canonical JSON](../wse/records.py) of the entire input, including array order. It cannot detect backdating or authenticate a replacement file without a trusted copy. Files are unsigned and unencrypted.

This Python check compares timestamps on supplied assertions. It makes no Lean proof claim, changes no [decision workflow](ROUTE.md) and grants no approval, execution or publication authority.

## 會前收到更正了嗎？

[比較六種模擬紀錄](https://andydrewie.github.io/world-standards-engine/receipt/?lang=zh-Hant)

**秘書信箱在開會七分鐘後才收到更正報價單。** 請保留原始會議紀錄，將更正後的報價單另行送審。

模擬會議於 2027 年 2 月 3 日 10:00（UTC+08:00）開始。供應商 09:42 發出 Q-318 報價單 B 版，註明從 09:00 起生效。秘書信箱 SEC-4 在 09:15 收到的是 A 版。09:51 收到 B 版的是採購部 BUY-2。只有 LOG-16 記載 B 版送達 SEC-4，時間是 10:07。

切換至「事後登錄」，10:07 補登的資料顯示 09:57 已收到 B 版。請分開讀取會前已登錄的紀錄（`beforeCutoff`）和全部紀錄（`allRecords`）。本例只有早於 10:00 才算會前，正好 10:00 另列。收件時間不明時請查原始紀錄，若收件登錄時間早於發文時間或另一筆紀錄所稱的首次送達時間，須保留紀錄並查明矛盾。不得把登錄時間當成收件時間。

展開「下載資料並在本機重現結果」，下載輸入檔和結果，在本機依畫面指令重做檢查。網頁只顯示虛構資料，無須上傳。收件紀錄無法證明誰已閱讀、採用或核准報價單。請另查會議紀錄與授權文件。
