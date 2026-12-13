# Can a packaging supplier change the adhesive?

**The fiber percentage can stay the same while the approval needs change.** Apple excludes adhesives, inks and coatings from the weight calculation behind its US iPhone 17 retail packaging claim. Apple’s chemical specification expressly includes packaging formulations. A team changing an adhesive after qualification needs a separate review even if every counted gram of fiber stays the same.

[Product report, p. 5 note 5][weight] · [Buyer specification, §§1, 4, 6.1][change] · [Worked control](packaging-control.md) · [Source receipts](product.json) · [Figures and acquisition records](phone.json)

## What a supplier should check

Assume a qualified supplier’s agreement incorporates Apple’s [069-0135-N][rss], dated 14 March 2025 and effective 1 August 2025. Before relying on it, confirm the terms, edition, site, product and applicable exceptions. The proposed change is fictional.

| Question | Evidence for review |
| --- | --- |
| Does the reported weight change? | Reconcile the US retail pack revision and included material weights. The [product report][weight] excludes adhesives from this calculation. Adhesives applied to packaging remain within §4. A change to a fiber substrate could also affect the weight claim. |
| Does the new formulation qualify? | Compare the manufacturer’s wet formulation under [§4, p. 14][wet] with the applicable limits. Check the homogeneous material in its final dry or cured state for §3. Match the revised part, material and process to the required disclosures and [§9 reports, pp. 23–25][tests]. Check the applicable laboratory scope, report age at submission (at most two years) and integrity. Keep composition data in authorized systems. |
| Who may approve it? | [§6.1, p. 18][change] requires advance communication to the Apple Global Supply Manager and Environmental Team with the reason, applicable tests and prior written Apple consent to a modification after qualification. A test result alone leaves the consent question open. Under [§10, p. 26][waiver], report nonconformances immediately and verify any temporary deviation against Apple’s decision. |

A similar distinction applies to the battery. Apple reports **100% recycled cobalt in the battery**. [§8.3, p. 21][minerals] covers component goods containing cobalt, tin, tantalum, tungsten or gold. It calls for sourcing due diligence, source and custody reporting per OECD guidance, and smelter or refiner participation in independent verification recognized by Apple. Request the applicable 069-5202 edition and actual lot records. Neither the recycled percentage nor participation identifies an approved processor for a particular lot.

## Which phone does the footprint describe?

Apple’s [September 2025 report, pp. 1–2][chart] estimates **55 kg CO₂e** over the life of a **US iPhone 17, 256GB** at launch, including packaging and in-box accessories. The [512GB estimate][weight] is 61 kg CO₂e. Apple supplies a chart only for 256GB.

| Reported share | Boundary |
| --- | --- |
| 23% materials and process, 53% production electricity, 1% renewable energy emissions | Keep the three labels separate. Production includes movement of raw materials and parts. |
| 4% transportation | Finished products and packaging from manufacturing sites to regional hubs and customers. A specific freight change requires shipment data. |
| 18% charging | Three years of modeled use with regional electricity mixes. |
| <1% end-of-life processing | Transport from collection hubs to recycling centers and energy for separation and shredding. |

The five whole-number labels add to 99%. The sixth is an upper bound. The published figures do not resolve the difference to 100%. The rendered chart shows **<1%** even though text extraction also returns a stray **0%**. The [method, pp. 4–5][method] references ISO 14040, 14044 and 14067, IPCC AR6 GWP100, product-specific modeling and industry averages. WSE retains Apple’s estimates with their printed precision. A shipment total cannot be added to this estimate without reconciling the overlapping transport boundary and units.

Two **35%** headlines describe different quantities. [Note 2][weight] explains the manufacturing energy estimate using prior fiscal year program purchases and supplier allocations at launch. A specific supplier still needs its own metered allocation and eligible procurement records. Note 3 compares how many ten-unit boxes fit on a pallet against iPhone 16. The US is among the locations with different savings. Applying 35% to US freight emissions would have no support.

## What reached customers?

Apple [announced][launch] the base model on 9 September 2025. Its [Taiwan announcement][tw] listed NT$29,900 as the starting price and 19 September as the first availability date. Apple [reported the worldwide store debut][retail] on 19 September. No source here connects a shipment or customer to a specific supplier, demonstrates a price premium or assigns the US footprint to Taiwan.

The [recycler guide, pp. 3–4 and 8][guide] maps components such as the battery to specialist treatment guidance and references EU Directive 2012/19/EU Annex VII. To close an actual loop, obtain the applicable local requirements, collection receipt, authorized processor record, recovered mass and onward allocation. Use batch identifiers wherever possible. Customer identities are unnecessary for this research.

## Recheck the evidence

[Six receipts](product.json) identify the public Apple sources. [Acquisition records](phone.json) list UTC times and byte counts for 12 December 2026. All six HTTP 200 bodies matched the reported lengths. The PDFs parsed as 5, 44 and 10 pages respectively. Compare SHA-256 against the complete body before checking the cited page, table or paragraph. On the product chart, follow the colored legend visually. The edition month comes from the PDF metadata and filename. The introduction date does not establish when this exact PDF became available. The server reported a 2 October 2025 modification date. Newsroom pages can change even if their article dates remain fixed.

Apple retains rights to its documents. This record uses references, selected figures and independent summaries. No source files, complete standards, private terms or company approvals are supplied. Practitioner review remains open.

**中文摘要。** 美國版 iPhone 17（256GB）的生命週期排放估計為 55 公斤 CO₂e。運輸占 4%，無法直接套用到某批貨。美國零售包裝的纖維重量計算排除黏著劑，但化學品規範涵蓋黏著劑配方。若合約採用 N 版規範，通過資格審查後變更配方，仍須事前通知、提供相關測試報告並取得 Apple 書面同意。

[chart]: https://www.apple.com/environment/pdf/products/iphone/iPhone_17_PER_Sept2025.pdf#page=2
[method]: https://www.apple.com/environment/pdf/products/iphone/iPhone_17_PER_Sept2025.pdf#page=4
[weight]: https://www.apple.com/environment/pdf/products/iphone/iPhone_17_PER_Sept2025.pdf#page=5
[rss]: https://www.apple.com/environment/pdf/Apple_Regulated_Substances_Specification.pdf#page=2
[wet]: https://www.apple.com/environment/pdf/Apple_Regulated_Substances_Specification.pdf#page=14
[change]: https://www.apple.com/environment/pdf/Apple_Regulated_Substances_Specification.pdf#page=18
[minerals]: https://www.apple.com/environment/pdf/Apple_Regulated_Substances_Specification.pdf#page=21
[tests]: https://www.apple.com/environment/pdf/Apple_Regulated_Substances_Specification.pdf#page=25
[waiver]: https://www.apple.com/environment/pdf/Apple_Regulated_Substances_Specification.pdf#page=26
[launch]: https://www.apple.com/newsroom/2025/09/apple-debuts-iphone-17/
[tw]: https://www.apple.com/tw/newsroom/2025/09/apple-introduces-iphone-17/
[retail]: https://www.apple.com/newsroom/2025/09/the-latest-iphone-apple-watch-and-airpods-arrive-in-apple-store-locations/
[guide]: https://www.apple.com/recycling/recycler-guides/pdf/products/iphone/iPhone_17_Recycler_Guide_English.pdf#page=4
