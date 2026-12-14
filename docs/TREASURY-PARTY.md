# Who would receive the advance? · 這筆預付款由誰收取？

**The seller’s callback for payment-v1 covers vault-01.** On 15 December, the seller requests payment to affiliate-39 at vault-02 under payment-v2. Retain the seller’s records. Obtain the affiliate’s ownership file, two market reviews, a new independent callback, the collection and discharge terms, and evidence for the provider on this route.

**賣方先前的回電只確認 payment-v1 與 vault-01。** 12 月 15 日，賣方要求依 payment-v2 改付 affiliate-39 的 vault-02。保留賣方的紀錄，補查關係企業的所有權、兩個市場的限制、獨立回電、代收及清償條款，以及支付服務商在這條路徑上的服務範圍。

This page defines **buyer-party/1**, an invented internal policy for Example Buyer’s order 42. The exercise assumes adoption on 14 December 2026 through 31 December 2026 inclusive. The five checks supplement the [12 original questions](standards/advance-policy.md). No judgment here authorizes payment or establishes fraud, account authenticity, a real restriction, licensing, legal enforceability or actual discharge. No bank, list, registry or person is contacted. Practitioner review remains open.

本頁是模擬買方第 42 號訂單的內部政策，假定適用期間為 2026 年 12 月 14 日至 31 日（首尾兩日均計入）。五項補充查核與原有十二題分開記錄。系統不會查詢銀行、名單或登記機關，也不會聯絡他人。結果無法認定詐欺、帳戶真偽、實際限制、牌照、法律效力或是否已清償。付款另須授權，尚待專業覆核。

## Policy and evidence · 政策及佐證

| Clause | Buyer’s conditions and owner | 買方條件與負責人 |
| --- | --- | --- |
| P1 · ownership | The supplier diligence lead matches a dated ownership file for every party against owners-v1. Each file must trace exactly the controllers listed below. An explicit rejection blocks. | 供應商審查主管核對各方的所有權資料，須逐一追溯至 owners-v1 列出的控制者。明確駁回時暫緩。 |
| P2 · restrictions | The compliance lead checks every distinct party and controller in each market on trade-route-1. One applicable buyer restriction blocks even if another review disagrees. Unresolved identity or a possible match alone cannot prove a restriction. | 法遵主管逐一查核各方與控制者在兩個市場的限制。任何已確認的買方限制都須暫緩，即使另有相反紀錄。同名或待釐清身分本身不足以認定限制。 |
| P3 · account | The treasury controller needs a callback confirming this instruction, an account holder matching the payee and one identified requester. The seller’s listed contact must predate this revision. Requester, verifier and contact must be three different people. Denial, overlapping roles, a different holder, a revoked contact or reliance on the request itself blocks. | 資金管理主管核對回電確認、帳戶歸屬及單一申請人。賣方聯絡人須早於本版指示登錄。申請人、覆核人和聯絡人須為不同人。否認指示、角色重疊、戶名不符、資格撤銷或僅依變更申請查核時暫緩。 |
| P4 · contract | Contracts counsel needs terms covering this payee, full discharge and a bar on a second demand. Third-party collection also requires a signed mandate from the contract delegate within the mandate limit. Prohibition, retained claims, revocation, another signer or excess blocks. | 合約法務主管確認收款人、全數清償及排除重複求償的條款。第三方代收另須合約指定代表簽署的有效授權且金額在額度內。禁止付款、保留求償、撤銷授權、簽署人不符或超額時暫緩。 |
| P5 · provider | The payments lead matches seller, payee, provider, route, market, currency and supplier-advance service in both markets. An explicit refusal blocks. Only a record calling for an exception can use a dated buyer grant naming that record, market and exact payment. Both the grant limit and the buyer’s USD 25,000 ceiling apply. Neither can override a refusal or another rule. | 付款作業主管逐一核對雙方、支付服務商、路徑、市場、幣別與預付款服務。明確拒絕時暫緩。只有要求例外核准的紀錄，才可適用指定該紀錄、市場及本次付款的買方例外。金額不得超過個別額度及 25,000 美元上限。例外無法推翻拒絕或其他規定。 |

The fixed roster covers buyer-42 → owner-01, vendor-17 → owner-17 and owner-18, affiliate-39 → owner-17, provider-03 → owner-03 and guarantor-08 → owner-08. The guarantor enters only with undertaking-g1. The affiliate enters only as a proposed recipient. The two fictional markets are market-a and market-b. Shared owners count once per market. Direct payment has nine distinct subjects and 18 reviews. The affiliate adds one subject and two reviews. A shared owner cannot establish collection rights.

名冊涵蓋買方、賣方、收款人、支付服務商，以及提出 undertaking-g1 時的保證人。關係企業與賣方共用一名控制者，在各市場都只計一次。直接付款查核九個主體，共十八筆。改付關係企業另增一個主體、兩筆查核。共同控制者無法證明代收權。

P1 checks the files independently of P2’s reviews against the declared roster. Missing files keep P1 open. A conflicting owner list also opens the P2 population question. Check the union of declared and reported owners to retain known restrictions. An unfamiliar ownership or guarantee reference leaves the full roster open. Unknown routes leave P2 and P5 open. The roster is deliberately closed. Real intermediaries, additional markets, ownership discovery, legal thresholds, trade classification, sanctions screening, conduct and recourse require their own investigation.

## Record contract · 紀錄格式

The [Python implementation](../wse/treasury_party.py) takes one dated native snapshot and a separate object with `policy` set to `buyer-party/1`. Each of `ownership`, `restrictions`, `contacts`, `accounts`, `contracts`, `mandates`, `providers` and `exceptions` holds a list of records. Keep a list empty when no record exists. Use opaque fictional IDs. Keep account numbers and personal details out of the exercise.

- Each record has a unique `ref`, `recordedOn`, `validFrom`, `validThrough` and nullable `withdrawnOn`. Dates use YYYY-MM-DD. The cutoff includes records known on that date and excludes withdrawals effective by then. A positive record must cover the review and proposed payment dates. Known adverse records effective on the payment date still count. Records for other terms do not establish failure. An unavailable, expired, disputed or incomplete basis leaves the check open. A known applicable failure takes priority over a gap or conflicting support.
- `terms` identifies one exact revision by `snapshotOn`, seller, payee, account token, provider, instruction, route, contract, currency and integer advance in minor units. Accounts, contract reviews, collection mandates and provider exceptions require these terms. A change or reversion on a new date calls for new support. General provider service records can survive a change of amount. Exact amounts still govern exceptions. No guarantee offsets either limit.
- Keep earlier files. To resolve a conflict, record the withdrawal date on the disputed record in a later file and supply the replacement with its own reference. A new positive statement alone leaves a live denial in force. The surrounding [treasury review](../wse/treasury.py) maintains the dated files, native checks and current handoff. These Python comparisons have tests and no independent formal proof. Source integrity and the truth of declarations remain human responsibilities.

每筆資料保留獨立編號、登錄日期、效期起迄及撤回日。沒有資料時保留空清單。截止日之後才取得的紀錄不能回填先前判斷。肯定佐證須涵蓋審查日與付款日。缺件、過期或爭議須補查，已知適用的拒絕不會被另一筆肯定答覆抵銷。更正時保留原檔，在後續版本記錄撤回日及新佐證。帳戶、合約、代收授權及支付例外均核對完整付款條件與版本日期。恢復舊條件仍須重新確認。僅用虛構代碼，不要輸入帳號或個資。

## Reproduce · 重現

With the [project environment](REPOSITORY_SETUP.md) active, run these commands from the repository root. The first shows exactly what remains open after the payee changes. The [tests](../tests/atlas/test_treasury_party.py) cover the three original snapshots, all party and market combinations, changed and reverted terms, contradictions, timed withdrawal, duty separation and cent limits.

啟用專案環境後在根目錄執行。第一個指令顯示改付關係企業後須補查的項目，第二個指令執行測試。

~~~sh
python - <<'PY'
from wse.records import ROOT, load
from wse.treasury_party import example, findings
folder = ROOT / "research/atlas"
initial = load(folder / "advance-reviewed.json")["context"]["advances"][0]
changed = load(folder / "advance-affiliate.json")
for row in findings(changed, example(initial), "2026-12-15", "2026-12-18"):
    print(row["clause"], row["state"], *row["reason"])
PY
python -m unittest tests.atlas.test_treasury_party
~~~

Only the three pinned training snapshots can seed a fictional dossier through `example(snapshot)`. An optional `reviewed_on` supplies a later review date through 18 December. `controls(data)` describes editable fields in existing rows. Changing a term never generates a replacement file. The [native example](standards/advance.md) supplies the original facts. This buyer policy is a separate fictional source and supplies no new law or practitioner opinion.
