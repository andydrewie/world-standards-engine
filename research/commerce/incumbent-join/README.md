# Could the existing desk have raised the issue first?

**Independent challenge to the single-company recommendation in the NVIDIA study · 17 December 2026 · private**

**Yes, conditionally.** A trained order desk comparing the customer's processing instruction with the named recipient could raise a data-quality objection as soon as it saw both, even before a new restriction. Conventional software could route, hold and record the review. The difficult part is obtaining both records, requiring the comparison on the right transactions and acting in time. The record leaves open whether an unmodified product performed that exact comparison. There is no measured WSE advantage, NVIDIA transaction finding or estimate of savings here.

## Where the historical record pushes back

**One firm, two outcomes.** In [BIS E2972](https://www.bis.gov/media/documents/global-foundries-final-order-11-01-2024.pdf#page=15), GlobalFoundries admitted the conduct described in the proposed charging letter in a settlement (final order 1 November 2024, pp. 4–5). The letter, PDF pp. 15–16 ¶¶4–10, describes a processor instruction around February 2020. At that time SJS was unlisted and the company identified no red flags. Its own procedure required the processor as ship-to. A pre-listing entry error left Company 1 in that role, although the processor's name and address appeared in the address field for every charged export. The reported Oracle GTM screen checked sold-to and ship-to. The date anyone first had the instruction and erroneous record together is unknown. A discrepancy could justify correction then. Inferring a contemporaneous listing or diversion would be hindsight.

For Company 2 the same processor was entered correctly. The record says shipments were blocked until Company 2 obtained authority. The foundry applied on 25 June 2021 and its own authorization took effect on 30 August. This is a positive control on a separate customer route. Neither the first permissible shipment nor an automatic license release follows. The permit cannot be transferred by analogy. Current records cannot establish which version, mapping or screening configuration ran.

**Three clocks.** Paragraph 5 says 22 December 2020. [85 FR 83416](https://www.govinfo.gov/content/pkg/FR-2020-12-22/pdf/2020-28031.pdf) gives 18 December as effective. [Inspection](https://public-inspection.federalregister.gov/2020-28031.pdf?1608308116#page=38) and [metadata](https://www.federalregister.gov/api/v1/public-inspection-documents/2020-28031.json) show filing at 11:15 a.m. Eastern on the 18th. Publication was on the 22nd. Read the narrow savings language at 83419 for qualifying orders already en route on the 22nd, the entry at 83428 and the correct filing stamp at 83432. From filing day and publication day respectively to the first scheduled export on 16 February 2021 are 60 and 56 calendar days. Neither interval measures operational notice or preventable delay.

**Correction controls.** The same rule at 83419–21 also removed four other entries after review of removal requests. A one-way accumulation of names would preserve obsolete flags. [84 FR 30593–94](https://www.govinfo.gov/content/pkg/FR-2019-06-27/pdf/2019-13639.pdf) separately corrected one name and removed eight others after verification on 27 June 2019. A corrected identity remained listed. Those removals affected the Unverified List, a different regime. Neither rule certifies a particular shipment. [2020 BIS guidance](https://www.govinfo.gov/content/pkg/CFR-2020-title15-vol2/pdf/CFR-2020-title15-vol2-part732.pdf#page=14), Supplement 3 to part 732(a), already described internal escalation, inquiry and reevaluation.

**A hold can precede a listing and still come too late.** [Cadence E2996](https://www.bis.gov/media/1849#page=6), settlement order pp. 4, 6, 8, 15–16, records an internal review and Phytium hold on 31 March 2021. No anticipated hardware transfer was completed. The [listing](https://www.govinfo.gov/content/pkg/FR-2021-04-09/pdf/2021-07400.pdf) was effective eight days later, published nine days later. Paragraphs 37–38 still describe completed software and IP transfers and expressly include the hardware **attempt** in charges 57–58. The earlier CSCC hold and subsequent reassignment matter independently. The [CSCC alias](https://www.govinfo.gov/content/pkg/FR-2022-06-30/pdf/2022-14069.pdf#page=10), effective 28 June 2022, published 30 June, cannot be used on those earlier dates. These are retrospective records. They do not establish what a remote observer could have known.

## Which incumbent capabilities had documentary support?

The [register](sources.json) links each manual, revision log, page and named HTML section. Printed editions and stated last revisions are evidence about the described function. Retrieval occurred in 2026. They give neither an archived customer configuration nor a deployment date.

| Date basis | What an institution could reasonably investigate | Remaining test |
|---|---|---|
| August 2010, Oracle E-Business Suite 12.1 [implementation](https://docs.oracle.com/cd/E18727_01/doc.121/e13406.pdf#page=512) 6-108–111 and [user guide](https://docs.oracle.com/cd/E18727_01/doc.121/e13408.pdf#page=833) 14-25–31 | Optional line screening after booking and scheduling, partner checks, party/site transmission, delivery checks, holds honored by pick release, errors and human resolution of false positives. | Setup and partner services matter. An end customer is transmitted only when present. A site field does not prove the processor's role. The manual's example update interval is no service guarantee. |
| Same edition, implementation 2-118–120, 10-25–26 and 11-1 | Change constraints, validation templates, selected version creation, customer/site and order holds. | A column tested against a value differs from comparing two independently sourced fields. API extension is possible. Versioning can supersede an audit-history record. Check both records after edits. |
| [Cloud GTM 19B](https://www.oracle.com/webfolder/technetwork/tutorials/tutorial/cloud/otm/releases/19B/19B-otm-wn.htm#F6379), revised 17 September 2019 | Involved-party indications from the party master, site links and license-line quantities, values and balances. | A green master status cannot validate an omitted party. A balance report cannot guarantee exclusive concurrent reservation. Site feature notes no EBS integration enhancement. |
| [21A](https://www.oracle.com/webfolder/technetwork/tutorials/tutorial/cloud/otm/releases/21A/21A-otm-wn.htm#F15803), created 18 December 2020, revised 25 March 2022 | The four-line display help explicitly says GTM already supported four-line screening with the fullAddressLine parameter. Existing matches are reconsidered when screening runs. | Strong earlier possibility. The revision log shows no change to this topic, yet the retained body cannot establish availability before February or August 2021. By October 2022 the revised description predates the last scheduled export. No proof of automatic recheck on edits, cross-field identity extraction or a hit in this file. |
| Cloud 21C and 22C retained revisions June and July 2023, 23B March 2023, 24C page modified January 2025 | Location and party-qualifier searches, combined address criteria, screening date and prioritization, configurable treatment of missing data. | Useful by the April 2025 comparison on document dates. Avoid importing them into 2020. Missing evidence cannot be supplied by changing a weight. |

The vendor chronology uses the later revision where available. The 19B catalog and feature document differ on the March creation day. Both support September's revision. Direct requests for obsolete cloud editions often redirected to current pages. Those redirects supplied no historical evidence.

## Frozen exercise

The [prior plan](plan.md), [manual worksheet](worksheet.md) and [32 traces](paper.tsv) were pinned before SQL implementation. The analyst already knew these public cases and wrote both the key and the replay. This tests feasibility against a deliberately strict fictional order rule. It measures no vendor, employee or WSE performance. Four closes per chain include an inclusive deadline at 2. A freeze is either an unresolved evidence request (Q) or a confirmed hold (H). R sends the record onward to an ordinary human. No output authorizes shipment.

| Idealized policy | Missed worksheet freezes / 85 | Missed at close 2 / 24 | First freeze on time / 30 |
|---|---:|---:|---:|
| S · named receiving party | 55 | 15 | 13 |
| A · S plus a perfect candidate flag and site review | 23 | 5 | 19 |
| B · A plus a separately screened processor | 15 | 3 | 23 |
| X · ordinary SQL plus the required identity comparison | 0 | 0 | 30 |

X reproduced all 128 paper labels, including 43 referrals. No method stopped a paper referral in this design. Six chains returned to R by close 2 after a stop. With a one-period processing lag, timely first confirmed holds fall from 19 to 15 and timely recoveries from six to zero, whichever operation incurs the lag. These are selected examples with linked observations. They support no estimated prevalence or latency advantage.

**Where the result can reverse.** All 15 remaining B disagreements occur on seven chains with unequal confirmed roles. At close 2 these are two ordinary parties (12), a covered processor with a conflicting role (13) and a removal leaving a conflict (27). In 13 adding the covered processor even closes A's address question. Only the separate equality rule catches the mismatch. If a channel legitimately separates receiver and processor, the test's equality assumption fails and those extra stops could be needless. The public-only twins (28–29) produce identical questions despite opposite hidden worlds. Neither tooling nor more frequent polling supplies an absent private fact.

**Decision.** Prioritize the comparison where the role requirement is documented. Challenge any commercial advantage against a competent desk with the same records, revision checks, permitted access and staffing. Measure end-to-end time to a correctly scoped intervention and to restoration after a correction. A different outcome requires a demonstrated gap in coverage, provenance, latency or execution.

### Reproduce privately

Run the following from this directory using Python 3.10 or newer.

```sh
python3 -B verify.py --links
python3 -B compare.py --table
python3 -B verify.py --raw /path/to/retained-bodies
```

The first command checks pins, dates and the complete first output without network access. The second prints the [preserved table](first.txt). The optional third checks 19 original hashes and 124 text fragments using Poppler pdftotext for PDFs. Supply originals as the register ID or ID.gz. Live pages and inspection metadata can change. Inspect scanned order pp. 4–5 manually. No full documents are bundled. This is an evidence and operations exercise, with no legal determination or actual commercial data.

### 繁體中文摘要

同一家公司若能取得客戶指示和訂單版本，既有團隊就能在名單變更前發現收貨欄位與指定加工商不一致。這時可先要求更正資料，不能據此認定當時已有禁令或發生轉運。GlobalFoundries 另一客戶的正確登錄確曾觸發暫停，該案許可不能移用。相關規則於 2020 年 12 月 18 日生效並供公開查閱，22 日刊登。雲端產品的說明文件不足以證明實際安裝版本或設定。Cadence 於 2021 年 3 月 31 日對 Phytium 暫停出口，早於列名八天。硬體未完成移轉，嘗試移轉仍列入指控。

32 組虛構案例、128 個時點中，一般資料庫搭配必要的角色比對，重現手工核對表全部決定。個別篩查兩個角色仍漏掉 15 次應暫停的情況，全部來自七組角色不一致的案例。若收貨人與加工商原本可以不同，強制相同反而可能造成誤攔。實際採購應比較相同資料和人力下，誰能更早發現問題，並在有效更正後及時恢復審查。本案無法量化 WSE 的額外效益或 NVIDIA 可避免的損失。
