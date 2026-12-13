# Where did the material come from?

**Changing a recycler can leave a recycled-content percentage intact while reopening the evidence for its origin.** For a recycled material, start at the collection or aggregation point. For primary ore, start at the mine. A facility that handles both needs records distinguishing the streams.

[Source register](upstream.json) · [Reported financial facts](mp-facts.json) · [Product and packaging](product.md) · [Freight](freight.md)

## An actual mine site and two buyers

In 2019 [RESOLVE identified a Salmon Gold project partner at Jack Wade Creek, Alaska][creek]. Its work combined recovery of gold from old placer mining operations with reclamation. In 2020 [RESOLVE reported use of Salmon Gold by both Apple and Tiffany & Co.][gold]. [Apple’s 2023 report, pp. 72 and 75][applegold] describes digitally tracing this gold from its origin to a refiner and using it in products.

**Which buyer received the output of that site?** These records connect the site to a program and the program to two buyers. They leave the specific allocation open. Ask for the lot identity, custody transfers, refinery intake and output reconciliation, and the buyer’s allocation before linking a product. A habitat restoration claim separately needs site-specific outcomes, monitoring periods and input from affected communities.

The reports can coexist with [Apple’s later disclosure of incomplete country mapping][sd]. A traceable project covers a smaller population than the full supply chain.

## A named route with a missing shipment

[Apple, 2026, p. 11][supply] and [MP Materials, July 2025][announcement] describe an agreement for recycled rare earth magnets. The seller expected shipments to start in **2027**. The route below is a plan. Assigning these facilities to the September 2025 iPhone 17 launch would be unfounded.

| Step | Published evidence | Record needed to follow an actual batch |
| --- | --- | --- |
| Collection | Industrial magnet scrap and components recovered from discarded products are potential inputs. | Collection or aggregation location, type of scrap, quantity, date, lot and authorized transfer. The public record leaves the collector open. |
| Rare earth processing | MP Materials plans a dedicated recycling line at Mountain Pass, California. [Note 1][quarter] also describes a mine and processing facility there. | Incoming lot, recycled stream, processing yield and allocation. A site name cannot identify the feedstock. |
| Magnet production | The planned route runs from Mountain Pass to MP’s Independence facility in Fort Worth, Texas. | Output batch, transport and receipt records, conversion to magnet lots, tests and customer allocation. |
| Delivery to Apple | The buyer and supplier identify each other. The transaction has a financial record. | Shipping notice, receipt, acceptance, bill of materials and serial or lot mapping to a particular product revision. |

[Apple’s 2026 environmental report, p. 112, notes 2–3][content] reports 100% recycled **rare earth elements** in magnets, excluding replacement and repair inventory and specified excess inventory. The denominator covers the rare earth content. Apple describes an ISO 14021-aligned definition and different levels of verification. This earlier aggregate claim cannot establish that MP supplied a particular device.

## What changes for procurement?

Check the binding order, scope, applicable edition and any written directions. [Apple’s supplier code v5][code], effective 11 November 2025, reserves applicability decisions to Apple. The following questions apply under that edition where incorporated. The agreement above predates it.

- **Purchasing** maps direct and indirect suppliers, traders, processors and origin for relevant materials. Request transaction records linking each transfer. Confirm any separate segregation or audit instruction. See Code §§4.1–4.2, [responsible sourcing §§1–2][mapping] and glossary p. 105.
- **Responsible sourcing** reviews risks to people and the environment across all tiers, including transport, at least annually. A route change can introduce a different transit risk despite an unchanged processor. Check corrective actions, independent verification status and any prior written exception. Verify the applicable worker and community grievance channels and safeguards against retaliation. Keep concerns in a protected system and share only necessary findings. See Code §§5.1–5.3 and [responsible sourcing §§2.4–4.2][risks].
- **The account owner** checks whether the change affects prior disclosures. Under [§5.2, p. 97][notice], significant changes to sourcing and failures in reporting, sourcing, diligence or traceability require prompt notice. Confirm actual delivery of any required notice. For changes after qualification, examine [the separate approval question](product.md).

**A practical scope trap.** Apple’s [2025 Form SD, Item 1.01][sd] describes supplier Conflict Minerals Reporting Templates for tin, tantalum, tungsten and gold. Apple reports that aggregate origin disclosures from processors serving multiple customers limit what it can trace to a particular part. No separate Conflict Minerals Report exhibit was filed. [Apple’s component specification §8.3][components] also covers **cobalt**. A four-metal response alone cannot resolve the cobalt question. Neither list establishes rare earth magnet provenance.

## What can finance corroborate?

| Document | What it establishes |
| --- | --- |
| [MP’s Form 8-K, Item 8.01][agreement] | MP announced a US$500 million supply agreement including US$200 million in agreed prepayments. Adding the two would double count. |
| [September 2026 Form 10-Q, Note 14][quarter] | MP reported US$80 million received **or collectible** under milestone terms. None of that amount had been recognized as revenue. The US$4.2 million current and US$75.8 million noncurrent liabilities reconcile to the US$80 million. |
| [Note 13][quarter] | The Apple prepayment receivable was US$8 million at 30 September 2026 and US$32 million at 31 December 2025. Compare the two dates separately. |

The financial record supports a commercial relationship. It cannot settle the source, performance or acceptance of an individual lot. **One date needs review.** The 8-K gives 15 July 2025 for entry into the agreement. In the 10-Q, fact `f-947` for the US$200 million commitment uses context `c-207` with a one-day period of 14 July 2025. Note 14 says July 2025. Check the signed instrument or an issuer clarification before using a precise agreement date. Preserve both records.

### Reproduce the filing check

With the repository Python environment activated, the first command checks the stored receipt, source binding and arithmetic without fetching anything. The second provisions the originals locally under their publishers’ terms. The third runs Arelle offline.

~~~sh
python -m research.chain.mp_check
python -m research.chain.mp_check --provision
python -m research.chain.mp_check --validate
~~~

Use `--cache-dir PATH` on both of the last two commands to select a private cache. [The checker](mp_check.py) stages SHA-256-checked files separately. A changed document stops the check. Preserve the prior version, compare the source and obtain the expected bytes in a clean cache.

On 12 December 2026 Arelle 2.48.1 processed the original issuer Inline XBRL with 1,372 facts, Unit Type Registry and inconsistent-duplicate checks. All 28 documents resolved with no warnings or errors. [The receipt](mp-facts.json) lists 16 publisher documents from SEC and FASB and 12 bundled schemas. [Three pinned EDGAR transform files](../../adapters/company_ixbrl/manifest.json) come from Arelle’s EDGAR repository. A second, clean acquisition reproduced the result. Checks against the processor output rejected altered customer, context, date, unit, decimals, scale and amount, missing and repeated rows. A damaged filing failed its digest check.

The six selected monetary facts use CIK 0001801368 and `srt:MajorCustomersAxis` with `mp:AppleMember`. Compare the reported unit, scale, precision and period of each before reuse. This is a scoped processor and reconciliation check. It supplies no SEC filing approval, assurance opinion, legal decision or proof of physical custody.

### Source handling

The [ten receipts](upstream.json) retain issuer URLs, exact locators and SHA-256 hashes of full response bodies. On 12 December 2026 UTC, WSE retrieved the Apple Code at 22:28:38 and the environmental and supplier reports at 22:29:00 and 22:29:30 respectively. The SEC Form SD, 10-Q and 8-K were obtained at 23:15:44–45 and the announcement at 23:16:43. The archived 2023 report and RESOLVE pages were checked at 23:22:07–33. The register uses effective dates, filing dates, announcement dates or report edition years. Retrieval times cannot prove availability before retrieval.

Only citations, factual observations, source metadata and analysis are included. Publishers retain rights to originals. Check [FASB GAAP terms](https://xbrl.fasb.org/terms/TaxonomiesTermsConditions.html), [SEC Reporting Taxonomy terms](https://xbrl.fasb.org/terms/SRT_TermsConditions.html) and the linked publishers’ conditions before reuse. No source document, plugin or taxonomy is redistributed. Practitioner review, actual buyer terms, lot records and reliance rights remain open.

**中文摘要。** 阿拉斯加一處礦場參與 Salmon Gold 計畫，該計畫的黃金曾用於 Apple 與 Tiffany & Co. 產品。個別批次流向仍須另查。再生材料應追溯到回收或集貨點。Apple 與 MP Materials 公開了加州回收、德州製作磁鐵的計畫，當時預計於 2027 年開始出貨。這無法證明 2025 年上市的 iPhone 17 使用了該批材料。MP 申報的 8,000 萬美元包含已收或應收的預付款，尚未認列為營收。更換回收商後，須重新查核來源、交易與交接紀錄，以及適用的通知與核准條件。

[creek]: https://www.resolve.ngo/news/salmon-gold-partner-wins-sustainable-development-award
[gold]: https://www.resolve.ngo/news/salmon-gold-and-responsible-minerals-featured-by-apple
[applegold]: https://s203.q4cdn.com/367071867/files/doc_downloads/PreviousProgressReports/Apple_SR_2023_Progress_Report.pdf#page=75
[supply]: https://s203.q4cdn.com/367071867/files/doc_downloads/gov_docs/2026/Apple-Supply-Chain-2026-Progress-Report.pdf#page=11
[content]: https://www.apple.com/environment/pdf/Apple_Environmental_Progress_Report_2026.pdf#page=112
[agreement]: https://www.sec.gov/Archives/edgar/data/1801368/000119312525159093/d904727d8k.htm
[announcement]: https://www.sec.gov/Archives/edgar/data/1801368/000119312525159093/d904727dex991.htm
[quarter]: https://www.sec.gov/Archives/edgar/data/1801368/000180136826000057/mp-20260930.htm
[sd]: https://www.sec.gov/Archives/edgar/data/320193/000114036126023149/ef20073373_sd.htm
[code]: https://s203.q4cdn.com/367071867/files/doc_downloads/2025/11/Supplier-Code-of-Conduct-and-Supplier-Responsibility-Standards.pdf#page=7
[mapping]: https://s203.q4cdn.com/367071867/files/doc_downloads/2025/11/Supplier-Code-of-Conduct-and-Supplier-Responsibility-Standards.pdf#page=95
[risks]: https://s203.q4cdn.com/367071867/files/doc_downloads/2025/11/Supplier-Code-of-Conduct-and-Supplier-Responsibility-Standards.pdf#page=96
[notice]: https://s203.q4cdn.com/367071867/files/doc_downloads/2025/11/Supplier-Code-of-Conduct-and-Supplier-Responsibility-Standards.pdf#page=97
[components]: https://www.apple.com/environment/pdf/Apple_Regulated_Substances_Specification.pdf#page=21
