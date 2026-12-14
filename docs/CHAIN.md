# Review a supply order · 供應訂單審查

Start with the [executive brief](https://andydrewie.github.io/world-standards-engine/) and switch the buyer's response. Select **Order details** for the full decision, or **Follow a phone** for the research map. The original task export remains available. The [new agent view](../runs/chain/brief.json) adds disposition, support counts, tasks, changes and sources.

[Follow a phone](../research/chain/README.md) is public research. The [standalone file](../runs/chain/phone.html?raw=true) contains the interactive map, source receipts and already evaluated decisions. Open it in a browser, choose a stage, switch between the fictional changes and export the result. No data entry or server is needed. To evaluate a new order, use the local editor or the command interface below.

**Replay the same decision.** In the [refusal example](https://andydrewie.github.io/world-standards-engine/?example=refused#executive), choose **Download input** and **Download brief**. After [setup](EXECUTIVE.md#review-your-own-order), replay the saved file with `./scripts/review --brief supply supply-order.json` from the checkout, substituting the path to your download. Compare the JSON values, including `assessment`, `answer`, `handoff`, `changes` and `permissions`. A brief alone lacks the order history required for replay.

## Prepare a review

Use Python 3.12, Bash and [Elan](https://lean-lang.org/install/). The first launch needs network access for the pinned packages and Lean toolchain. From this branch run

~~~sh
./scripts/review --decision
~~~

Open [the supply workspace](http://127.0.0.1:8765/chain.html) or [繁體中文](http://127.0.0.1:8765/chain.html?lang=zh-Hant). The same server also has the [original decisions](DECISION.md) and [Scope 1](SCOPE.md). Use this workspace only on loopback. There is no remote tracking, background polling, company authentication or multi-user permission service.

1. Choose **Order details → New review**. Enter the exact buyer, supplier entity, site, market, item, terms and date. List all commitments required by the order. The dated policy starts on 12 December 2026. Earlier inquiries require a separately dated policy.
2. Enter the current and proposed configurations. Copy unchanged fields. Give the reason if a field is irrelevant. A change of input, processor, line, package or adhesive reopens the qualified goods and process review. Establish whether the existing approval covers the new configuration. For a covered modification verify notice, reports and prior written consent. The input or processor also triggers sourcing. A different route or duration triggers delivery checks. Any order-bound claim stays in scope. Additional checks widen this review. A result outside the selection says nothing about legal applicability.
3. Optionally compare a shipment with the same mass, currency and emissions basis. Enter costs per shipment, days, distances in km and factors in g CO₂e per tonne-km. Leave unknown intensities blank. Use a new case for a different shipment baseline. See [the numerical example and limitations](../research/chain/freight.md).
4. Use **Record evidence** for a dated finding and an exact locator in your own approved record system. The investigator must verify the source, authorization, applicability and evidence fit. A URL, logo or checked box cannot authenticate a claim. One check represents one reviewed stream. Same-day opposites conflict. Withdrawal removes support. Resolve by an explicitly reviewed later entry. Use distinct review packets for unrelated evidence streams.
5. Revise a proposal or move the cutoff. Compare changed, preserved and reopened findings against the immediately previous review. Changing the legal party, buyer, order, destination market, edition, date of action or committed scope requires a new order. The contractual baseline cannot be removed through a display option.
6. **Save review** keeps the replay inputs. **Export result** adds the full assessment and source records. **Open JSON** replays either file. The editor keeps working state in this tab. Files are unencrypted. Save before closing, use approved storage, and remove local downloads under your retention policy. The software does not erase downloaded files. Never input worker, grievance reporter or consumer identifiers. Use organization, lot and document references and keep original restricted records in their authorized systems.

## Use from another program

**For a purchasing team or agent**, use **Export task list** or `--actions`. The [compact example](../runs/chain/actions.json) carries the order, policy and assessment digests, both review results, affected commitments, alternatives, reopened questions, freight deltas and a bilingual `tasks` list. Read `tasks` for work to assign. Each task gives its responsible role, basis, affected commitments, reason, request and source IDs. Resolve the IDs against `--catalog` with the same policy hash. `outside` lists questions left out. Changing a binding outside scope creates no extra task.

This export omits ledger passages and can still include commercially sensitive order identifiers and quotes. Keep it on approved storage. It cannot be re-imported as evidence. Use **Save review** or **Export result** for replay. A full result includes the same projection in `actions`. The engine recreates that projection from the saved inputs on every replay.

The interface accepts versioned JSON. It can be called as a local subprocess without a browser. After setup run these examples from the repository root.

~~~sh
.venv/bin/python -m wse.chain --catalog
.venv/bin/python -m wse.chain runs/chain/intake.json
.venv/bin/python -m wse.chain runs/chain/order.json > impact.json
.venv/bin/python -m wse.chain impact.json
.venv/bin/python -m wse.chain impact.json --actions > tasks.json
.venv/bin/python -m wse.chain runs/chain/change.json
~~~

For a new order use the shape of [intake.json](../runs/chain/intake.json), replace the fictional identity, terms and configuration, set `case.example` to false, declare commitments and start with an empty `step.add`. Never repurpose the fictional approvals. The local editor starts blank. The policy lists the role, question, dependencies, basis and source IDs for each check. A downstream application can consume the final element of `history`.

| Field | Meaning |
| --- | --- |
| `requiredStatus` and `status` | Lean results for the order and triggered changes alone, then for the full requested review. Selecting extras cannot clear a mandatory block. |
| `changes` | Inputs that differ from the original configuration. Financial quotes have their own comparison. |
| `promises` | Per-commitment finding, reason, scope, triggering terms or changes, and unresolved or negative prerequisites. Read `scope` before interpreting the internal rule result. `outside-review` has no substantive ruling. |
| `checks` and `ledger` | Binding digest, fit, state, IDs of the latest visible references and affected commitments. The ledger holds source locators and the revision inputs preserve binding history. |
| `requests` | Deduplicated action list with owner, affected commitments, missing support, basis, question and source IDs. Find fallback actions in `model.promises[].alternative`. |
| `sourceDependencies` | Source ID → active check ID → dependent commitment IDs. Use this index when a revision is discovered. It does not automatically adopt it. |
| `delta` and `excluded` | Differences from the prior revision, unchanged supported checks and events beyond the current cutoff. The change log includes inactive evidence bindings. A later cutoff can reopen a conclusion. |
| `freight` | Quantities and signed changes under declared assumptions. Money and emissions use exact decimal strings. A missing intensity leaves affected emissions unknown. |
| `wire`, `execution`, `digest` | Authoritative evaluator input, observed binary and input hashes, and a platform-independent substantive record digest. Execution and publication permissions remain false. |

To append a step, copy the latest `packet.steps[-1].input` to a new JSON file, clear `add`, update the proposal, mode and cutoff, then supply only new records. Each record contains `check`, `recorded` (YYYY-MM-DD), `state` (yes, no, unknown or withdrawn) and `ref`. Do not include calculated figures as manual findings. Use `--append STEP.json` with a saved packet or assessment. A review permits 24 revisions and 200 events, with 12 MiB for browser imports. The latest visible day is inclusive. A wrong scope or withdrawal never restores an earlier approval. Previously exported records stay unchanged.

The `auto` mode includes the declared commitments and applicable triggers. In `custom` mode supply additional promise IDs in `extra`. The `all` mode includes all seven modeled questions. This is a reviewed policy interface for programs and people. It cannot install arbitrary standards, find every legal obligation or remove duties by preference. Introducing a new reference or interpretation requires another reviewed version with new checks. Keep the old checkout to reproduce earlier decisions.

## Who decides?

The model assumes a qualified supplier and a buyer who adopts the specified comparison terms. It uses Apple references by analogy in the fictional order. Only the signed contract and authorized reviewer can establish applicability to a real buyer. The scope check must cover every required instrument, including missing country-specific restrictions. The reviewer must record uncertainty if this mapping is incomplete. Use the fiber comparison only for the specified methodology. Confirm the destination directly. A carrier name or market label cannot resolve identity.

The [mapper](../wse/chain.py) in Python binds each assertion to the fixed order and relevant inputs, assembles evidence groups, selects scope and derives the action list. [Lean](../engine/Wse/BoardEvidence.lean) resolves the dated claims. [The rule evaluator](../engine/Wse/Semantics.lean) tests conjunctions of required checks for both selections. The existing proofs apply to those definitions under the recorded assumptions. They do not prove correct source interpretation, scope selection, arithmetic, completeness or real delivery. Each digest commits to the preceding assessment. Retain an external trusted copy since these files are unsigned. A full export replays its saved packet and discards rendered conclusions. Keep a trusted copy for comparison.

**中文操作。** 啟動後開啟繁體中文頁面，選「訂單細節」與「新增審查」。填入買賣雙方、廠區、市場、訂單、承諾、原組態及提案。選擇自動、全部或自選審查。輸入資料後，再以「登錄佐證」提供有日期及出處的審閱結果。「匯出工作清單」僅列本次待辦、負責角色與受影響承諾。變更紀錄可含範圍外項目，請以 tasks 欄分派工作。清單無法重算。「儲存審查」保留重算資料，「匯出結果」另含完整判讀，「開啟 JSON」可重新審查。變更市場或契約範圍應另開訂單。僅在本機使用，請勿填入個資，匯出檔未加密。審查不代表核准或發布許可。
