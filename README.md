# World Standards Engine

**What has to be true before we commit?** World Standards Engine helps a proposal team compare alternatives, test evidence and carry the exact decision into a later review.

[**Replay a real decision**](https://andydrewie.github.io/world-standards-engine/replay/) · [**繁體中文**](https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant) · [Power planner](https://andydrewie.github.io/world-standards-engine/replay/#power) · [Cost test](https://andydrewie.github.io/world-standards-engine/replay/#cost) · [Method](docs/REPLAY.md)

**5 August 2018.** TSMC has recovered about 80% of affected tools. A customer needs a firm date. Would you reconfirm every order? Pick a response before revealing what happened next.

[![Rehearse an order commitment from dated public records and inspect the evidence each response needs.](runs/replay/visuals/decision-1440.png)](https://andydrewie.github.io/world-standards-engine/replay/)

Six reconstructions separate what a public record supported at the time from later outcomes. A [separate ledger](https://andydrewie.github.io/world-standards-engine/replay/#dividends) reconciles 25 distribution records from 20 issuers. The companies are research subjects. Their internal deliberations, participation and savings attributable to WSE remain unknown.

**What if electricity demand grows?** UMC's parent used 7.32% more electricity while market-based Scope 2 fell 4.03%. TSMC reported lower emissions per wafer layer while total market-based Scope 2 rose 1.58%. [Inspect both reporting boundaries](docs/REPLAY.md#growing-electricity-demand), change load and supply assumptions and download the [WSE-transformed parent XBRL](https://andydrewie.github.io/world-standards-engine/replay/umc-parent-xbrl.zip).

先選擇當時的行動，再揭開後續證據。用電增加時，排放總量與強度可能同向或反向變化。[試算用電成長](https://andydrewie.github.io/world-standards-engine/replay/?lang=zh-Hant#power) · [查閱證據與限制](docs/REPLAY.md#操作重點) · [盲測流程](research/replay/trial/README.md)

## Prepare a new decision

[**Prepare a production decision**](https://andydrewie.github.io/world-standards-engine/prepare/) · [**繁體中文**](https://andydrewie.github.io/world-standards-engine/prepare/?lang=zh-Hant) · [Run locally](docs/PREPARE.md) · [Director brief](runs/commitment/meeting.txt) · [驗證與限制](runs/commitment/README.md)

The buyer needs the first lot by 5 February. One plan is cheap but exceeds the working-time limit. Staging misses delivery by eleven days. A partner can finish with one day to spare, provided the buyer agrees and the evidence for the environmental extension holds. **These are research simulations.** The companies are reference cases. There is no evidence of participation, endorsement or authority to act.

![A withdrawal reopens the environmental milestone. The three schedules and the prior conditional decision remain visible.](runs/commitment/visuals/withdrawal.png)

Try **Buyer agrees → Meeting**. Follow either branch. A withdrawal changes one finding and preserves 71. On the other branch, a receipt and delivery record expose a three-day delay and TWD 32m over the high estimate. The original decision stays intact. [Inspect the governance sources](research/commitment/governance/README.md) · [Test usefulness with a willing team](research/commitment/pilot/README.md)

<details>
<summary>繁體中文 · 從提案到執行成果</summary>

選擇「客戶同意」後查閱「會議決議」。若撤回環評展延佐證，須重新審議；若按另一情境執行，則核對交貨日期及支出。模擬結果不表示企業參與或授權。[取得會議摘要](runs/commitment/meeting-zh.txt) · [本機操作指南](docs/PREPARE.md#操作重點)

<img width="320" alt="交貨落後三天，成本超出估計上限" src="runs/commitment/visuals/delivery-zh.png">
</details>

## Explore individual decisions

**Can we commit to a January production launch?** A board can compare staffing plans before committing capital. Submit a proposal, see which requirements constrain each alternative, challenge a record and bring a conditional decision back for review when the evidence changes.

[**Open the decision room**](https://andydrewie.github.io/world-standards-engine/board/#labor) · [**繁體中文**](https://andydrewie.github.io/world-standards-engine/board/?lang=zh-Hant#labor) · [Assess a new proposal](docs/BOARD.md) · [Evidence register](research/board/incidents/README.md) · [Verification](runs/board/README.md)

The public reader walks through five precomputed decisions. The local evaluator accepts fresh proposals and evidence. Both use the same assessments. **These are simulations.** No company supplied a vote or authorized execution.

![The English decision room compares three staffing plans. The single crew's 750-minute workday exceeds the 720-minute limit. The workforce lead must redistribute work.](runs/board/visuals/board.png)

## Try a decision that changes

Open **Production ramp**. The example uses a registered TSMC site in Tainan. The legal source is Taiwan’s [Labor Standards Act, Article 32](https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=N0030001). The project, hours, staffing, expenses and signed records are hypothetical.

| In the meeting | What changes | Fastest eligible plan |
| --- | --- | --- |
| **Proposal** | A single crew needs 750 minutes on the peak day and 47 hours of monthly overtime under the ordinary limit. The second crew's roster is disputed. | Staged launch · 32 days |
| **New evidence** | A reconciled roster supports a second crew. Its TWD 595–710 million estimate is higher than staging at TWD 500–560 million. | Second crew · 19 days |
| **Decision** → **Condition met** | The chair records a conditional choice. Risk checks cross-site hours. Finance's dissent and a later time-card audit remain visible. | Second crew · 19 days |
| **Withdrawal** | The roster loses support. One finding changes and 26 remain stable. The recorded choice goes back for review. | Staged launch · 32 days |

Select **Single crew → Workday** to inspect the limit, its source and the corrective action. Open **Trade-offs & assumptions** to see how a cost preference changes the comparison. The exercise uses a one-basis-point spending preference on [reported FY2025 consolidated assets](adapters/board_xbrl/README.md). Group assets cannot establish available funds or signing authority.

<details>
<summary>繁體中文 · 如何在動支資本前比較方案？</summary>

臺南廠擴產演練中，單班組最長工作日達 750 分鐘，超過 720 分鐘上限。增派班組的工時資料有爭議，因此先建議 32 天的分階段方案。取得佐證後，19 天的增派班組方案成為較快的選擇。撤回佐證後，只有一項判定改變，其餘 26 項維持原判。原有條件決定、異議和後續稽核都保留。

[在本機新增提案](docs/BOARD.md#本機操作) · [查閱裁處與介入時點](research/board/incidents/README.md)。企業名稱及公開紀錄用於確認研究範圍。提案、投票、內部文件和成本為假設，無公司參與或授權。

<img width="330" alt="繁體中文手機版顯示撤回佐證及重審理由" src="runs/board/visuals/withdraw-zh.png">
</details>

## Five questions a committee can test

| Commitment | Act on the finding | Inspect the basis |
| --- | --- | --- |
| [Expand production](https://andydrewie.github.io/world-standards-engine/board/#labor) | Split peak hours or verify the flexible regime, consent and filing. | [Working time and exact employers](research/board/labor.md) |
| [Fund an environmental retrofit](https://andydrewie.github.io/world-standards-engine/board/#environment) | Price a fallback outage while confirming both authorities approved a new date. | [Hoping and the Mailiao extension](research/board/env.md) |
| [Outsource bank processing](https://andydrewie.github.io/world-standards-engine/board/#bank) | Check the mandate, customer notice, recovery and subcontractor consent. | [Domestic banking rules](research/board/banks.md) |
| [Change offshore banking limits](https://andydrewie.github.io/world-standards-engine/board/#treasury) | Check internal assent and FSC approval for the exact investment schedule. | [Taipei Fubon and current OBU rules](research/board/banks.md) |
| [Sublicense a process](https://andydrewie.github.io/world-standards-engine/board/#rights) | Verify provenance, license scope and owner consent for the recipient. | [Trade secrets and concealed evidence](research/board/rights.md) |

The [20-issuer ledger](research/board/entities.md) separates the listed parents from three subsidiary banks. Eight legal actors have supported configurations. [17 historical cases](research/board/incidents/README.md) informed the questions. The simulations use current, independently checked sources and synthetic internal records. They do not predict past enforcement outcomes or measure avoided losses.

## Run the engine

Use Python 3.12 and [Elan](https://lean-lang.org/install/) in a checkout. The [step-by-step guide](docs/BOARD.md) covers new proposals, saved histories, CLI events and exports.

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
lake build Wse wse-eval wse-evidence
python -m wse.board --example labor --save meeting.json --brief meeting.txt --xbrl costs.zip
python -m apps.board.server --port 3000
~~~

Open [the local evaluator](http://127.0.0.1:3000/). Choose **New proposal** or **Open JSON**. Save your work before leaving. Use synthetic data. The research service has no authentication, protected storage or live legal monitoring.

## What makes a finding reproducible?

Follow [a source](research/board/authorities/labor.json) → [the interpretation](wse/board_rules.py) → [native evidence](research/board/interface.md) → [executed Lean checks](engine/Wse/BoardEvidence.lean) → [the versioned record](wse/board_history.py). [Independent challenges](research/board/challenge/BASIS.md) test what could go wrong. [Failures and corrections](runs/board/README.md) include unsupported clearances discovered outside the frozen tests.

[Setup and full verification](docs/REPOSITORY_SETUP.md) · [Coverage](COVERAGE.md) · [Architecture](ARCHITECTURE.md) · [Status](STATUS.md) · [Contribute](AGENTS.md)

## Global purpose, Taiwan entry point

The [charter](CHARTER.md) covers laws, standards, contracts and organizational policies across 17 domains. The new work concerns Taiwan. The [retained network](COVERAGE.md) includes Japan, South Korea, China, Vietnam, Australia, Singapore, the US and the EU. Jurisdiction and edition matter. [Taiwan endorsement T4 remains partial](cases/taiwan/law/edition-verification-requirements.json). Verify the operative source, relevant rights, internal evidence and practitioner judgment before reliance.

[Previous Taiwan 20 explorer](https://andydrewie.github.io/world-standards-engine/#2330-tool-review) · [40 historical exercises](runs/tw20/README.md) · [Migration](docs/MIGRATION.md) · [Research release PR](https://github.com/andydrewie/world-standards-engine/pull/4)
