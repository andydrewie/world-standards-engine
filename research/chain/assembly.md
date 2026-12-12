# Can one approved wafer supplier stand in for another?

**Check the factory, the material and the order separately.** In [GlobalWafers’ purchasing process, p. 1][evaluation], a vendor can make the approved list before sampling or material approval. The order follows those steps. Acceptance inspection follows delivery. Its second page tracks quality and delivery or service each month. Buying teams need to know which step is complete.

[Machine-readable sources](assembly.json) · [Buyer requirements](../decision/network/foundry.md) · [Product record](product.json)

## What the component makers disclosed

| Handoff | Public evidence | Evidence still needed for one phone |
| --- | --- | --- |
| Silicon to wafer | [Apple, 6 August 2025][amp] names Hemlock Semiconductor among silicon sources for GlobalWafers America in Sherman, Texas. [GlobalWafers][gwa] identifies the US subsidiary and its 300 mm wafer partnership with Apple. | Source and input batch, transformation record and wafer lot. Multiple silicon sources are possible. |
| Wafer to chip | Apple described planned use at TSMC Phoenix and Texas Instruments. It associated Applied Materials tools from Austin with the TI facilities. [GlobalWafers’ Q3 2026 results][results] report Texas shipments while customer qualification continued. | Customer order, fab receipt, material release and lot history. Shipment growth identifies no individual customer. Never transfer the TI tool evidence to TSMC. |
| Chip to package | [Apple, 20 October 2026][update] identifies TSMC Arizona chips for products including iPhone. In 2025 Apple assigned a **future** packaging and test role to Amkor in Peoria. [Amkor’s Q3 2026 filing, p. 41][amkor] still described construction in Arizona. | Operating site, qualified package and test process, die-to-package records and outgoing lots. Amkor's Vietnam deliveries cannot close this gap. |
| Parts to phone | Apple also identifies Corning glass and Coherent laser technology. [Its 2026 report, PDF p. 2][india] locates iPhone assembly in India. An [earlier audit announcement][factory] names Foxconn final assembly facilities in China in 2012. | Product revision, bill of materials, actual subcontractor, line, test release and lot-to-shipment record. These independent observations cannot locate assembly of a particular iPhone 17. |

**Why this matters commercially.** On [6 November 2022][delay], Apple reported lower capacity at the main iPhone 14 Pro and Pro Max assembly facility in Zhengzhou. It expected reduced shipments and longer customer waits. The operator went unnamed. Recheck the promised delivery window after a disruption before offering a substitute. This event gives no estimate of preventable loss.

## What travels back up the chain?

1. **Apple → suppliers.** [Code v5][apple] p. 4 and §6.3 include indirect supply and subcontractors. Apple reserves applicability decisions. Where the Management Systems standard applies, p. 16 §§3–7 require tracking applicable requirements, at least annual assessments or audits and a fresh risk assessment after major changes in law, customer requirements or operations. Check the work, edition and site. Keep worker identities and confidential commercial records out of public diagrams.
2. **TSMC → its suppliers.** [Supplier Code §E12][code] requires communication and monitoring at the next tier and traceability to raw materials. [Standards v3 §E4, pp. 97–99][tier] describe contract or purchase order terms, high-risk assessment, correction and verification. RBA VAP is one assessment route. **Passing on requirements does not grant authority to delegate the work.** For work TSMC expects the supplier to perform itself, the English Code p. 13 prohibits delegation. The [Chinese p. 13][zh] expressly qualifies this with TSMC consent. Confirm the controlling text and executed terms before substituting a processor.
3. **GlobalWafers → its suppliers.** [The supplier declaration][silica] defines the buyer to include qualifying majority-held affiliates. Verify entity, ownership and signature. Sections 6–7 call for silica origin documentation, cooperation with origin requests linked to customs investigations and next-tier green procurement. Section 6.4 describes the specific sourcing preference as voluntary. Declaration I–II addresses monitoring and a five-business-day response to a request for written self-assessment. Obtain the actual request and applicable business calendar.

## A practical test for certificate reuse

[SGS IATF 0601874][hsinchu] covers wafer manufacture in Hsinchu and excludes product design under §8.3. It gives 13 April 2026 to 12 April 2029, subject to satisfactory surveillance audits. [JQA IATF 0539849][niigata] covers design **and** manufacture at GlobalWafers Japan’s Niigata plant (PDF pp. 1–2, renewed 23 August 2024, expiry 22 August 2027). These IATF 16949:2016 certificates cannot establish coverage at Sherman or an Apple qualification requirement. Check current status with the certifier.

**中文重點。** 合格廠商、合格物料、訂單與到貨驗收是不同關卡。台積公司要求供應商向下一層傳達規範並監督執行情形。若原本約定親自履約，改由他廠代工前應核對中英文條文、適用合約與同意文件。新竹廠證書排除產品設計，日本新潟廠證書則涵蓋設計與製造。兩者都無法證明美國德州廠已獲客戶核准。

## Recheck the sources

Acquired 12 December 2026 UTC. [Receipts](assembly.json) use SHA-256 of downloaded bodies. Apple v5 uses its effective date, TSMC v3 its cover date and Amkor its filing date. The GlobalWafers template gives no effective date. Its URL path and PDF metadata differ in year. Preserve an executed copy for applicability. The GlobalWafers partnership article is dated 6 August in the text and 7 August in the news index.

| Receipt | UTC | Bytes |
| --- | --- | ---: |
| make-amp | 22:33:17 | 206541 |
| make-update | 23:17:03 | 197323 |
| make-amkor | 23:16:38 | 1738344 |
| make-india | 22:29:30 | 14683387 |
| make-foxconn | 23:18:07 | 126089 |
| make-zhengzhou | 23:18:01 | 137506 |
| make-code | 22:28:38 | 2175646 |
| make-tier | 22:32:49 | 917762 |
| make-silica | 23:20:34 | 534466 |

Additional public checks, same date. The [foundry register](../decision/network/foundry.json) covers both TSMC Code editions in English and Chinese. The [quality index][quality] links the certificates. For Japan, inspect the scanned certificate and appendix visually.

| Document | UTC | SHA-256 |
| --- | --- | --- |
| [Partnership announcement][gwa] | 23:21:47 | `587478ec39b139eeba462b2e22afcf58e494d61f93b63a4bfe263a76b0fe5c5f` |
| [Q3 2026 results][results] | 23:21:24 | `f32722cc4a091a644b9f3c075786f8e5d7721b4a96ca3783904face5fa3a89ba` |
| [Supplier evaluation][evaluation] | 23:20:33 | `90a0fd06864dc06ac2d8c58ddea0e3331d4b4d13ffb6587082461434b943fb39` |
| [Hsinchu certificate][hsinchu] | 23:20:31 | `c6b1d41d8eda39ffc44a100b015ffe93c242b3cd29d83a23331c27422d4294e0` |
| [Niigata certificate][niigata] | 23:20:32 | `8563a08913a3c766571a04fe6f17c45080e1ab783d0df1cff8cf499ef457e4df` |

Public references and independent summaries only. Original documents remain with their publishers. No reproduction rights, participation or operational clearance inferred. Research interpretation by Codex. Practitioner and counterparty review remain open.

[amp]: https://www.apple.com/newsroom/2025/08/apple-increases-us-commitment-to-600-billion-usd-announces-ambitious-program/
[update]: https://www.apple.com/newsroom/2026/10/apple-announces-american-manufacturing-program-partners-for-latest-iphone-lineup/
[amkor]: https://www.sec.gov/Archives/edgar/data/1047127/000104712726000052/amkr-20260930.htm
[india]: https://s203.q4cdn.com/367071867/files/doc_downloads/gov_docs/2026/Apple-Supply-Chain-2026-Progress-Report.pdf#page=2
[factory]: https://www.apple.com/newsroom/2012/02/13Fair-Labor-Association-Begins-Inspections-of-Foxconn/
[delay]: https://www.apple.com/newsroom/2022/11/update-on-supply-of-iphone-14-pro-and-iphone-14-pro-max/
[apple]: https://s203.q4cdn.com/367071867/files/doc_downloads/2025/11/Supplier-Code-of-Conduct-and-Supplier-Responsibility-Standards.pdf#page=16
[code]: https://esg.tsmc.com/file/public/Supplier_Code_of_Conduct_e.pdf#page=13
[zh]: https://esg.tsmc.com/file/public/Supplier_Code_of_Conduct_c.pdf#page=13
[tier]: https://esg.tsmc.com/file/public/Supplier_Sustainability_Standards_e.pdf#page=105
[silica]: https://www.sas-globalwafers.com/wp-content/uploads/2024/05/Supplier-Code-of-Conduct-and-Suppliers-Declaration_EN-1.pdf
[evaluation]: https://www.sas-globalwafers.com/wp-content/uploads/2020/08/GWC_Supplier-Evaluation-and-Management-Process.pdf
[gwa]: https://www.sas-globalwafers.com/en/gwc_news_en_20250807/
[results]: https://www.sas-globalwafers.com/en/globalwafers-reports-q3-2026-results/
[quality]: https://www.sas-globalwafers.com/en/quality-certification-en/
[hsinchu]: https://www.sas-globalwafers.com/wp-content/uploads/2020/11/GWC-Hsinchu-IATF16949-certification-20260413-20290412.pdf
[niigata]: https://www.sas-globalwafers.com/wp-content/uploads/2021/06/IATF16949_GWJ-2024-2.pdf
