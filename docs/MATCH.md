# Does the record cover this action? · 這份文件適用於本次提案嗎？

[Compare the cases](https://andydrewie.github.io/world-standards-engine/match/) · [繁體中文](#核對範圍與日期) · [Decision API](ROUTE.md) · [Test cases](../tests/atlas/test_scope_match.py)

**The fab has a certificate for lot L-41. It plans to install a part from L-42.** Quality assurance needs the analysis for L-42. The buyer has yet to respond. The next day, the correct certificate arrives and the buyer refuses the change. The team now has a reason to hold the installation.

The same distinction matters when a vendor asks to reuse support tickets and when a subsidiary wants to draw cash. A record can answer a different question. Silence, a mismatch and an explicit refusal need different responses.

All three proposals concern **21 December 2026**. The organizations, reviewers, instruments, terms and records are fictional. The checks model the internal policy `scope-review/1`, known and effective from 14 December 2026. People judge the underlying documents. The software grants no authority to install parts, use data or move cash.

## What to take back to work

Open the question below the follow-up in any case. **Copy blank checklist** gives you seven prompts for a private record. The checklist carries no example IDs or answers. Fill it in only in an approved system.

- **Quality** · Compare the actual label, certificate, lot, revision, tool, site and buyer approval. Verify the separate installation release.
- **Data use** · `DPA-7.2` identifies a clause. The example supplies a scope assessment. Obtain the signed language, amendments, exceptions and applicable legal basis. A code such as `ZONE-B` cannot identify the countries where processing takes place.
- **Treasury** · Check the mandate, unrestricted funds, bank confirmation and movements for the legal entity that will draw. Record the channel you used to establish authenticity.

For a dispute about the time of a correction, [compare the original log with later evidence](RECEIPT.md). Day-level records cannot establish which side of a meeting a message arrived on. Check for missing-value labels such as `undefined` or `NaN` before importing. Replace missing values with verified records or keep the issue open.

## What changed each day?

| Evidence through | [Replacement part](../cases/match/lot.json) | [Vendor request](../cases/match/purpose.json) | [Treasury draw](../cases/match/pool.json) |
| --- | --- | --- | --- |
| 14 Dec · Investigate | The tool qualification fits. The certificate covers L-41. Buyer approval is missing. | The controller approved customer support. The vendor now proposes model training. | The group reports NT$80m. The subsidiary needs its own balance and confirmation of availability. |
| 15 Dec · Hold | The L-42 certificate arrives. The buyer refuses the proposed change. | The controller expressly refuses training. | The subsidiary has NT$11m, including NT$5m restricted. That leaves NT$6m for an NT$8m draw. The bank also gives 22 December as the earliest date. |
| 16 Dec · Human review | The buyer approves the requested change. | The controller provides training consent. | Restrictions fall to NT$3m. The balance now covers exactly NT$8m. The bank confirms 21 December. |
| 17 Dec · Investigate | The buyer withdraws approval. | Security withdraws its destination review. Training consent remains on file. | The bank withdraws its confirmation. The balance and mandate still match. |
| 18 Dec · Human review | The buyer issues fresh approval. | Security rechecks the destination. | The bank reconfirms the amount and date. |

**Read the outer `handoff` first.** The table describes what a reviewer could conclude at each cutoff. The full packets contain later evidence for the first four dates, so the current next step for those views is `reassess`. This also applies after the action date. A current `human-review` result refers only the assessed question to a person.

## Replay the three histories

After [local setup](REPOSITORY_SETUP.md#run-a-reviewed-checkout), run at the repository root with the project interpreter active.

~~~sh
python - <<'PY'
from wse.records import load
from wse.route import evaluate

for case in ("lot", "purpose", "pool"):
    packet = load(f"cases/match/{case}.json")
    for day in range(14, 19):
        cutoff = f"2026-12-{day}"
        result = evaluate(dict(version="decision-request/1", expectedWorkflow="match",
                               packet=packet, cutoff=cutoff))
        print(case, cutoff, result["status"], result["blocking"], result["open"], result["handoff"])
PY
python -m unittest tests.atlas.test_scope_match -v
~~~

For the treasury example on 15 December, both `balance` and `availability` are in `blocking`. Look at `result["native"]["funds"]` for the calculation and `result["native"]["findings"]` for the bank confirmation and the two owners. The first owner cannot close both issues alone. The router accepts one cutoff per request. Submit the same packet twice to compare dates.

## What each record must cover

The [matcher](../wse/scope_match.py) uses the same event format for each check. Each `scope` contains the exact `proposalId` and `actionDate` plus the fields below. Identifiers compare exactly. Each reviewer attests to one question under this policy. A reviewer can cite the same underlying document in a separate assessment, with a distinct event reference.

| Case and record key | Additional fields in `scope` | Question |
| --- | --- | --- |
| `lot.qualification` | `entity site tool supplier part revision` | Did engineering qualify this part revision for this tool at this site? |
| `lot.coa` | `entity site supplier part revision lot` | Does the supplier's certificate of analysis cover the lot and receiving site? |
| `lot.buyer` | All lot fields, including `buyer` | Does the buyer's written approval cover this installation? |
| `purpose.clause` | All purpose fields | Does the named contract clause apply to the proposed use? |
| `purpose.controller` | All purpose fields | Did the controller consent to this training use? |
| `purpose.processor` | `entity processor dataset clause` | Was this processor appointed for the records under this agreement? |
| `purpose.destination` | All purpose fields | Did security check this processing destination for this training use? |
| `pool.balance` | `entity pool account currency` | Does the subsidiary have enough unrestricted cash for the draw? |
| `pool.authority` | All pool fields | Does the subsidiary's mandate cover this draw? |
| `pool.availability` | All pool fields | Does bank evidence establish access to this amount by the action date? |

Use the part after the dot as the record's `key`. The exact `subject` fields for each case are as follows.

- **Lot** uses `entity site tool supplier part revision lot buyer`. Moving the same lot to another tool reopens qualification and buyer approval. The lot certificate still fits if its other fields match.
- **Purpose** uses `entity processor dataset purpose destination clause`. The entity is the controller. The proposal must specify `model-training`. An old assertion can describe `customer-support`. For `clause`, a reviewed `yes` establishes applicability only. A supported `no` makes that clause inapplicable. An unknown answer leaves applicability open. The internal policy independently requires controller consent, processor appointment and a destination check in every case. The controller's consent is distinct from consent by individuals.
- **Pool** uses `entity pool account currency amount`. The entity is the proposed borrower and the currency is `TWD`. A reviewed balance can support a different amount after recalculation. The mandate and bank confirmation are amount-specific. The exercise assumes the reviewed restrictions and any earlier confirmed access remain in force through the draw date.

## Prepare a local packet

1. Copy one of the three inputs. Keep the five top-level fields `schema` (`wse-scope-match/1`), `case`, `context`, `subject` and `records`. Supply the `proposalId`, `preparedOn`, `actionDate` and `policy` (`scope-review/1`) in `context`. Use one fixed proposal per packet. Preserve earlier proposals separately. Never change what a reviewer originally assessed to make it fit a new request.
2. Start with `records: []`. Review it with `wse.scope_match.review(packet, cutoff)` to see each finding's `expected` dimensions. Record the scope stated in the evidence, including any differences. Use opaque identifiers of 1–80 ASCII letters, digits, dots, underscores or hyphens, starting with a letter or digit. Omit an unavailable record. The validator rejects blanks, wildcards and a [finite list of reserved values](../wse/atlas.py), including `unknown`, `null` and `undefined` regardless of case. Translate local missing-value codes before submitting. Matching identifiers alone cannot authenticate a record.
3. Append up to 512 records, each containing `key`, `ref`, `reviewer`, `recorded`, `validFrom`, `validThrough`, `state` and `scope`. Event references must be unique even when compared without regard to letter case. Record dates as `YYYY-MM-DD`. The recording date must fall between preparation and action, inclusive. The cutoff may be later for historical inspection. Each row must be well formed, including rows beyond the cutoff.
4. Use `yes`, `no`, `unknown`, `conflict` or `withdrawn`. Only an affirmative `balance` record carries `gross` and `restricted` amounts on the record itself. Use whole units up to 10¹⁵, with `0 ≤ restricted ≤ gross` and a positive proposed amount. Only an affirmative `availability` record carries `availableOn`, the first date of access confirmed by the bank. A valid bank statement can establish that cash will arrive too late.
5. Submit a [decision request](ROUTE.md) with `expectedWorkflow` set to `match`. Bind it to a trusted packet digest when integrating. Preserve the request, output and code revision. Files are unsigned and unencrypted. Keep originals and sensitive records in an authorized system.

## Follow the result back to the record

Each key represents one stream of replacement assessments for this proposal. The [Lean resolver](../engine/Wse/BoardEvidence.lean) uses the latest day known by the inclusive cutoff. It considers **all** assessments on that day. A superseded approval cannot resume effect because its replacement expired, was withdrawn or describes another scope. A matching refusal yields a hold on a mandatory check. Opposing current claims conflict. A mismatched refusal cannot establish a refusal of this proposal.

- `native.findings` keeps the check ID, owner, next step, interpretation, applicability, evidence sufficiency, evaluation and original `ruleReason`. Inspect `expected` against each visible `records[].scope`, `differences` and `validOnAction`. The `current` disposition identifies the latest day, even if the record is unusable.
- `reason` distinguishes absence, scope mismatch, validity, withdrawal, conflict, rejection and numeric failures. `state` reports the evidence resolution. A matching `yes` for a balance confirms the inputs. The arithmetic can still show a shortfall. When current balances or availability dates disagree, the affected figures stay `null` and the calculation remains open.
- Python validates the packet, compares scope fields, maps dates outside the validity interval to unknown support, and computes `net = gross − restricted`, `shortfall = max(0, amount − net)` and the timing comparison. [Lean](../engine/Wse/Semantics.lean) evaluates the conditions, applicability and aggregate status. An established blocker takes priority over an open check. Both lists remain visible.
- `visiblePacketSha256` covers the input through the cutoff. `engine` identifies the two executable and input digests. General [resolver properties](../engine/Wse/BoardProofs.lean) apply to their encoded inputs. The Python mappings, source authenticity and professional judgments have no new formal proof.

The scope excludes physical testing, installation safety, legal and privacy determinations, underlying account verification, later cash movements and real authority to act. No external party has verified these fictional examples.

## 核對範圍與日期

[比較三個模擬案例](https://andydrewie.github.io/world-standards-engine/match/?lang=zh-Hant)

每個案例的後續工作區都可展開並複製空白查核清單。請在組織核准的系統內填寫。模擬案例的 DPA-7.2 只有條款編號與適用性判斷，須另查簽署原文和例外。ZONE-B 是處理區代號，不能據此判斷適用哪個國家的法律。

晶圓廠要裝的是 L-42 批次的零件。L-41 的分析證明無法證實 L-42 合格。隔天正確的證明送達，買方卻明確拒絕變更，這時就要暫緩安裝。

供應商原本獲准處理客服工單。若要用來訓練模型，依本例的內部政策，即使指定條款不適用，也必須另行確認資料控管者同意、受託資格及處理地點。集團資金池有新臺幣 8,000 萬元，子公司仍須證明自身可動用的餘額、提取授權及到款日。12 月 15 日的資料顯示可動用 600 萬元，距需求還差 200 萬元，銀行確認的到款日也晚了一天。

請先讀最外層的 `handoff`。只要還有截止日後的紀錄，或預定行動日期已過，就應依 `reassess` 重新審查。依 `blocking` 與 `open` 逐項核對 `native.findings` 的文件、適用範圍及負責人。所有文件和政策都是虛構的，`human-review` 只表示可送交人員審查，安裝、使用資料或動用資金均須另行授權。
