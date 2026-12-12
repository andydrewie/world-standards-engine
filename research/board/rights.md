# Who can authorize the next use of a process? · 誰能同意製程再授權？

**Keep the full recipe on hold until the owner’s consent covers the recipient.** A limited trial with another manufacturer can remain available. A cheaper quote cannot establish rights. An employee’s concealed source can defeat even an apparently complete record.

**完整配方須待所有人同意涵蓋特定接收方才可再授權。** 另一家廠商的限定試製仍可獨立評估。低報價不能證明權利，資料若遭刻意隱匿，即使紀錄齊全也可能失準。

[Decision inputs](../../cases/board/rights.json) · [Taiwan provisions and issuer evidence](authorities/rights.json) · [US case and source receipts](incidents/rights.json) · [Application mapping](../../wse/board_rules.py)

## A trial with three counterparties

The simulated technology licensing lead for TSMC asks to sublicense process P7 revision C in Taiwan on 15 January 2027. Counsel reviews the grant before a proposed committee decision. The rights holder controls permission to sublicense. Actual internal authority, contract text, trial benefit, dates, time estimates, costs and all evidence states are either unspecified or synthetic. No real design data or negotiating positions appear here. The technology owner, trial manufacturers and terms are fictional.

| Alternatives under a speed preference | Illustrative commitment at 12 Dec 2026 | Operative difference |
| --- | --- | --- |
| East · two pilot batches | 8 days · TWD 280,000–430,000 | License and provenance supported. Hold for evidence of consent covering East. |
| West · one limited trial | 15 days · TWD 370,000–480,000 | The reviewed grant and consent cover this narrower trial. Initially the sole eligible route. Reassess if one batch would fail the business objective. |
| South · includes production rights | 10 days · TWD 520,000–680,000 | The assumed original grant excludes this scope. Seek a new grant and consent or narrow the package. |

A dated consent for East changes the preferred option while the other manufacturers retain their original findings. Without that permission West is slower, but available for the stated limited purpose. An unsupported owner identity affects the entire scope review. A changed revision or recipient requires new evidence. Withholding the transfer remains available. Delay cost and benefits are unknown.

The following local exercise uses the built evaluator. The reference stands for an independent assessment of existing permission, without uploading the agreement.

```python
from wse.board import assess, evidence, example

p = example("rights")
before = assess(p)
p["cutoff"] = "2026-12-13"
p["records"].append(evidence(p, "east", "ownerConsent", "yes", "SIM/East/P7-C/consent"))
after = assess(p)
assert before["recommendation"]["alternativeId"] == "west"
assert after["recommendation"]["alternativeId"] == "east"
assert before["alternatives"][1:] == after["alternatives"][1:]
assert not after["executionAuthorized"]
```

## Why this decision and where it stops

TSMC’s FY2025 20-F describes limited manufacturing IP licenses and technical support to SSMC in Singapore. It also identifies reliance on third-party licenses. UMC’s FY2025 20-F describes its 2025 acquisition of a license to imec’s silicon photonics process. These are two real directions of technology licensing. Neither filing establishes that any described information meets Taiwan's statutory secrecy test, that either company has the hypothetical agreement, or that it can grant downstream rights. The SSMC example is international and falls outside the domestic model. [Exact filing and sustainability report locators](authorities/rights.json) are under `tw-tsa7.companyEvidence`. Historical employer status alone cannot establish a license.

TSMC reports a registration system and training. UMC reports confidentiality agreements, trade secret management, training and audits. The useful addition is a decision record for **this** recipient, permitted type of use, site, version and date, with a route to reopen the grant and challenge the evidence. There is no evidence of either firm’s current internal process performance or gaps. Before a real use, have counsel check title, owner authority, permitted recipients, term, territory, methods, exceptions and downstream restrictions. Protect source files in an authorized system. This demonstrator checks the supplied states and their fit, without validating signatures or examining contractual language.

| Taiwan authority | Required review | Effect in this implementation |
| --- | --- | --- |
| [Trade Secrets Act](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=J0080028) Art 2 | Identify the exact business or production information. Establish secrecy relative to relevant participants, economic value from secrecy, and reasonable secrecy measures. | A competent review supplies `tradeSecret`. A negative or missing classification, foreign aspect or multiple owners requires separate analysis. Lack of secrecy can leave contracts, patents or other restrictions in force. |
| Arts 3–7 | Resolve employee, commissioned or joint creation and title before using the one-owner path. The parties define the original grant. Art 7 ¶2 requires owner consent to sublicense to a third party. Under ¶3 co-owners must all agree and cannot refuse without proper cause. | `license` concerns the original grant. A reviewed mismatch blocks the plan. `ownerConsent` must cover this sublicense and may be standing consent. A confirmed outstanding prerequisite permits a conditional plan only. The model does not impose a statutory form, imply consent from silence, resolve a refusal, or adjudicate co-ownership. |
| Art 10 | Examine improper acquisition and downstream use or disclosure, including what was known, when and whether ignorance resulted from gross negligence. Review lawful acquisition followed by improper use and statutory duties as well. | `provenance` is a reviewer’s conclusion for this chain and use. An adverse determination blocks. A disputed warning or unsupported chain remains open. The statute supplies the infringement categories. The hold and evidence workflow are a protective interpretation. |

The current Mandarin text controls. Articles 2, 7 and 10 date to promulgation on 17 January 1996. Article 16 and [中央法規標準法 Art 13](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=A0030133) give effect on the third day counting promulgation. The [amendment history](https://law.moj.gov.tw/LawClass/LawHistory.aspx?pcode=J0080028) adds Arts 13-1 through 13-4 in 2013, then changes Art 15 and adds Arts 13-5 and 14-1 through 14-4 in 2020. The consolidated database ran through 4 December 2026. Its [daily laws index](https://law.moj.gov.tw/News/NewsList.aspx?type=l) had no newer amendments to either statute when checked on 12 December. Recheck enactments and operative rights at the actual transfer. Taiwan criminal intent, foreign or mainland use including Art 13-2, export review, other jurisdictions and company approvals require separate analysis.

## UMC · a historical detection and an unobserved override

[The federal case](incidents/rights.json) merits attention for the severity of an actual sentence, the independently corroborated defendant and the possibility that a known warning can be bypassed. The evidence for the individual draft history is less complete than the evidence for conviction. A detection has value only if the responsible reviewer learns of it and can hold the affected work.

| Evidence boundary | What can be said |
| --- | --- |
| Available ahead of the reported August 2016 draft input | [UMC’s 25 May 2016 6-K, Exhibit 99.11](https://www.sec.gov/Archives/edgar/data/1033767/000130901416001124/0001309014-16-001124.txt) reports a 13 May agreement with Fujian Jin Hua for Taiwan DRAM R&D and joint rights in developed technology. This did not convey rights to material from a prior employer. The public filing cannot establish what was available at the earlier hiring or agreement decisions. |
| Internal at the time | An authorized reviewer would need the exact design input, origin, employment and use terms, IT alert time and disposition, exceptions and the affected draft history. Their contemporaneous availability to an independent reviewer remains unknown. |
| Later investigation | The [28 October 2020 DOJ account of admissions](https://www.justice.gov/usao-ndca/pr/taiwan-company-pleads-guilty-trade-secret-theft-criminal-case-involving-prc-state-owned) reports a detected file, a manager approving off-network equipment, use of a Micron trade secret to change design rules and subsequent concealment. [UMC’s Exhibit 99.1](https://www.sec.gov/Archives/edgar/data/1033767/000156459020048490/umc-ex99_6.htm) dates a draft input to August 2016, says policies and employment terms prohibited the conduct and reports that top management was unaware. One manager’s approval does not establish board knowledge. UMC denies transferring unauthorized information to Jinhua. This record makes no finding of onward transfer. |
| Proposed improvement | Stop reuse pending an independent disposition of the alert, preserve its record and check dependent revisions after replacement. A supervised exception should have a separate reviewer. If the affected material, alert or override never enters the evidence set, the engine may return an apparently supported result. |
| Reconstruction | No authenticated snapshot supports a strict replay. P7 is an independent prospective domestic sublicense exercise. Neither an alert nor a plea enters the example. The historical case did not decide a Taiwan sublicense claim. |

### What was decided

The California federal caption in [Doc 139, p. 1](https://www.govinfo.gov/content/pkg/USCOURTS-cand-3_18-cr-00465/pdf/USCOURTS-cand-3_18-cr-00465-0.pdf) matches the issuer’s case number and exact corporate name, despite the extra “Inc.” in DOJ’s release. Doc 139 is a pretrial order. The September 2018 indictment announced on 1 November contains allegations. The later superseding information produced **one** guilty count under 18 USC §1832(a)(3), USD 60 million, three years’ probation and cooperation. DOJ reported plea acceptance and sentence on 28 October 2020 in California. UMC explicitly dates the same event 29 October Taiwan time. The company reports recognition in non-operating other losses. Payment, appeal, reversal, probation completion and the effectiveness of reported corrective actions remain unconfirmed.

The separate DOJ civil complaint, other original allegations and proceedings involving others are excluded. UMC’s FY2021 Note 9(7) reports a distinct 26 November 2021 private settlement and a 27 January 2022 Taiwan appeal decision after the June 2020 first-instance ruling. These are issuer descriptions of separate matters. Neither supplies evidence that the US sentence was reversed or paid. No additional amounts enter this US disposition.

### Governing instruments and gaps

The [2015](https://www.govinfo.gov/content/pkg/USCODE-2015-title18/html/USCODE-2015-title18-partI-chap90.htm), [2016](https://www.govinfo.gov/content/pkg/USCODE-2016-title18/html/USCODE-2016-title18-partI-chap90.htm) and [2020](https://www.govinfo.gov/content/pkg/USCODE-2020-title18/html/USCODE-2020-title18-partI-chap90.htm) editions agree on §1832(a)(3). It addresses knowing receipt, purchase or possession of stolen or otherwise unauthorized information, with the qualifying trade secret, product or service and commerce nexus, intent to convert for another’s economic benefit, and intent or knowledge of injury to an owner. Examine §1839 definitions, §1833 lawful government activity and protected disclosures, and §1837 extraterritorial grounds separately. A Taiwanese listing establishes none of the US person, organization or US act-in-furtherance predicates.

[Public Law 114-153](https://www.govinfo.gov/content/pkg/PLAW-114publ153/html/PLAW-114publ153.htm) amended definitions and exceptions and changed §1832(b) on 11 May 2016. Its former USD 5 million organizational limit became the greater of USD 5 million or three times the value of the stolen secret to the organization, including specified avoided costs. [§3571(c)–(e)](https://www.govinfo.gov/content/pkg/USCODE-2020-title18/html/USCODE-2020-title18-partII-chap227-subchapC-sec3571.htm) also addresses alternative fine bases including twice gross gain or loss subject to conditions and exceptions. The precise charge dates, appropriate nexus, valuation and sentencing basis require the actual case instruments. No ceiling, gain, remediation cost, forecast, or avoided loss is inferred from the fine.

The [GovInfo docket extract](https://www.govinfo.gov/metadata/granule/USCOURTS-cand-3_18-cr-00465/USCOURTS-cand-3_18-cr-00465-0/mods.xml) listed nine selected entries and no signed UMC sentencing judgment. The public CourtListener v4 docket query for `cand` and `3:18-cr-00465` returned HTTP 401 on 12 December. No credentials or paid access used. Resume with authorized copies of the superseding information, executed plea, judgment and docket status for defendant 1. House preliminary-code URLs for chapter 90 and §1832 returned HTTP 404. GovInfo historical statutes and session law gave the relevant editions. An unavailable SEC secondary submissions index was unnecessary because the primary index supplied historical filing accessions. The issuer and publisher references retain their source rights. No court exhibit, contract, company report or process material is redistributed.

## Receipt verification and correction

Run `python research/board/verify_rights.py` for the retained source inventory, actor and filing joins, provision date and outcome checks. Add `--inventory` for a tab-separated SHA-256 and URL list. If you have authorized original snapshots, name each local file by its lowercase SHA-256 and use `--archive /path/to/snapshots` to verify every byte digest. This release check matched all 25 original bodies. A changed live page requires a new receipt and review. Hashes do not validate the legal interpretation.

The [first authority record](https://github.com/andydrewie/world-standards-engine/blob/26770f0/research/board/authorities/rights.json) called the UMC controls locator printed page 37. Checking the PDF footer established **PDF page 37, printed page 36**. Only the locator changed. The original package SHA-256 was `06672db9ce25a9add99d129b4abaa12cb70599b2b268da1f33ca387d3127a61d`. The cited document and assertions are unchanged.
