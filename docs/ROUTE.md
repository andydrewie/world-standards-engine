# One request, one decision to review

[繁體中文](#本機決策介面) · [Try the treasury example](https://andydrewie.github.io/world-standards-engine/advance/) · [Input](../cases/route/advance.json) → [Full result](../runs/route/advance.json) · [JSON Schema](decision-route-v1.json)

**A supplier changes the payee after treasury finishes its checks. Which work can the team keep?**

In this fictional case, the buyer already has USD 60,000 outstanding. Its internal policy caps gross exposure at USD 100,000. An advance for another USD 25,000 initially fits. Paying a different party raises fresh questions about the account, settlement of the debt and authority to pay. An increase to USD 50,000 takes the gross amount to USD 110,000. The policy allows no credit for the claimed guarantee.

| Evidence through | What the team knew | Result on that date | Next step with all three versions in hand |
| --- | --- | --- | --- |
| 14 Dec 2026 | The first payee had support on 12 checks. | `human-review` | `reassess` · two later versions exist |
| 15 Dec | Five checks retain support. Seven reopen. | `investigate` | `reassess` · one later version exists |
| 16 Dec | Nine checks are open. Gross exposure exceeds the limit by USD 10,000. | `hold` | `hold-proposal` · resolve the excess and review the open items |

The first date answers a historical question. A caller that reads only the original positive result could pass along a superseded instruction. **Route on the outer `handoff`.** A payment, signature, publication or operational release always requires separate authority.

## Run a disposable case

Start from the [repository root after setup](../README.md#run-the-engine). The first run installs pinned Python dependencies and builds Lean. Use a clean output path. A tokenized example is included.

~~~sh
./scripts/review --route cases/route/advance.json > review-result.json
./scripts/review --route --describe
~~~

After setup, run the same command with the project interpreter or stream JSON over standard input.

~~~sh
.venv/bin/python -m wse.route - < cases/route/advance.json
~~~

For an integration, preserve a trusted copy of the full request. This caller checks that the response matches the action and the complete request, then uses the permitted next step. Run it with the project interpreter.

~~~python
from wse import route
from wse.records import canonical, digest, load

request = load("cases/route/advance.json")
request["expectedWorkflow"] = "advance"
result = route.evaluate(request)
if (result["version"] != "decision-route/1"
        or result["workflow"] != "advance"
        or result["requestSha256"] != digest(canonical(request))
        or result["permissions"] != {"approve": False, "execute": False, "publish": False}):
    raise ValueError("Stop and verify this response")
print(result["handoff"], result["blocking"], result["nextStep"][0])
~~~

The result starts with `hold-proposal` and `['gross-limit']`. A caller may display the evidence and request review. It must never interpret a successful process exit as permission to act.

[Run the retry example](REPLAY-CONTRACT.md) to compare three responses, repeat one request and test stale input, a late reply and a truncated result. A repeat calculation must never create a second business instruction.

## What travels across the interface

1. Submit one `decision-request/1`. Include the original `packet` and a calendar `cutoff` such as `2026-12-16`. The engine derives the workflow from the packet. A reviewer chooses the correct workflow, policies, jurisdiction and scope before submitting it.
2. Bind an integration to an expected workflow and a trusted full-packet digest using `expectedWorkflow` and `expectedPacketSha256`. The optional `previous` field compares an earlier date within the same packet where supported. The router rejects unsupported comparisons.
3. Inspect `handoff`, `historicalOnly`, `excludedLater` and `actionDate`. A later assertion or snapshot, or a cutoff after the action date on supported workflows, requires reassessment. The engine can only see records supplied in the packet. Check for newer instructions outside it. A date here is an explicit review date, independent of the computer clock.
4. Read `blocking`, `open`, `manualSources`, `owner` and `nextStep`. The last two are guidance in English and Traditional Chinese. Resolve **every** applicable blocker and gap. A proposed role assigns no authority.
5. Inspect `native` for the workflow-specific result, selected coverage, references, financial assumptions and dated evidence. Preserve the input and the exact code and policy revisions separately. A result cannot substitute for an input. The native result may include sensitive references.

| Outer handoff | What a caller should do |
| --- | --- |
| `reassess` | Obtain current records. Keep this view for history only. |
| `hold-proposal` | Pause the requested action. Read the specific failed condition or challenge the assessed assumption. |
| `seek-evidence` | Request the missing record, clarify coverage or resolve conflicting evidence. |
| `human-review` | Refer only the assessed question to an authorized person. Confirm remaining obligations first. |

The native brief can have a narrower handoff, such as challenging an acquisition assumption. The common interface preserves that meaning under `native`. A decision on one assumption cannot decide the whole deal. All three outer permissions remain false on every result. Keep transaction and access controls outside the model.

## Accepted inputs

| Workflow | Native packet to put under `packet` | Example cutoff | Earlier comparison |
| --- | --- | --- | --- |
| `advance` | [Reviewed advance](../research/atlas/advance-reviewed.json), `wse-source-review/3` | 2026-12-14 | Yes, with earlier history |
| `sources` | [Selected questions](../research/atlas/supplier.json), `wse-source-review/1` or [with intent](standards/intent.md) under `/2` | 2026-12-14 | Yes |
| `supply` | [Saved order](../runs/chain/change.json), `supply-review/1` | 2027-01-13 | Use the saved history |
| `decision` | [Saved review](../runs/decision/offer-v2.json), `decision-history/2` | 2026-12-08 | Use the saved history |
| `acquisition` | [Customer retention](../cases/diligence/acquisition.json), `wse-diligence/1` | 2026-12-18 | Yes |
| `bond` | [Liquidity](../cases/diligence/bond.json), `wse-diligence/1` | 2026-12-18 | Yes |
| `capacity` | [Family board](../cases/capacity/reconsidered.json), `wse-capacity/1` | 2026-12-17 | Rerun at each date |
| `match` | [Scope and timing](MATCH.md), `wse-scope-match/1` | 2026-12-18 | Rerun at each date |

For `match`, choose the [lot](../cases/match/lot.json), [use of support tickets](../cases/match/purpose.json) or [subsidiary draw](../cases/match/pool.json). Check `native.case` and `native.subject` against the intended action. All three use the same workflow. Supply an independently retained `expectedPacketSha256` to detect a swap. With the full histories, the 14–17 December views route to `reassess` because later evidence exists. The 18 December review can go to a person. After the proposed action date of 21 December, run a new review. [Compare evidence and dates](MATCH.md).

A saved order or decision uses its own last review cutoff. A generic source packet cannot stand in for an advance once it names the WSE advance policy. A lookup-only reference or a review with no supported applicable question cannot pass through as ready. An omitted duty can remain undetected. Use the [specialist Scope 1 workflow](SCOPE.md) for opinions and XBRL. The router currently accepts the listed inputs only.

## Transport, failures and trust

Run `./scripts/review --decision` and keep the local server on loopback. A same-origin browser app can POST JSON to `/api/route`. With the server running at the default port, test it locally.

~~~sh
curl --fail-with-body -H 'Origin: http://127.0.0.1:8765' \
  -H 'Content-Type: application/json' --data-binary @cases/route/advance.json \
  http://127.0.0.1:8765/api/route
~~~

The Python, CLI and loopback paths replay the same native inputs. Each requires a JSON object with unique keys, finite numbers and a maximum request size of 16 MiB, both on the wire and after canonical encoding. The schema checks the outer structure. Each engine validates the native packet, version and evidence. The public website displays prepared cases. It accepts no private submission through this endpoint.

- A computed result returns HTTP 200 or exit 0, including a hold. Input errors return 400 or exit 2. Evaluator failure returns 503 or exit 1. Guard failures can return 403 or 413 without a decision. For a missing, unknown or inconsistent response, stop and seek review.
- A `decision-error/1` contains a fixed `error` code and bilingual recovery message. Python raises `route.RouteError`. A stale digest, wrong workflow, unsupported version, invalid history or contradictory grant produces no decision. The CLI emits errors on stderr.
- `packetSha256` covers the full packet, `requestSha256` the complete request, and `digest` the result before adding its digest field. Use [WSE canonical encoding](../wse/records.py). A native visible-packet digest may cover only the earlier evidence. Different builds can change executable hashes.
- Keep the trusted digest separate. Anyone who edits a plain file can recalculate its hash. Local JSON files are unencrypted. Origin checks protect the browser boundary and provide no user authentication. Keep personal data, legal advice and bank details in authorized systems. Use opaque identifiers.
- Lean evaluates the modeled findings. Python validates and routes the packets and calculates the scoped commercial comparisons. This release has no new proof for those mappings and no independent practitioner assurance. [Roadmap and authority model](DECISION-ROUTING.md) · [Verification](../runs/route/README.md).

## 本機決策介面

[開啟預付款案例](https://andydrewie.github.io/world-standards-engine/advance/?lang=zh-Hant) · [試算產能與訂金](https://andydrewie.github.io/world-standards-engine/capacity/?lang=zh-Hant)

供應商改由關係企業收款，原有 12 項查核中有 7 項須重審。之後預付款提高為 5 萬美元，加上尚未收回的 6 萬美元，超過買方 10 萬美元的上限。這份模擬政策不允許扣除擔保金額。應暫緩提案，處理超額並釐清其餘 9 項問題。

使用上方指令，將原始資料放入 `packet`，指定 `cutoff` 截止日。請以最外層的 **`handoff`** 決定下一步。先前結論即使是 `human-review`，只要資料中已有更新的紀錄，外層便會要求 `reassess`。系統看不到未提交的新資料，須另行核對現況。

- `hold-proposal` 暫緩提案。請看 `blocking` 與 `native`，確認是哪項條件未滿足。
- `seek-evidence` 請依 `open`、`manualSources` 和 `nextStep` 補件或釐清適用範圍。
- `human-review` 只可將本次審查的問題交給權責人員。簽約、付款、開工與發布均須另行授權。
- 整合時指定預期流程與來自可信來源的摘要值。若版本、原始資料或流程不符，或服務無回應，請停止並交由人工核對。

[零件批次、客服資料用途與子公司資金](MATCH.md#核對範圍與日期)共用 `match` 流程。請核對 `native.case`、`native.subject` 和事先保管的完整輸入摘要。資料包含新紀錄，或已過預定執行日，均須重審。[測試重送和延遲回覆](REPLAY-CONTRACT.md#重送預付款審查)

本機檔案未加密。只使用經授權的代碼，敏感原件另行保管。公開網頁只有預先計算的模擬案例。這個介面沒有連接銀行，也無權授權付款。
