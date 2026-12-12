# Financial holdings · Count each security once

The [TWSE distribution snapshot](../distributions/snapshot.json) records shareholder confirmation on **12 June 2026** for FY2025. A treasurer using only the ordinary row would miss the preferred distributions below. Each resolution concerns the listed holding company. Cash available to a bank subsidiary is a separate question.

Match issuer, period, stage, board and meeting dates, then check the repeated earnings fields agree across the reviewed class roster. Take the earnings reduction once. Subtract each class's cash once. These ten rows report zero stock dividends and zero cash per share from reserves. All figures are TWD.

| Issuer | Distributable less closing earnings | Ordinary cash | Preferred cash by security | Remaining |
| --- | ---: | ---: | --- | ---: |
| Fubon 2881 | 432,690,713,848 − 369,195,281,841 | 59,531,301,046 | 2881A 1,649,250,000 + 2881B 1,714,886,961 + 2881C 599,994,000 = **3,964,130,961** | 0 |
| Cathay 2882 | 113,458,511,755 − 58,414,900,233 | 51,342,235,448 | 2882A 2,104,915,800 + 2882B 1,596,460,274 = **3,701,376,074** | 0 |
| CTBC 2891 | 152,171,272,514 − 101,724,752,376 | 49,194,542,258 | 2891B 931,990,680 + 2891C 319,987,200 = **1,251,977,880** | 0 |

**Use approved totals.** Both Fubon and Cathay resolutions permit adjustments to ordinary rates if outstanding shares change. Fubon B's annual rate reset during 2025. Multiplying its displayed 2.57235617 by 666,660,000 gives 1,714,886,964.2922, above the approved amount by 3.2922. Cathay B's displayed 2.28065753 times 700,000,000 gives 1,596,460,271, below it by 3. Neither small difference warrants overwriting a resolution.

**CTBC has a narrower check.** The TWSE amounts reconcile across classes. TDCC's 11 December totals for B and C times the TWSE rates give 333,330,000 × 2.796 = 931,990,680 and 166,660,000 × 1.92 = 319,987,200. Yet 19,675,932,806 ordinary shares on that same date times 2.50 gives 49,189,832,015, **4,710,243 below** the reported ordinary amount. December custody cannot establish the earlier record-date population. An exact reason needs the record-date register and any rate adjustment. No shortfall, overpayment or saving follows. Verify actual settlement with the paying agent.

## Evidence and dates

Use 12 December 2026 UTC as the retrieval cutoff for these copies. The meeting date alone cannot establish public access to the signed minutes on that date. Public issuer documents are cited for facts only. Reuse and redistribution rights remain with the owners.

| Source and locator | UTC | Bytes | SHA-256 |
| --- | --- | ---: | --- |
| [Fubon minutes](https://www.fubon.com/financialholdings/governance/shareholders/2026MinutesCN.pdf), PDF pp. 5–6, ratification 2, and attachment 7, printed p. 71 (PDF 72), notes 4–5 | 12:50:01 | 5,203,046 | `1d2f14d135605472e8f76aa872f77033cede32868de7e66d47abe252e8d7eca2` |
| [Cathay minutes](https://www.cathayholdings.com/holdings/-/media/76ebee9396034b0a8a2d6b75bd3adff7.pdf?sc_lang=zh-tw), PDF pp. 3–4, ratification 2, and appendix 4, PDF 29, visually checked | 12:49:15 | 9,514,463 | `6af8cc20905e275edabda5a7cad26f9b4b33d80c66c79225dbd6f18daa5f7988` |
| [TDCC securities](https://opendata.tdcc.com.tw/getOD.ashx?id=1-1), 20261212, codes and names, [dataset 11425](https://data.gov.tw/dataset/11425) | 12:52:31 | 14,234,411 | `cc24fb2a04792e59db51c811a091797c9f75d6f58f8d902844cd5ae668338dc4` |
| [TDCC custody](https://opendata.tdcc.com.tw/getOD.ashx?id=1-5), 20261211, trim security code, 持股分級 17, 股數, [dataset 11452](https://data.gov.tw/dataset/11452) | 12:52:31 | 2,418,124 | `cd739e1892356b676db0fb323b619cfec26088bbd8cc8cd08592336bc491d25f` |

Taiwan FSC Securities and Futures Bureau (金融監督管理委員會證券期貨局) via TWSE and Taiwan Depository & Clearing Corporation, [Open Government Data License Taiwan 1.0](https://data.gov.tw/license). WSE selected fields and calculated the comparisons. The TDCC totals are later observations, separate from the executed TWSE calculation.

**Open CTBC corroboration.** [Governance](https://ir.ctbcholding.com/c/governance) and [investor relations](https://ir.ctbcholding.com/c/index.php) returned HTTP 403. The [TWSE document archive](https://doc.twse.com.tw/server-java/t57sb01?step=1&colorchg=1&co_id=2891&year=115&seamon=&mtype=F) returned a security notice. CTBC's [news index](https://www.ctbcholding.com/content/twhoo/setting/newsdata.newslist.json) and [May](https://www.ctbcholding.com/content/dam/twhoo/file/news/2026/20260519.pdf) and [August](https://www.ctbcholding.com/content/dam/twhoo/file/news/2026/20260818.pdf) results releases did not supply the resolution. Obtain the authorized 12 June minutes and FY2025 appropriation table to compare the three amounts with the resolution directly.
