# World Standards Engine

**Before committing to a business decision, see which options remain open, what evidence is missing and what would change the answer.** The global project connects laws, standards, contracts and internal policies. Its first market is Taiwan.

[**Explore 40 decisions · 開啟互動評估**](https://andydrewie.github.io/world-standards-engine/#2330-tool-review) · [All findings](runs/tw20/README.md) · [Evidence](cases/tw20/README.md) · [Coverage](COVERAGE.md) · [Reproduce](#run-the-engine)

![Taiwan 20 research release. Twenty listed companies, forty worked decisions and six decision families.](docs/media/tw20/banner.png)

## Can an inspection tool leave the safety review queue?

[Try the TSMC case](https://andydrewie.github.io/world-standards-engine/#2330-tool-review). A hypothetical team wants to hand over tool T9 on 15 January 2027. One team can review 150 tools in this exercise. TSMC [reported 175 evaluations and 136 clearances](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-e.pdf) for 2025, on page 173. The first count triggers an independent check. The second fits the simulated 140-place register. Neither figure tells us whether **this tool** passed.

| Evidence cutoff | Simulated evidence about T9 | Decision |
| --- | --- | --- |
| 12 December 2026 | The reviewers disagree. | **Review required.** Keep T9 in document review. |
| 19 December | A matching countersignature replaces the conflict. | **Ready within scope.** Both options are eligible. |
| 23 December | The record is withdrawn. | **Review required.** The earlier approval cannot be reused. |

Select **New evidence**, then try **Control · other issuer**. Open a public comparison to check its population and arithmetic. Download the brief, original decision record or WSE xBRL-JSON package. [Read all three assessments](runs/tw20/2330-tool-review/README.md)

![English explorer with the evidence timeline, two options and the required independent signature.](runs/tw20/visuals/portfolio-en.png)

<details>
<summary>繁體中文 · 為什麼機台的評估結果會改變？</summary>

台積公司 2025 年共評估 175 台新機台，其中 136 台通過審查。案例假設單一團隊可審查 150 台，因此需要獨立會簽。這些公開統計無法證明 T9 已經通過審查。選擇「更新證據」查看會簽如何影響移交，再選擇「撤回證據」查看為何必須重新複核。

本研究以 20 家上市公司為公開資料參照，每家公司各有兩項假設決策。模擬門檻、交易與核准紀錄不代表公司的實際政策或授權。可切換繁體中文、查閱來源與計算方式，並下載摘要。

<img width="330" alt="繁體中文手機版顯示三個證據日期與查核結果" src="runs/tw20/visuals/portfolio-zh-Hant.png">
<img width="330" alt="公開報告的頁碼、指標、資料雜湊及判斷依據" src="runs/tw20/visuals/portfolio-trace-zh-Hant.png">

[查看三次評估與中英文摘要](runs/tw20/2330-tool-review/README.md)

</details>

## Six ways to challenge the evidence

| Decision family | Cases | A question to try |
| --- | ---: | --- |
| Equipment and software | 9 | [Can two TCC plants each support a 6 MWh test?](https://andydrewie.github.io/world-standards-engine/#1101-storage-dispatch) The reserve leaves 11.448 MWh at Hoping and 5.1504 at Suao. A combined capacity hides the shortfall. |
| Suppliers and process changes | 8 | [Can Quanta cover the remaining mineral surveys?](https://andydrewie.github.io/world-standards-engine/#2382-minerals) Compare the counts when two percentages differ. |
| Reporting and assurance | 7 | [Can Cathay reuse a lending figure?](https://andydrewie.github.io/world-standards-engine/#2882-inclusion) Check the assurance appendix against the proposed population. |
| Facilities and operations | 6 | [Can a used-oil batch enter a trial?](https://andydrewie.github.io/world-standards-engine/#6505-oiltrial) Distinguish a historical volume from evidence about a particular batch. |
| Investment and transactions | 5 | [Can a Taiwan Life wind loan advance?](https://andydrewie.github.io/world-standards-engine/#2891-wind-credit) Identify which group entity the comparison covers. |
| Cybersecurity and outsourcing | 5 | [Can Chunghwa Telecom outsource transcript tagging?](https://andydrewie.github.io/world-standards-engine/#2412-callreview) Check why internal IT coverage cannot qualify an outside processor. |

## Follow one finding

1. **Inspect the source.** [Dated exchange rows](cases/tw20/public/README.md) establish issuer identities. [Issuer records](cases/tw20/issuers/2330.json) bind claims to a source, period, subject and unit. A site, subsidiary, parent and group may each have different answers. For example, [EVA’s 71.46% cargo average](cases/tw20/research/2618.md) gives no aircraft-class split.
2. **Separate the proposed rule from the fact.** The [intake](research/tw20/interface.md) compares amounts and checks evidence fit. Taiwan 20 uses hypothetical policies, proposals and changing control records. No private approvals or practitioner opinions were obtained. The [Lean evaluator](engine/Wse/Wire.lean) determines applicability, findings and eligibility. [Proofs](engine/README.md#which-changes-can-enter-the-cost-comparison) cover specific properties on declared inputs. They cannot authenticate a record or supply a legal interpretation.
3. **Reassess without losing history.** The browser selects among 1,560 precomputed Lean results across 40 questions, three dates and 13 evidence choices. It accepts no uploads. Use the CLI for other supported dates and simulated evidence. Each proposal has a distinct no-commitment alternative. Ranking two eligible options requires a preference. Costs and returns remain unestimated here.
4. **Check the result.** The [independent reading](research/tw20/review.md) and [frozen benchmark](research/tw20/benchmark-v1.json) precede the [score](runs/tw20/score.json). All 800 expected decisions replayed and all 240 invalid requests were rejected. The [five-company transfer](research/tw20/transfer-author.md) used only records and mappings. Machine review does not confer operational approval.

## Run the engine

Use Python 3.12 and [Elan](https://lean-lang.org/install/) with [Lean 4.24.0](lean-toolchain). From a fresh checkout run

~~~sh
git clone https://github.com/andydrewie/world-standards-engine.git
cd world-standards-engine
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
lake build Wse wse-eval
python -m wse.portfolio --request '{"id":"2330-tool-review","knowledge":"2026-12-19"}' \
  --language zh-Hant --brief /tmp/tool.md --xbrl /tmp/tool/report.json > /tmp/tool.json
python -m operations.portfolio_replay
~~~

[Rebuild the explorer and run CI locally](docs/REPOSITORY_SETUP.md) · [Add a question](research/tw20/format.md) · [Migration](docs/MIGRATION.md) · [Release record](STATUS.md)

## How far does this reach?

The [charter](CHARTER.md), [17-domain map](catalog/domains.json) and [network](cases/taiwan/network/README.md) connect Taiwan with Japan, South Korea, China, Vietnam, Australia, Singapore, the US and the EU. Some routes provide research context only. Earlier work includes the [fab pilot with cost comparisons](cases/change/README.md), [Taiwan company workflows](docs/RUNTIME.md) and [preserved findings](runs/2026-12-11-taiwan-enterprise-closure/README.md).

Arelle validated [four original SEC Inline XBRL filings](cases/tw20/filings/README.md) with 18,927 facts. Two revenue figures affect hypothetical budgets. The other 16 issuers lack verified original filings here. Exchange JSON retains its native form. WSE xBRL-JSON exports describe the assessment and carry a separate taxonomy. **T4 remains partial** pending official, date-matched Taiwan endorsement evidence.

Selected fields and WSE mappings credit the Financial Supervisory Commission, Securities and Futures Bureau via TWSE OpenAPI under the [Open Government Data License Taiwan 1.0](https://data.gov.tw/license). [Source rights](docs/SOURCES.md) vary. No project license has been selected. [Social image](docs/media/tw20/social.png)
