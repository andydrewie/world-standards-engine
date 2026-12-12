# What does the comparison cost? · 兩個方案的支出差多少？

For the simulated production ramp the staged plan costs an estimated **TWD 500–560 million**. Its upper estimate is below the user's one-basis-point screen on the issuer's FY2025 consolidated assets. The cheaper single-crew plan fails the hours checks. A user can compare these alternatives without attributing either estimate to the issuer.

在擴產模擬案例中，分階段啟用的預估支出介於 **新台幣 5 億至 5.6 億元**。估計上限低於使用者指定的門檻，即發行人 2025 年度合併資產的萬分之一。成本較低的單班方案未通過工時檢核。兩筆估計都是情境輸入，並非公司揭露的支出或經核准的預算。

## Check the artifact

With the repository dependencies installed and both Lean programs built, run from the repository root

~~~sh
python -m unittest tests.board.test_report
python - <<'PY'
from io import BytesIO
from zipfile import ZipFile
from adapters.board_xbrl import validate_report, zip_bytes
from wse.board import assess, example
proposal = example("labor")
result = assess(proposal)
with ZipFile(BytesIO(zip_bytes(proposal, result))) as bundle:
    checked = validate_report(bundle.read("assessment.json"), proposal, result)
    assert checked["valid"] and checked["mappingMatched"]
    print(checked["loadedFacts"], checked["processor"])
PY
~~~

The ZIP is a transport bundle. Its xBRL-JSON entry point is `assessment.json`. The adjacent [WSE schema](taxonomy/board-1.0.0.xsd) and [definition linkbase](taxonomy/board-1.0.0-definition.xml) define separate closed contexts for a decision and its plans. Arelle 2.48.1 loads these exact files offline and checks the Unit Type Registry. `validation.json` records the report, taxonomy and mapping hashes, loaded fact count and diagnostics. `mapping.json` identifies user estimates, missing ranges and the [issuer input](../../wse/board_money.py) for the optional spending screen.

| Question | Representation |
| --- | --- |
| Who, when and what? | All contexts use the actor's eight-digit Taiwan business ID, the start of the planned action date and the assessed decision ID. The proposal identifier groups revisions. Knowledge date and pricing date have separate concepts. |
| Which plan? | The typed PlanAxis binds each status, budget comparison and commitment interval to its own alternative. The proposed plan and the recommended plan can differ. The model omits the recommended plan when no single option wins. |
| What does money mean? | Incremental one-time spending through implementation. Both user estimates are whole TWD, with scale zero and decimals zero. The model omits unknown bounds and retains an explicit zero. The optional threshold is the whole-TWD floor of the reported consolidated assets times basis points divided by 10,000. |
| Where did the asset number come from? | The mapping retains the original filing accession, context, identifier, source digest, decimals, scale, unit, taxonomy concept, period and consolidation boundary separately. The adapter uses the normalized value once. The board taxonomy carries a calculated preference limit. |
| What was checked? | AssessedRuleCount counts distinct rule IDs across findings including unresolved and inapplicable checks. A positive result covers only the modeled scope. It confers no authority to act. |

An export re-evaluates the proposal. A saved history also needs [event replay](../../wse/board_history.py) to verify its sequence, vote and host-specific build receipts. Use the original saved proposal to regenerate and compare the complete ZIP. The report validator checks the candidate report against the local pinned taxonomy and expected facts. The tests show why both checks matter. An invalid monetary unit or missing plan axis produces processor errors. A syntactically valid USD amount can pass processor checks but fails the TWD mapping.

This output provides no assurance on estimates, compliance, forecasts, financial statements or evidence authenticity. Keep the full proposal, private evidence and discussion in the authorized workspace.

這是 WSE 產生的方案評估資料。計畫日期、證據截止日與估價日期各有獨立意義。方案缺少估價時省略金額，明確輸入的零則保留。處理器檢查格式及維度，另由映射檢查確認幣別、主體、日期與各方案的內容。此程序未對估值、法令遵循或證據真實性提供確信，也不授權執行。
