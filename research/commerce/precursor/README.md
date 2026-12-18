# When could a reviewer first have asked about H20?

[繁體中文](#何時已有理由追問-h20) · [Source register](sources.json) · [Bounded sample](sample.tsv) · [Checks](check.py)

**January 30, 2025 survives as the earliest explicit US legislative request located in this sample. It fails as a general starting date for H20 exposure review.** A dated December 12 analyst report already discussed future prohibition. The earlier trigger adds 49 calendar days to the question. No evidence identifies an order that could still be changed or a desk that received the material.

## What kind of signal?

| Source date | Evidence and limit | Calendar days to April 9, 2025 |
|---|---|---:|
| November 9, 2023 | [SemiAnalysis](https://www.semianalysis.com/p/nvidias-new-china-ai-chips-circumvent) connects a proposed product with the existing controls. Its date fields conflict. The current introduction has a 2025 update stamp. A [May 2024 IAPS report](https://www.iaps.ai/s/Are-Consumer-GPUs-a-Problem-for-US-Export-Controls.pdf) cites the H20 title at notes 60 and 135. These citations do not establish an impending restriction. | 517 if the displayed date is used |
| July 18 and August 28, 2024 | [Quartz](https://qz.com/nvidia-h20-chip-designed-china-us-ban-analysts-biden-1851599028), paragraphs 3 and 5, reports a Jefferies forecast of a possible October ban. July is publication, August revision. The July 21 follow-up [PR-TOM] cites Quartz. The analyst note was unavailable. Count one press chain and no verified agency plan. | 265 and 224, press scenarios only |
| December 6, 2024 | [Ege Erdil, Epoch AI](https://epoch.ai/gradient-updates/us-export-controls-china-ai), paragraphs 23–24 and 28, weighs continued exports and later tightening. The author expressly doubts his ability to predict the outcome. Displayed date and JSON-LD agree. Revision history remains unknown. Admit this wording on December 17, 2026. | 124 if the displayed date is used |
| **December 12, 2024** | [Gregory C. Allen, CSIS, p. 12](https://csis-website-prod.s3.amazonaws.com/s3fs-public/2024-12/241211_Allen_Export_Controls.pdf?VersionId=Rgf8qtl1MwYQZMVp.JBCf5eJxCMnr3Cb). A versioned PDF discusses possible prohibition. It links directly to Epoch and attributes a recommendation to the author, whose surname it spells “Erdill”. The inspected newsletter passages do not clearly advocate a ban. Preserve the disagreement and count one line of analysis. | **118** |
| **January 30, 2025** | The [committee page](https://chinaselectcommittee.house.gov/media/letters/letter-to-nsa-waltz-calling-for-tightening-export-controls-on-chips-critical-to-china-s-ai-platform-deepseek-and-other-measures-to-address-its-risks-to-americans-data-and-security) records publication. The [attached letter](https://chinaselectcommittee.house.gov/sites/evo-subsites/selectcommitteeontheccp.house.gov/files/evo-media-document/1.29.25%20Letter%20to%20NSC%20on%20DeepSeek.pdf), dated January 29, names H20 twice on page 1 and asks for consideration of controls. A title or landing-paragraph search alone misses the model. Claims about actual use require independent proof. | **69** |

The CSIS article displays December 11, with later revision metadata. Its linked PDF was created December 12 at 14:44:55 UTC, modified at 14:48:14 and carries a server modification time of 15:13:09 that day. Use this as a dated edition with uncertainty about first public access. It is stronger evidence of a contemporary debate than of any government intent.

**Act according to the evidence.** An ordinary reviewer could have put China-specific products on a watchlist after [NVIDIA’s October 2023 disclosure](../nvidia/timeline.json) `oct23-accelerated`, and associated the technical name with [driver listings](../nv-upstream/ecosystem.json) UP-044 and UP-045 in February 2024. By December, ask for actual commitments, alternative uses and the last dates to resize orders. Keep continued sales in the scenarios. The [December rule](https://www.govinfo.gov/content/pkg/FR-2024-12-05/html/2024-28270.htm), 89 FR 96800 and 96820, distinguishes processing-dominant co-packaged logic and memory from memory affixed to particular interface logic. Other classifications may apply. Neither analyst can classify a particular chip or authorize release.

The [April filing](https://www.sec.gov/Archives/edgar/data/1045810/000104581025000082/nvda-20250409.htm), Item 8.01, retrospectively supplies the April 9 instruction date. A public desk using that filing reaches April 15, giving **124 days** from December 12 and **75 days** from January 30. Those intervals include the information delay. They confer no software advantage, actionable deadline, knowledge attribution or avoidable loss.

## Search boundary

* Ten House Select Committee letter index pages yielded 83 distinct entries dated October 17, 2023 through January 29, 2025. The keyword filter on summaries selected 12 pages. Their ten direct committee PDF links yielded 38 physical pages. No H20 match. Two items yielded no such attachment. Tracking redirects were excluded. The January 30 attachment is the positive control.
* Two December 2024 Federal Register documents, two Federal Register searches and the 793-page US-China Economic and Security Review Commission report were negative for the model. PDF searches use the text layer. Eleven commission pages had under eight normalized characters. No OCR. A PDF font warning did not interrupt extraction.
* Eight SEC full-text queries include an NVIDIA-only negative search and an April 15 positive control. A combined search returned one fund filing. Hits on common terms within a filing need context. No claim of coverage across all filings, speeches or public comments follows.
* The [sample](sample.tsv) pairs English and Chinese PRC Foreign Ministry records for 25 briefing dates selected around November 2023, July and December 2024 and January 2025. Neither language’s scanned paragraphs named H20. Some English URL dates postdate the briefings. No first-day access is inferred. This covers selected windows in one ministry.
* The search was purposive. Additional public analyst pages were selected by topic and citation links. Public comments on Regulations.gov, a Taiwanese trade site and bibliographic searches had access or rate limits. The search excludes private communications, paid research and unverified reports of government deliberations. Earlier evidence may exist.

## Reproduce

Run `python3 -I -B check.py` here to check receipt integrity, dates, spelling controls and intervals. For the dated report, save the linked PDF unchanged and run `python3 -I -B check.py --file PR-ALLEN report.pdf` with Poppler. HTML checks also require lxml. The optional `--archive DIRECTORY` mode was run against private receipts, reconstructing the sample and checking paragraph hashes, publication links and PDF metadata. No source copies are included.

The 108 sample rows are retrievals or queries, including language pairs, overlapping sources and controls. Units count cards, paragraphs, physical PDF pages, Federal Register text blocks or individual queries. Hits count token occurrences or reported query totals. The scan accepts plurals, width variants and separated spellings, and rejects H200, H800 and H2O. On repeat retrieval, the CSIS PDF, Epoch page and House attachment matched exactly. Quartz returned different whole-page bytes with unchanged date fields and selected paragraph hashes. The exact-file check rejected the second page and reported an empty list of changed anchors. The private archive check preserves both versions.

## 何時已有理由追問 H20？

**這批資料中，最早明確要求考慮管制 H20 的美國國會信函於 2025 年 1 月 30 日公開。公開風險討論則更早。** 1 月 29 日是信函日期。附件第 1 頁點名 H20，網頁摘要沒有列出型號。信函所提實際用途仍待查證。

* 2023 年 11 月的產品分析頁面有後續修訂。2024 年 5 月報告只在引文中提到 H20。7 月 Quartz 引述分析師對 10 月可能禁售的預測，頁面於 8 月修訂。未取得原始研究報告，後續轉述也不是獨立證據。
* Epoch AI 電子報標示 2024 年 12 月 6 日。作者同時考慮繼續出口與日後受限，並表示難以確切預測。修訂歷程不明，現有文字以 2026 年 12 月 17 日查閱時納入。若用標示日期，距 4 月 9 日為 124 天。
* CSIS 報告第 12 頁已討論日後可能禁售。保留版本的建立、修改及伺服器時間均為 2024 年 12 月 12 日。報告將建議歸於電子報作者，但目前讀到的段落未見明確禁售倡議。兩者有引用關係。採 12 月 12 日，至 4 月 9 日相隔 **118 天**，比國會信函的 **69 天**多 49 天。
* 一般團隊當時即可盤點承諾、替代用途與改單期限，同時保留繼續銷售的情境。無法確定哪一筆訂單還能改、誰已讀取資料或能減少多少損失。公開讀者要到 4 月 15 日申報才可從該文件得知 9 日的通知。

檢查範圍包括 83 筆較早的眾議院信函摘要、12 個相關頁面、10 份直接連結的附件，以及中國外交部 25 個日期的中英文記者會段落。另查美國官方公報、申報資料及政策研究。部分網站有存取限制，掃描也可能漏掉圖片及不同拼法。上述日期只適用於本次查得的資料，不能確定全球最早的公開時間。
