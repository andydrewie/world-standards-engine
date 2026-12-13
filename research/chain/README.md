# Follow a phone

**What changes when a supplier changes?** A buyer promises a product, a price and a delivery date. Its suppliers also buy materials, equipment and services. Follow one proposed change in both directions to see what a supplier needs to establish and what a customer can still rely on.

Open the [decision brief](https://andydrewie.github.io/world-standards-engine/), then choose **Follow a phone** to inspect the map.

[**Download the interactive reader**](../../runs/chain/phone.html?raw=true) · [Start a local review](../../docs/CHAIN.md) · [Review the source links as data](map.json) · [繁體中文](#追溯一支手機)

<picture>
  <source media="(max-width: 699px)" srcset="../../docs/media/chain/route-en-small.svg">
  <img src="../../docs/media/chain/route-en.svg" width="100%" alt="Materials → refining → components → assembly → transport → retail → use → recovery. Recovered material can become a new input after verification.">
</picture>

Select any stage, inspect a source and try **Order details**. The map draws on 37 primary records available for this research on 12 December 2026. It combines different programs, products, markets and years. Every individual shipment remains unverified. The order examples are fictional and evaluated separately.

## One box, two decisions

The [iPhone 17 report, p. 5 note 5](https://www.apple.com/environment/pdf/products/iphone/iPhone_17_PER_Sept2025.pdf#page=5) excludes adhesives, inks and coatings when calculating US retail packaging weight. Yet [Apple's regulated substances specification, §6.1](https://www.apple.com/environment/pdf/Apple_Regulated_Substances_Specification.pdf#page=18) requires advance notice, testing and prior written consent for the covered post-qualification change. Confirm which edition the buyer actually incorporated.

| What the team proposes | What can still stand | What to do next |
| --- | --- | --- |
| Switch the adhesive while keeping the included packaging weights fixed | The fiber weight calculation | Recheck the formulation, tests, notice, consent and product estimate. Keep the approved adhesive available. |
| Supply updated tests, notice, material assessment and estimate | The updated evidence supports those questions | Obtain written consent. A refusal blocks the change. |
| Substitute a processor | The earlier delivery evidence | Recheck processor, component and resulting footprint. Verify lot origin and whether the original qualification still covers this process. |
| Expedite one tonne by air | The material finding | Reconfirm the route, receipt window, transport method and product estimate. Check the cost against the value of earlier delivery. |

The [freight example](freight.md) saves **20 days** at an added **US$4,500** and **4,590 kg CO₂e**. The shipment details and prices are assumptions. The same freight movement can require different reporting treatment depending on who purchased it and when control passed. No observed Apple shipment or product footprint is inferred.

## Follow the evidence

| Stage | What we can trace | Where the trail stops |
| --- | --- | --- |
| [Materials](upstream.md) | RESOLVE identifies a project site at Jack Wade Creek in Alaska. Apple describes tracing Salmon Gold to a refiner and using the program’s gold. | Multiple customers participated. The disclosures do not tie an individual device to that creek. |
| [Processing and finance](upstream.md) | MP Materials and Apple describe a planned recycling and magnet supply route. The [September 2026 filing](mp-facts.json) identifies US$4.2m current and US$75.8m noncurrent liabilities associated with Apple. | The US$80m balance cannot establish cash collected, shipment, revenue or acceptance. The agreement date differs by a day across records. |
| [Components](assembly.md) | Hemlock is one of the identified silicon sources for GlobalWafers America. Apple announced planned wafer use at TSMC Arizona. TSMC is also a buyer with its own supplier code. | A production announcement cannot assign a wafer lot. A supplier’s [automotive certificate](automotive.md) has a site and a defined scope. |
| [Assembly](assembly.md) | Apple identifies iPhone assembly in India and separately documents a 2022 disruption at a Zhengzhou facility for two iPhone 14 models. | The manufacturer, plant and build of a particular iPhone 17 require their own records. |
| [Freight](distribution.md) | Apple describes multimodal transport. The Australian store names TNT and Australia Post. | Determine the operator for a Taiwan shipment from its own dispatch and receipt. |
| [Retail](distribution.md) | Chunghwa Telecom offers iPhone 17 256GB-TWN under SKU 000100006715. | The offer cannot establish a sale or transfer the US product estimate. |
| [Use](product.md) | Apple models 55 kg CO₂e for the US 256 GB iPhone 17 at launch, including three years of use. Its 512 GB total is 61 kg. | Charging is modeled. The 4% transport share is not an individual lane factor. |
| [Recovery](distribution.md) | Chunghwa’s program describes transfer of an older phone to Senao. Apple separately identifies an Atea collection route to Daisy in the Netherlands. | A voucher, title transfer and actual material recovery each need separate evidence. There is no established link between these programs. |

## From buyer policy to a work list

A supplier can pass requirements to the next tier through an applicable contract or purchase order. Verify which terms were communicated, accepted and assessed. TSMC’s [English and Chinese texts](assembly.md) also show why a duty to communicate must be kept separate from permission to delegate work.

The [review model](../../cases/chain/policy.json) starts from declared commitments and changed activities. Select additional checks individually or inspect the entire reviewed set. Results distinguish the order requirements from voluntary extensions, preserve unaffected conclusions and name who needs to act. A source change produces a list of potentially affected checks for review. WSE cannot infer the contents of a private contract or grant release authority.

[Example task list](../../runs/chain/actions.json) · [Independent desk lamp exercise](transfer/README.md) · [Input and agent interface](../../docs/CHAIN.md) · [Prepared records and verification](../../runs/chain/README.md) · [Acceptance criteria](acceptance.md)

## 追溯一支手機

開啟[決策摘要](https://andydrewie.github.io/world-standards-engine/?lang=zh-Hant)並選擇「手機供應鏈」，或[下載離線版](../../runs/chain/phone.html?raw=true)。點選階段可查買賣關係、資料來源、缺口和受影響的承諾。圖中不同年份、地區與計畫的公開紀錄無法證明個別手機的完整供應鏈。

Apple 的美國版 iPhone 17 零售包裝重量計算排除黏著劑，但受管制物質規格仍涵蓋黏著劑。適用該版規格的供應商在認可後變更須事先取得書面同意。即使纖維重量不變，也須重新審查配方、測試與許可。

「測試變更」提供九個已運算的虛構情境。另可在[本機工作區](../../docs/CHAIN.md)新增訂單。自動模式會保留訂單承諾和變更所需項目。自選或全選可擴大範圍。匯出 JSON 可查詢負責角色、適用依據、待補佐證、替代方案及歷次判讀。請以交易與批次編號追溯，勿輸入顧客或員工個資。
