# Which company handles this phone?

**Chunghwa Telecom offers the iPhone 17 in Taiwan. Its product page identifies a retail SKU. Apple names carriers for other markets. None of those disclosures tells us who moved a particular Taiwanese order.** Ask the seller for the dispatch record before attributing the shipment, promising an arrival date or claiming an emissions reduction.

[Source receipts](distribution.json) · [Product boundary](product.md) · [Compare two routes](freight.md)

## Follow an order through four handoffs

| Decision | What the public evidence supports | What a team still needs |
| --- | --- | --- |
| Plan the shipment | [Apple, p. 33][transport] describes factory consolidation, ocean freight, hybrid ocean and air on selected routes, and electric vehicles. [Appendix B, p. 100][method] covers land, sea and air, including transfers between manufacturing sites, distribution hubs, customers and recycling facilities. | A logistics lead should match the actual packing list and dispatch lot to each leg, including transshipment, route, carrier, service and dates. The public description covers multiple products. |
| Identify the retail channel | [Chunghwa Telecom’s online store][cht] advertises 256GB and 512GB models. [SKU 000100006715][sku] identifies Apple iPhone 17 256GB-TWN. Its purchase panel describes home delivery. | Match the regional configuration to the buyer order, seller, stock and receiving location. Confirm with the seller before promising availability. The [US launch footprint](product.md) cannot be copied to the Taiwan SKU solely because storage matches. |
| Confirm receipt | [Apple Taiwan][tw] describes store pickup and shipment notification. The email for an Apple delivery identifies the carrier, tracking number and date. | Match the dispatch to proof of receipt and any agreed signature exception. A Chunghwa order needs Chunghwa’s records. A mobile network operator selling a device does not identify the freight carrier. |
| Account for the returned phone | [Chunghwa’s linked terms][return] name 神腦國際 (Senao International) in a trade-in for a **different, older device**. The terms transfer ownership when the transaction concludes. | Confirm accepted terms, inspection, handover and destination. Request evidence of reuse or treatment before claiming recovery. A voucher cannot establish recycled content in the new phone. |

**What changes across markets?** [Apple Australia][au] describes orders shipped by TNT and Australia Post. It distinguishes a business signature waiver for TNT from Australia Post service without a signature requirement. [Apple US][us] points to FedEx Delivery Manager and UPS MyChoice for possible additional options. Neither page identifies a carrier for a specific order. A missing signature alone cannot establish non-delivery. Confirm the actual service terms and delivery event.

## What would change a public claim?

- **Pallets.** Apple reports that iPhone 17 packaging fits 35% more units on a pallet than iPhone 16. [Note 38][notes] compares 10-unit boxes and identifies ten locations with different results, including South Korea and the US. The change in capacity cannot establish an equal percentage reduction in trips or emissions. Obtain pallet configuration, utilization and actual loads.
- **Emissions.** For the year ended 28 September 2024, [Apple’s 2025 CDP response][cdp] reports 61,000 t CO₂e upstream and 1,888,900 t downstream. It explains that some direct and third-party retail shipments fall into its upstream figure and some deliveries to its own stores fall into downstream. The sum of 1,949,900 t is 100 t below the [FY2024 comparative of 1,950,000 t][inventory], consistent with rounding. Retain both reported values. The same table reports **2,370,000 t for FY2025**. These totals cover Apple product transport across its business. Verify who bought the freight, asset control, accounting boundary and allocation before [estimating an individual route](freight.md). Avoid adding a shipment twice to a product footprint.
- **Trade-in.** [Chunghwa’s iPhone terms][return] describe a NT$2,000 incentive for specified older devices and qualifying 5G plans from NT$999 per month. The page title mentions stores, while the iPhone text refers to the online store and note 4 excludes local service locations. Confirm channel and validity before quoting. The terms require preparation including removing the SIM and erasing data. An authorized reviewer should retain a scoped reference to completion, without copying personal identifiers or device contents into this map.
- **Recovery.** [Apple, pp. 48–49][recovery] separately describes Atea collecting end-of-life iPhones for Daisy in the Netherlands and US Staples drop-offs going through screening for further processing. Apple describes third-party assessments against its supplier code and encourages recycler certifications such as R2, e-Stewards and WEEELABEX. Check the actual facility, certificate scope and processing record. The Taiwan voucher gives no evidence that a phone reached either program.

## Verification and limits

The [register](distribution.json) gives the original URL, exact locator, SHA-256 of the retrieved body and limit for each source. All acquisitions were on **12 December 2026 UTC**. PDF dates identify editions. Undated pages use null and remain subject to change. The original Chinese text controls the Taiwan readings. These are research interpretations. Practitioner review and individual order records remain open.

| ID | UTC | Bytes |
| --- | --- | ---: |
| move-epr | 22:29:30 | 16,209,103 |
| move-cdp | 22:30:13 | 1,455,693 |
| move-tw | 23:15:42 | 212,830 |
| move-us | 23:15:42 | 217,901 |
| move-cht | 23:18:18 | 643,100 |
| move-senao | 23:18:46 | 193,073 |
| move-cht-sku | 23:18:49 | 351,858 |
| move-au | 23:19:42 | 234,351 |

The [two PDF receipts](../decision/apple/requirements.json) identify the same copies. Check HTML by heading and SKU as live pages may change between requests. Apple’s Taiwan trade-in partner page returned HTTP 403 and the linked support route returned HTTP 429. Confirm that separate program through current authorized terms if relevant. The Chunghwa offer cannot answer an Apple Trade In eligibility question. Apple, Chunghwa Telecom and other publishers retain their respective rights. This research provides factual references and original summaries. Redistribution rights to the originals are unestablished.

**中文摘要。** 中華電信網路門市列出 iPhone 17 256GB-TWN，商品編號為 000100006715。要確認特定訂單的承運人、交付狀態或運輸排放，仍須核對出貨與簽收紀錄、路線和分攤資料。舊機換購條款提到交易成立後舊機所有權移轉給神腦國際。這不能證明該機已回收處理或交給 Apple 的 Daisy 系統。不同市場與通路的條件應分別核對。

[transport]: https://www.apple.com/environment/pdf/Apple_Environmental_Progress_Report_2026.pdf#page=33
[recovery]: https://www.apple.com/environment/pdf/Apple_Environmental_Progress_Report_2026.pdf#page=48
[inventory]: https://www.apple.com/environment/pdf/Apple_Environmental_Progress_Report_2026.pdf#page=76
[method]: https://www.apple.com/environment/pdf/Apple_Environmental_Progress_Report_2026.pdf#page=100
[notes]: https://www.apple.com/environment/pdf/Apple_Environmental_Progress_Report_2026.pdf#page=112
[cdp]: https://www.apple.com/environment/pdf/Apple_CDP-Corporate-Questionnaire_2025.pdf#page=81
[cht]: https://www.cht.com.tw/home/apple/iphone/iphone17
[sku]: https://www.cht.com.tw/home/consumer/mobservice/device/phones/000100006715
[return]: https://www.cht.com.tw/home/campaign/recycleseno
[tw]: https://www.apple.com/tw/shop/help/shipping_delivery
[au]: https://www.apple.com/au/shop/help/shipping_delivery
[us]: https://www.apple.com/shop/help/shipping_delivery
