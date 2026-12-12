# From a proposal to a recorded choice · 決策工作台

[Review the prepared walk-through](https://andydrewie.github.io/world-standards-engine/board/) · [繁體中文](https://andydrewie.github.io/world-standards-engine/board/?lang=zh-Hant) · [Evidence register](../research/board/incidents/README.md) · [Input definitions](../research/board/interface.md)

Use the decision room to compare commitments, surface conflicting evidence and carry a conditional choice into a later review. The public site contains precomputed exercises. **Use the local application for a new proposal, a vote, or a change to an example.** Use synthetic information only. There is no user authentication, secure vault, legal sign-off or company participation.

## Start locally

Check out the revision under review. For the candidate use the PR #4 head, after merge use the release commit. On a machine with Git, [Elan](https://lean-lang.org/install/) and Python 3.12, run from a fresh checkout. Lake selects the compiler in [lean-toolchain](../lean-toolchain).

~~~sh
git clone https://github.com/andydrewie/world-standards-engine.git
cd world-standards-engine
git fetch origin pull/4/head
git switch --detach FETCH_HEAD
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
lake build Wse wse-eval wse-evidence
python -m apps.board.server --port 3000
~~~

Open [127.0.0.1:3000](http://127.0.0.1:3000/). Choose a different port if needed. The process serves the local browser on loopback and holds no user files. Your draft lives in that tab. **Save JSON before leaving it**. Downloads include unredacted user text. Protect your local files. Browser refresh opens a prepared example.

## Work through a new proposal

1. Select **New proposal** and choose a decision family. Enter a unique ID, the exact actor and site, action, decision owner, proposed route, objective, evidence cutoff, price date and intended action. Choose TW and dates from 12 December 2026 through 31 December 2027 for the projected rule set. Review the scope note. Name at least two distinct plans. The form assigns stable plan IDs automatically. The first is proposed. The others might stage work or redistribute it. Supply incremental cost ranges and elapsed days only when defensible. Use **Open** to withhold preference. **Open JSON** also accepts a fresh [proposal object](../research/board/interface.md) or a saved history.
2. For production staffing, measure one ordinary adult's peak workday in minutes, agreed month and, if flexible, fixed cycle overtime minutes. Record the exact union or meeting route and announcement. **Add evidence** to each plan independently. Record the date learned, assessment and reference for each claim. A complete schedule needs a reconciled roster as well as numerical totals. A positive rating represents a simulated review of the entire named assertion. If unsure leave it unknown. Select **Evaluate proposal**.
3. Compare the labels and estimates. Open **Trade-offs & assumptions** for sensitivity to timing and upper cost. Select a plan, then a specific finding for its rule, applicability, cited authority, evidence match and owner. A conflicting record keeps the relevant question open. A known breach of a modeled limit blocks the plan as described. A missing prerequisite may be repairable. Neither implies past misconduct.
4. **Decision log** attaches a question, factual objection, interpretation, preference or dissent to the current version and chosen finding. Add a specific challenge. An objection alone leaves the evidence intact. Choose **Revise latest**, advance the cutoff, add an adverse or conflicting record, explain the change and reassess. Review the affected finding and unchanged count. To correct the record, advance the cutoff again and append a later scoped replacement with its reference. Earlier versions remain selectable. Changing the plan label, site or date may require new evidence.
5. On the current version record a **Conditional** choice. Give the responsible role, rationale, a before-commitment condition and an after-commitment check. Both need owners and deadlines. Distinguish this human choice from the model preference. Record outstanding dissent. **Save JSON** and **↓ Brief**. Switch languages for the other text and export the optional **XBRL** zip. The text is for reading. To resume, open the JSON file and regenerate the brief. Reopening reruns the recorded inputs and checks the results.
6. In **Decision log** select the precondition, enter its receipt reference and update the task. This tracks fulfillment only. Update any underlying evidence separately. A new simulated approval requires an eligible option and no open preconditions. It cannot authorize execution. **Revise latest** again. For example, withdraw just the roster for one plan on a later date through the cutoff. Check the newly exposed issue, original vote, ongoing follow-up, unresolved dissent, version selector and alternative now preferred. Save to a new file.

## Run the same journey by command

In a second shell at the repository root with the same environment active, use new output paths. Each invocation prints the latest structured assessment. Any host-specific binary digests in a resumed record remain historical receipts. New versions measure the local builds.

~~~sh
python -m wse.board --example labor --save meeting.json --brief pre-read.txt --xbrl out.zip
python -m wse.board --resume meeting.json --language zh-Hant --brief meeting-zh.txt
python tests/board/independent.py --write-package TW-3231-WAVE wave.json
python -m wse.board --proposal wave.json --save wave-history.json
~~~

Create UTF-8 JSON files for events in [the history format](../research/board/interface.md). Use one or more `--event` arguments in order. Generate all five stages of the staffing walk-through and verify a withdrawal without hand editing a digest.

~~~sh
python - <<'PY'
from pathlib import Path
from apps.board.server import sequence
from wse.records import canonical
from wse.board import reopen
for i, document in enumerate(sequence("labor")):
    with Path(f"stage-{i}.json").open("xb") as target:
        target.write(canonical(reopen(document)))
    v=document["versions"][-1]
    print(i, v["version"], v["assessment"]["recommendation"]["alternativeId"], v["changes"])
with Path("withdraw.json").open("xb") as target:
    target.write(canonical(document["events"][-1]["event"]))
PY
python -m wse.board --resume stage-3.json --event withdraw.json --save latest.json --brief revised.txt
python -m wse.board --resume latest.json --language zh-Hant --brief revised-zh.txt
~~~

## 本機操作

依上方命令啟動本機服務。網頁公開版提供五組預先計算的演練。本機版請只用模擬紀錄。資料不會自動保存，下載內容含自行輸入的完整資料。

1. 選「新增提案」，確認實際法人、場址、管轄區、行動日、證據截止日、金額基準日、負責人及核決途徑。新增替代方案。資料不足時保留未知，成本為新臺幣增額估計。
2. 各方案分別新增佐證及來源編號。評估後選擇判定，查閱條文、解讀、適用範圍及缺件。可在「決策紀錄」對特定版本及判定提出異議。
3. 選「修訂最新版」並更新截止日，加入新日期的佐證，說明原因後重新評估。核對哪些判定改變。較早版本仍可檢視。
4. 記錄有條件決定及理由。填入承諾前事項和後續追蹤的負責人及期限。下載摘要與 JSON，重新開啟 JSON 後以證明編號完成前置事項。
5. 再次修訂並撤回其中一項佐證。查看需要重審的範圍、其他方案與既有異議。模擬決定、完成事項與模型建議均不構成公司授權。

## Verification and boundaries

[Independent adjudication](../research/board/challenge/BASIS.md) · [Application and source limits](../research/board/entities.md) · [Structured estimates](../adapters/board_xbrl/README.md) · [Full suite](REPOSITORY_SETUP.md)

To build the published reader offline use `python -m apps.board.server --output /tmp/board-static`. Serve that directory over HTTP. Each family file contains five exact documents and their bilingual pre-reads. Read the event history with **Decision log**. Use the local application to challenge a saved document. The local service accepts one history at a time, up to 16 MB per request. Keep separately trusted copies of receipts. This research workflow has no external filing, watch service or task reminders.
