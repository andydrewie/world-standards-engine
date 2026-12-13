# Which customer requirements reach this supplier?

**Start with the purchase being proposed.** Identify the customer, supplier entity, facility, work, contract and edition. A buyer may publish a supplier code, incorporate selected terms in an agreement and require a separate specification before accepting an instrument. Each step needs its own support.

## Who buys from Taiwan?

[TSMC names Apple, NVIDIA, AMD, Broadcom and Qualcomm as customers](https://pr.tsmc.com/english/news/3210). Its [financial disclosures](foundry.md) report approximately **78% of 2025 net revenue** from its ten largest customers. The two largest disclosed shares are **19% and 17%** under anonymous labels. The 87% reported for the ten largest in September 2026 concerns receivables. It cannot update that revenue percentage.

This establishes meaningful concentration and credible starting points for decision research. Assigning those anonymous percentages to Apple or NVIDIA would be speculation. A Taiwan-wide ranking would additionally require comparable purchases from Taiwan manufacturers by buyer, period, legal boundary and currency, with intercompany flows removed. The sources checked do not disclose that ranking.

### One documented chain

1. Apple names Taiwan Semiconductor Manufacturing Company on [its FY2022 supplier list, p. 21](https://www.apple.com/supply-chain/pdf/Apple-Supplier-List.pdf#page=21). The locations shown include Taiwan, Shanghai and Washington. [NVIDIA](foundry.json) separately reports using TSMC and Samsung for wafers.
2. TSMC imposes its own [supplier standards and evidence requirements](foundry.md). Its [2026 awards](https://pr.tsmc.com/english/news/3355) include Pegatron for IT services. Pegatron also appears on Apple's own list for a different activity and geography.
3. Before passing a customer requirement to a particular subcontractor, obtain the work order, product or service mapping, site, applicable terms and required flow-down. Nothing here connects a particular IT engagement or lot to an Apple or NVIDIA order.

## Public evidence across the 20 profiles

| Dated record | Taiwan issuer name matches | What it can establish |
| --- | --- | --- |
| [Apple FY2022 manufacturing supplier list](apple-list.json) | ASE Technology Holding, Compal, Delta, Hon Hai, Pegatron, Quanta, TSMC, Wistron | Eight historical supplier names and listed manufacturing locations. The 98% of direct global spend figure applies to Apple's full list. |
| [Apple March 2022 electricity commitments](../apple/supplier.md) | ASE Technology Holding, Compal, Hon Hai, Pegatron, Quanta, TSMC, Wistron | Seven public commitments. An issuer-wide energy percentage cannot prove full coverage for Apple manufacturing. |
| [Apple March 2025 fluorinated gas commitments](../apple/supplier.md#a-second-commitment-has-a-different-boundary) | TSMC and UMC | A separate undertaking for qualifying facilities. It cannot establish an electricity result or contract price. |

Nine distinct issuer profiles appear across these three records. Eleven have no confirmed match in this limited join. An unmatched name leaves the relationship open. The [crosswalk](../../../wse/customers.py) links every profile to its own two existing research questions without copying any positive evidence into a new packet.

~~~sh
.venv/bin/python -m wse.customers 2330
.venv/bin/python -m wse.customers --source apple-list-fy2022
.venv/bin/python -m wse.customers --source apple-2022
.venv/bin/python -m wse.customers --source apple-gas-2025
~~~

## Which standards would change a decision?

| Decision | Public evidence of use | WSE treatment |
| --- | --- | --- |
| Make an electricity claim to Apple | [Supplier Standards v5 §§3–6, 8](../apple/requirements.md). Check the customer specification and supplier-specific instruments. | [Executable](../apple/README.md) quantity balance, scoped attestations, revisions and bid economics. No complete code or instrument certification. |
| Qualify for TSMC work | [Supplier Code and Standards](foundry.md) build on RBA and require risk review, including communication to the next tier. Major raw material suppliers face ISO 9001 requirements. | Documented intake questions. Obtain relevant contract scope, certificate, issuing body, dates and corrective records. |
| Accept fab equipment | TSMC reports [SEMI E187 for equipment suppliers and S8 for new tools](foundry.md). Equipment safety, cybersecurity certification and actual configuration acceptance are different questions. | The current equipment editor tests selected change controls using [NIST references](../acceptance-sources.md). It cannot confer SEMI conformity. |
| Support a TSMC facility-system claim | [TSMC describes ISO 14064 inventories and third-party verification for facility system suppliers](foundry.md). | Check the exact entity, edition, reporting population and engagement separately. The existing [Scope 1 review](../../../docs/SCOPE.md) tests evidence fit for its own policy. |
| Respond to NVIDIA assurance requests | [FY2026 report, p. 21](https://images.nvidia.com/aem-dam/Solutions/documents/NVIDIA-Sustainability-Report-Fiscal-Year-2026.pdf#page=21). RBA-Online, annual questionnaires and biennial third-party onsite VAP audits are described. | Research mapping only. A shared audit can carry open findings. Check the assessed facility, date and corrective closures. |
| Start Microsoft contract work | [Supplier Security and Privacy Assurance](https://www.microsoft.com/en-us/procurement/sspa) covers relevant supplier use of personal or confidential data or AI systems. New in-scope suppliers complete the process before work. Independent assessment depends on profile. | [Source records](assurance.json) for the March 2026 guide and DPR v12. No specific Taiwanese award or Microsoft status inferred. |
| Approach SpaceX | [Public intake asks about ISO 9001 and AS9100](spacex.md). | No verified mandatory cybersecurity clause, relative strictness ranking or Taiwan award in the evidence reviewed. Request the actual purchase terms through an authorized channel. |

The relevant distinction for a supplier is whether a missing item prevents bidding, prevents starting work, calls for correction or only limits what can be claimed publicly. Document that link before assigning financial consequences. These are buyer statements about use. Access to the complete standards, private specifications, contracts, independent assurance and practitioner interpretations remains separate.

**中文摘要。** 台積公司公開列出 Apple、NVIDIA、AMD、Broadcom 和 Qualcomm 等客戶。2025 年前十大客戶佔營收約 78%，其中 19% 與 17% 的客戶未具名。不得據此推定特定買家排名。Apple 三份不同時期的資料共比對到九家台灣企業。供應關係、承諾、實績、訂單和廠區須分開查核。台積公司的供應商要求須依品項及合約確認，不能把上游客戶的所有規範直接套用到下一層。
