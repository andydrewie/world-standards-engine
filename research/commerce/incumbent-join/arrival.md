# When the calendar advances before the evidence arrives

**Post hoc timing challenge · 17 December 2026.** This extension was designed after reading the [frozen results](first.txt). It changes no key or historical claim. Run `python3 -B arrival.py` alongside [compare.py](compare.py), [DESIGN.sha256](DESIGN.sha256) and its three inputs. Python 3.10+ standard library only. No product or real approvals are tested.

### Two different delays

The first exercise shifted each whole review completion. With one period of delay, 15 first confirmed holds and zero of six recoveries finished by close 2. Here the downstream desk acts at close 2 against whatever has arrived, with the calendar still current. Each baseline fact time now denotes its upstream time, including when an opinion was made. We add a separate receipt time.

If **all inputs arrive one close late**, 15 first confirmed holds still come through. One of the six recoveries is available. In [case 09](paper.tsv), a grant made at close 1 arrives at close 2 and is valid from close 2. The original closing-time sensitivity answers a different question. Cases 21 and 22 expose another problem. The old order looks complete. One site review and one grant cease to cover the new edition, which the desk has not seen. Without some timely indication that a new version exists, both are referred prematurely.

### Challenge the need for an extra source

Let each of five feeds (order, instruction, list, grant, opinion) arrive on time or one period late throughout a run. This gives 32 patterns × 32 chains × 4 closes = 4,096 observations per variant. Compare with the full timely worksheet. R means handoff to a human. Q and H both freeze. A freeze caused by missing evidence may be entirely appropriate for the delayed desk. Counts describe the information cost, never legal errors or observed rates.

| Variant | R when full file freezes, of 2,720 | Freeze when full file gives R, of 1,376 |
|---|---:|---:|
| Use downstream receipt as the only fact date | 68 | 692 |
| Preserve review date and check input chronology | 28 | 692 |
| Independent order revision check alone | 40 | 708 |
| Review date plus newer references already visible locally | 14 | 700 |
| Review date plus a timely independent order revision | 0 | 708 |

* **Clock error.** Delaying only opinions makes an earlier disposition look contemporary with a later list (20) or instruction (32). The date check requires the reviewed order, instruction and list to have existed by the opinion's original time. These 40 disagreements arise from a deliberately lossy adapter outside the frozen one-clock model.
* **Ordinary controls go first.** A newer order revision mentioned in a received instruction, grant or opinion warrants an inquiry even if the order has not arrived. Combined with the date check, this halves the remaining 28 disagreements. Fourteen remain when visible references give no such warning.
* **Price of independence.** The final variant assumes a separate, timely register reporting the current order revision and nothing about its contents. It catches those 14, but holds eight more otherwise timely referrals than the local check. Case 02 is a legitimate edit that the delayed desk has not yet received. Zero premature R in these cases does not guarantee completeness elsewhere. A second copy of the delayed stream would offer no timing gain.

[Oracle's 2010 implementation manual](https://docs.oracle.com/cd/E18727_01/doc.121/e13406.pdf#page=641), pp. 10-25–26, illustrates why version and audit history need separate checks. [GTM 23B](https://www.oracle.com/webfolder/technetwork/tutorials/tutorial/cloud/gtm/releases/23B/23B-gtm-wn.htm#F27062) describes the latest screening date. Neither reference establishes the assumed independent register or these timing effects. See [source pins](sources.json) for edition limits.

### 繁體中文摘要

這是看過原結果後新增的測試。原試驗將整次審查的完成時間往後移一個時點。若改為只延遲資料，審查仍用當天日期，案例 09 的許可在期限當天收到且已生效，六件恢復審查的案例中就有一件趕得上。案例 21、22 的新版訂單尚未送達，舊版資料卻看似完整。

五類資料各自準時或延遲一期，共 32 種組合。只記收件日期，會在完整資料應暫停時過早轉交人工審查 68 次。保留意見作成時間並核對其依據，可降為 28 次。再利用現有文件提到的較新版本，可降為 14 次。假設另有即時而獨立的訂單版本紀錄，剩餘 14 次都可攔下，但也多暫停了八次本來可以轉交的案件。以上為合成資料的時序比較，無法推論實際錯誤率、法律責任或節省金額。
