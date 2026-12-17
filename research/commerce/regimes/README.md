# May this accelerator move, change hands or serve a different user?

**Decision record · 17 December 2026 · Synthetic research only**

A Singapore delivery address cannot answer this question. On 19 November the US expressly added Singapore to a destination provision. The headquarters of the intended beneficiary and its ultimate parent can independently matter, including under pre-change enforcement guidance. Access at linked data centers can raise a third question even if the equipment never moves again. An unchanged serial number, a local reseller and a valid license for an earlier leg leave all three questions live.

The [US analysis](us-controls.md) explains which of those questions changed and why. [Sanctions and financial integrity](financial-integrity.md) traces ownership, payments and alerts. The [jurisdiction comparison](jurisdictions.md) identifies the next checks when another country touches the chain. [Verification](verification.md) gives the commands, failures, fixes and limits.

| Record | How to use it |
|---|---|
| [Authority register](sources.json) | Find a source ID, public authority, edition, pinpoint and original URL. Its receipts identify the exact response, date, scope and digest. |
| [Interpretation register](interpretations.json) | For each executable finding read its inputs, authority type, applicability, interpretation, limits, proof needed and responsible reviewer. Source IDs include branches that can apply under different facts. |
| [Single evaluator](../../../wse/commerce/regulation.py) | Apply those selected screens to one proposed action. Its findings give the narrower citations used in that evaluation. There are no list searches or live services. |
| [Frozen examples](expectations.json) and [later challenges](challenges.json) | Reproduce the distinctions between adverse facts, unknown facts, superseded rules and independent restrictions. |
| [License and notice review](notice.md) | Reproduce the version 3 correction for stale license claims and distinguish recipient notice from monthly reports to BIS. |

**Research status.** This is a machine interpretation for an experimental profile. Every legal interpretation awaits independent specialist review. The case assumes authenticated professional judgments to test their consequences. No practitioner supplied those judgments about a real product, user, license or shipment. No output authorizes an export, transfer, account, access grant, payment, unblocking or filing.

## A controlled comparison

AC-8 is fictional. Assume one reviewed hardware revision classified 3A090.a and subject to the EAR, exported from the US to Singapore via a distributor. The ultimate consignee, intended end user and both ultimate parents are based in Singapore. For this comparison the use is outside a data center. The reviewed file establishes no applicable license, no exception, no savings provision, no qualifying reporting route and no independently adverse screening result. These are experimental facts. A missing document would instead be unknown.

| Proposed action | Public-information cutoff | Destination question | Why |
|---|---|---|---|
| 18 Nov 2026 | 18 Nov | Open | Published worldwide wording coexisted with an announced non-enforcement position. A specialist must reconstruct the applicable treatment. |
| 19 Nov | 18 Nov | Open | The new rule is unavailable to this simulated reader. The earlier edition cannot settle a later proposal. |
| 19 Nov | 19 Nov | Block | Singapore is newly named. The reviewed record establishes no applicable authority. |
| 15 Dec | 15 Dec | Block | The selected Singapore trigger persists after later edits to the surrounding rule. |
| 15 Dec | 15 Dec | Supported for this question if the license facts change | Supply a reviewed license matching every triggered basis and all conditions. Missing consignee verification still keeps the file open. A known GP10 violation still blocks the activity. |

Changing the route to a Taiwan reexport or an in-country change of user in Singapore calls for another legal analysis and fresh matching evidence. A positive result for one action never carries itself forward to the next. For an unlicensed Japan leg with all other selected triggers absent, the post-change recipient notice can still matter. An exact 12,000,000 aggregate TPP finding in a qualifying center does not by itself cross the access threshold. A documented refusal to supply sufficient diligence evidence is a different ground for intervention. An independently established 50% blocked ownership interest can stop a covered payment even while the BIS affiliate extension is stayed.

## What the caller must actually establish

`screen(action, knowledge, facts)` is a pure consequence check. Use ISO calendar dates. The action is the legally relevant act. Knowledge here is the simulated public-information cutoff. It is separate from the actor's legal knowledge, any document issue date, the date a reviewer first learned a fact and the later research retrieval. Do not pass information learned after the cutoff. The calling evidence layer must verify identity, authenticity, scope, revision, causal links, signer authority, validity, revocation and conflicts. A free-standing dictionary proves none of those things.

Only supply affirmative or negative boolean judgments that competent reviewers can substantiate for this particular action. Null or an omitted field indicates unavailable information. Contradictory records must be adjudicated or held outside the evaluator. Reject malformed inputs. Never fill a partial file with `example()`, which creates a complete fictional case for tests.

| Facts | Evidentiary contract |
|---|---|
| `origin`, `destination`, `leg`, `subjectEAR`, `eccn` | Physical departure and endpoint of one leg, **not** customs origin or billing domicile. Use `export` from US, `reexport` between SG, JP and TW, or `in-country` in one of those countries after the required change of use or user. Document subject status and exact paragraph 3A090.a independently. |
| `consigneeVerified`, `endUserVerified`, `endUseVerified`, `partiesScreened` | Verify every role and intermediary in the covered chain. A distributor's registration alone cannot establish the ultimate user, actual activity, physical site or a successful search. Multiple inconsistent beneficiaries exceed this single-user profile. |
| `userHQ`, `parentHQ`, `consigneeHQ`, `consigneeParentHQ` | Effective headquarters of the relevant end user and ultimate consignee and each ultimate parent. Where a party is itself the corporate apex, document that and use its own HQ. Recognized cases are US, SG, JP, TW, CN and MO. No geography is inferred from equity alone. |
| `flagsResolved`, `knownViolation`, `listedRestriction` | The first records the outcome of general red-flag review. The second is counsel's GP10 predicate for this activity and item. The third is a resolved, item- and role-specific direct Entity List requirement including covered addresses. None is a raw match score. |
| `licenseMatches`, `licenseFrom`, `licenseThrough`, `licenseConditions`, `licenseDenied` | The reviewer must match **all** applicable bases to the exact item, parties, sites, quantity remaining, use and action. Use inclusive normalized dates only when defensible. False match means confirmed absence of coverage. An old scan with unclear status is unknown. A refusal means the relied-on route was refused. |
| `exceptionClaimed`, `savingsClaimed`, `reportPlan` | Document reliance and pending questions. Absence of reliance means the relevant route was considered and ruled out for this proposal. A positive report plan requires a reviewed reporting process, responsible filer, evidence and due-date controls. The program cannot prove later performance. |
| `dataCenter`, `kycVerified`, `groupAccess`, `aggregateTPP`, `recommenderClaimed`, `noticeGiven` | Record planned use, special foreign-center diligence, the qualifying group and linked access, its exact nonnegative integer aggregate, any exclusive-use claim and recipient notice. False diligence means unresolved refusal or inability to verify. Unknown is separate. Never round a measured boundary, substitute shipment count or infer eligibility from a product name. |
| `ofacNexus`, `ofacScreened`, `ofacDirect`, `ofacControl`, `ofacAuthorization`, `ownership` | Counsel establishes property and program nexus, search completeness, direct blocked status, control concerns and authorization covering every independently applicable blocking basis. The equity model and limits are in [financial integrity](financial-integrity.md). |

A finding marked `outside` concerns one absent trigger. `supported` means the selected evidence or requirement was met. `open` identifies unresolved review. `block` records an established adverse condition or an explicit internal stop. Read the kind, reason and authority before attributing a stop to law. Blocking findings dominate open ones at summary level, while the full file retains both. A supported summary applies only to the selected questions. The runtime always returns `authorized=false` and `executed=false`.

## Who still has work to do

* Product engineers and export counsel must resolve actual configuration, jurisdiction, classification, all end uses, screening, special notices, authorization scope and changed law. A classification request, a distributor's assurances or a commercial agreement cannot supply those conclusions.
* A technical reviewer must assess allocation, linked infrastructure, actual clients and access, including evidence that contradicts declared use. The model does no telemetry or TPP engineering.
* Sanctions counsel and the institution's compliance officer must validate programs, ownership, actors, reporting and existing property. Local counsel and customs specialists must check every movement, destination, permit, declaration, origin and value.
* The contract owner must test resale covenants, audit and notice rights, bank conditions and counterparty performance separately. A private restriction can exceed the legal floor. Research hypotheses and voluntary guidance have no independent power to grant a permit.

## 繁體中文摘要

這是一份以虛構加速器 AC-8 為例的研究紀錄。研究人員於 2026 年 12 月 17 日查閱公開資料，程式只比較 2026 年 11 月 18 日至 12 月 15 日的特定情境。所有法律詮釋仍待適任專業人士審核。系統沒有查詢實際客戶、名單或許可證，也不能核准出貨、付款或遠端存取。

美國法規在 11 月 18 日仍保留全球許可要求的條文，主管機關先前已宣布不執行相關規定。若欠缺適用許可，應交由專業人員釐清。美國主管機關 6 月 17 日的問答已說明涉及 D:5 或澳門總部的執法指引涵蓋 3A090.a，不能從舊條文單一段落推論免許可。11 月 19 日新規明列新加坡。即使當地經銷商身分已核實，仍須分別查明最終收貨人、最終使用者、用途、總部及最終母公司的總部。若判斷時只能使用 11 月 18 日以前的資料，系統會保留待查狀態。

資料中心的特定管制須檢視單一或相互連接的設施對相關企業提供的運算資源。門檻為總 TPP **超過** 12,000,000。境外資料中心拒絕或無法提供充分查核資料時，還須處理知情推定。即使已有許可證，內部審查仍會獨立檢視這項風險。12 月 1 日問答說明，特定既有遠端服務須在 2027 年 2 月 17 日前取得授權。新服務或硬體出貨不能據此主張九十天寬限。日後改變用途，也可能另須取得授權並事先告知收受人。

美國財政部海外資產控制辦公室的受凍結者合計持股規則，與美國商務部工業暨安全局暫緩實施的關係企業規則分屬不同制度。控制權、受益所有權、持股比例與實際簽約人應分開調查。自臺灣再出口還須依《貿易法》及《戰略性高科技貨品輸出入管理辦法》查明品項、目的地、原出口國要求、許可及留存義務。任何單項結果都不能取代完整的法律、金融及海關審查。
