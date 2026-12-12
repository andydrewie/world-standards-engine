# Could a different decision have helped?

[Rehearse the delivery decision](https://andydrewie.github.io/world-standards-engine/replay/) · [用電成長](https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant#power) · [Challenge the results](../tests/replay/challenges.md) · [Evidence and verification](../runs/replay/README.md)

Start on 5 August 2018. Would you tell every customer that the original dates still hold? Pick a response, move one day and see what changed. Print the brief. Then reveal the later accounts. Changing a promise can affect a customer's options, expedite expense and late fees. Preventing damage to production is an earlier decision with a different cost base.

**How much did WSE save?** Unknown in every case. Public records establish actions and outcomes. We have no contemporaneous alternative bids, actual WSE intervention or matched control. The examples below identify specific decisions worth testing with an authorized team. The six entry dates are analytical cutoffs. No participation or meeting on those dates is assumed.

| Public review window | Decision that could change | Discriminating evidence |
|---|---|---|
| [TSMC, 5 Aug 2018](../research/replay/continuity/README.md) | Prepare a provisional recovery range and verify dates order by order. | Match lots to qualified tools, reserved capacity, transport and customer terms. An aggregate recovery percentage cannot confirm one order. |
| [UMC, 31 Dec 2024](../research/replay/value/README.md) | Price a flexible power tranche while awaiting firm delivery. | At the FY23 load, 531,571 more eligible MWh would reach 25%. Confirm forward demand and attribute ownership before buying. |
| [Formosa Petrochemical, 10 Sep 2024](../research/replay/mailiao/README.md) | Escalate the trial milestone and evaluate bridge water and reliable power. | 96% construction and a pending extension cannot prove trial completion. The later order for NT$300,000 cannot price the delay. Preserve two different filing references and the unresolved meter discrepancy. |
| [TSMC, 21 Apr 2023](../research/replay/power/README.md) | Separate the company's intended half of a joint commitment from the supplier invitation. | A NT$0.10/kWh price difference on 500 GWh changes annual cost by NT$50m if delivered in full. Actual pricing, settlement and avoided emissions remain unverified. |
| [UMC, 31 Jul 2016](../research/board/rights.md) | Require independent clearance of each design input before releasing a draft. | The May filing disclosed the cooperation project. The subsequent criminal record describes management overriding a warning. A second alert alone might make no difference. |
| [Taipei Fubon Bank, 31 Dec 2007](../research/replay/bank/sources.json) | Gate activation of a revised offshore banking schedule. | Verify the bank, version and regulator approval. Article 9(4) speaks to operating within the approval. Circulating a draft is a distinct act. The 2012 disposition concerns the bank, separate from its listed parent. |

## Conditional value

[Cost test](https://andydrewie.github.io/world-standards-engine/replay/#cost) takes the [NT$2,596,046 thousand recognized expense](https://investor.tsmc.com/sites/ir/financial-report/2018/2018Q3-E-consolidated.pdf) from Note 38. Count that loss once. Keep the quarterly revenue timing estimates and eventual shipment recovery separate. The screen asks what a **pre-event** safeguard would have had to prevent, on top of controls already in place.

For an assumed one-period spend of NT$100m and assumed incremental prevention of 1% to 5%, the conditional net is **−NT$74,039,540 to +NT$29,802,300**. Divide spend by the positive loss base for the break-even share of about 3.852%. These inputs are invented sensitivity tests. No probability, impact on recurrence, discounted value or net savings is estimated. Include implementation cost, delays and replacement risk before considering reliance. The [17 dispositions](../research/board/incidents/README.md) stay in an independent latest view, including a revoked order. Do not aggregate, translate currencies or infer payment. [EVA's fleet comparison](../research/replay/value/eva.md) illustrates why a social value also needs its own category.

## Growing electricity demand

[Power planner](https://andydrewie.github.io/world-standards-engine/replay/#power) holds or increases service demand. Procurement should verify peak MW, hourly supply, outage tolerance, backup, permits, delivered price, geography and certificate retirement separately. Efficiency can support more production on available capacity. Here annual demand can grow even when a project saves electricity relative to its baseline.

- **UMC parent.** FY24 to FY25 reconstructed electricity rose 2,904,007 → 3,116,704 MWh. Reported market-based Scope 2 fell 1,334,802 → 1,280,964 tCO₂e. The separate five-company foundry perimeter reports approximately NT$729m in program benefits. The full operational-control group has a third boundary. [Eight transformed facts](../research/replay/xbrl/README.md) preserve the parent perimeter.
- **TSMC.** Approximate issuer electricity rose 25,550 → 28,770 GWh. Scope 2 intensity per wafer layer fell 16.8% while market-based tonnes rose 1.58%. Consult the [boundary and location-based series](../research/replay/power/sources.json). Compare annual directions within each series. Population, output and mix can change.
- **Hypothetical Taiwan site.** Given MWh × tCO₂e/MWh, 10% more purchases require a factor more than 9.09% lower to cut absolute allocated emissions. From 494 g/kWh, equality is exactly 4940/11 g/kWh. The [MOEA public retailer factors](../research/replay/grid/README.md) are annual allocation values. A contract does not establish grid effects. The 2025 split requires a tariff class. The browser compares the prior two years or a stated assumption.

## How to reproduce a cutoff

Install Python 3.12, [Elan](https://lean-lang.org/install/) and the locked project dependencies. From a clean checkout run the following.

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
lake build Wse wse-eval wse-evidence
python -m wse.retrospective at tsmc-recovery 2018-08-05
python -m wse.retrospective at umc-growth 2026-08-06
python -m wse.retrospective cost 2596046000 0.01 0.05 100000000
python -m wse.retrospective power 100000 0.494 110000 0.474
python -m wse.distributions
python -m research.replay.trial.run demo
python -m apps.replay.build --output /tmp/wse-replay
python -m tests.replay.history /tmp/wse-replay
python -m http.server 8099 --bind 127.0.0.1 --directory /tmp/wse-replay
~~~

Use a fresh output directory. Open [the local reader](http://127.0.0.1:8099/). Case IDs are filenames in [the case directory](../cases/replay/) except `debriefs.json`. Omitting the date selects the case entry date. Use `?` in quotes for an unknown numeric input. The CLI returns rational numbers as exact strings. Cost accepts TWD or USD in one analysis. Power takes MWh and tCO₂e/MWh. The reader uses integer percentages, g/kWh and integer-currency endpoints for these fixed examples. Rounding is for presentation. [Tests and actual build](../runs/replay/README.md).

Each record maps a dated source to an analyst-defined question. Public-by dates are inclusive civil day proxies using issuer release, filing, promulgation, publication or conservative edition bounds documented per source. A later archive may preserve an earlier release. They do not establish contemporaneous byte identity, first publication or when the company knew. A question in an earlier packet is a hypothetical review prompt. An unknown date contributes no evidence. One replacement stream corresponds to one proposition, actor and case scope with a fixed review period. Later changes supersede earlier observations within that stream. Treat distinct propositions separately. A contrary finding blocks only the paths requiring the proposition. Unverified or conflicting information leaves those paths open for review.

[The bridge](../wse/retrospective.py) projects the visible subset before hashing or evaluating it. [Lean](../engine/Wse/BoardEvidence.lean) decides fit, latest observations and simulation permission. The existing [decision semantics](../engine/Wse/Semantics.lean) determine each path's narrow status. Python binds the records and performs the financial and power arithmetic. The browser retrieves one precomputed packet at a time. It adds the separate interpretive debrief only at the terminal checkpoint. The December portfolio, costs and power pages explicitly use hindsight. This public exercise is open-book. For a blinded comparison use the [separate freeze and reveal procedure](../research/replay/trial/README.md).

The [company ledger](https://andydrewie.github.io/world-standards-engine/replay/#dividends) is a point-in-time reconciliation for all 20 issuers, separate from the six deep reviews. [TWSE inputs and rights](../research/replay/distributions/README.md) · [Industrial companies](../research/replay/bridges/industrial.md) · [Financial holdings](../research/replay/bridges/banks.md). No use of future shareholder confirmations at an earlier board date is claimed.

## 操作重點

先選擇公司與決策，再選擇模擬行動。按「下一期」逐次查證，或按「揭開後續證據」檢視事後分析。原始憑證及資料日期列在下方。當日 JSON 只收錄該時點的評估，請另行列印以保留分頁中的模擬選擇。六個深度案例與二十家公司的分派紀錄分開計算。

「用電成長」允許增加用電且維持服務。請分別檢查用電、排放總量、排放強度及報導範圍。「成本試算」的比例是假設，無法據此宣稱已替公司節省費用。若要驗證實際價值，請由獲授權的保管人隔離後續結果，先封存原流程與輔助流程的行動、成本及假設，再揭盲比較。勿上傳內部資料。
