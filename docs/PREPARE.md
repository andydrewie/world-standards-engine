# Prepare a production decision · 提案與決議追蹤

[English exercise](https://andydrewie.github.io/world-standards-engine/prepare/) · [繁體中文演練](https://andydrewie.github.io/world-standards-engine/prepare/?lang=zh-Hant) · [Research and limitations](../runs/commitment/README.md) · [Paired trial](../research/commitment/pilot/README.md)

A packaging team wants to deliver the first lot by 5 February. The purchase of a new plant, permission for an expansion beyond the approved scale and actual employment conditions would all require different evidence. Here a preparer chooses **one** installation envelope inside an assumed approved, unfinished project. The date-only environmental change, line start, shift regime, buyer rider and partner use are fictional. The issuer is a research reference. No company participated.

## What to bring to the meeting

1. Compare the three bars against the dotted customer deadline. Select **Single crew** to see why 750 minutes on an ordinary workday defeats the lowest price. Open the finding for the rule, source, input, repair and responsible reviewer. The same plan has disputed utility capacity and an additional community impact the model cannot resolve.
2. Select **Partner line**. The line could be ready on 3 February. Water recovery testing finishes a day later, so the margin is only one day. The customer must accept the partner arrangement. The rights holder and two public authorities each have separate roles. A group asset fact cannot establish spendable funds at the signing entity.
3. Switch to **Buyer agrees**. One question changes among 72 option findings. The illustrative preference for the fastest eligible plan points to the partner. **Meeting** records finance's dissent and a conditional decision tied to the exact reviewed papers. Check the authority, mandate, backup slot and deadline. [Why some matters require shareholder action](../research/commitment/governance/README.md).
4. Choose **Support withdrawn** to see one environmental finding reopen even though the buyer still agrees. Or take **Lot delivered** from the same meeting. That branch records a timely test-slot receipt, delivery four days after plan and three after the target, and TWD 32m above the high estimate. Ask when the partner actually used the process. Late delivery alone cannot establish unauthorized use.
5. Download **Meeting brief** for the seven questions, objection, exact resolution, remaining work and source references. Switch languages for the other brief. Free text stays verbatim. **JSON** carries the full history. Retain its head digest independently. **XBRL** carries the scoped assessment and estimates only.

The public site reads prepared snapshots. It has no intake or decision submission. Changing the snapshot selects another recorded state. In the [evidence-review candidate](review-legacy.md) the reader checks snapshot and XBRL bytes against the page’s manifest before display or download. Save any edited local history before switching or reloading.

## Local rehearsal

Use only synthetic information. There is no authenticated access, protected storage, binding vote, execution, automatic monitoring or professional opinion. All files include unredacted inputs. Use Python 3.12 and [Elan](https://lean-lang.org/install/). From the checkout root use a new virtual environment.

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
lake build Wse wse-eval wse-evidence
python -m apps.commitment.server --port 3030
~~~

Open [the local room](http://127.0.0.1:3030/). With **Partner line** selected choose **Edit & record**. Set evidence through 14 December 2026, choose buyer consent, Yes, and give a synthetic receipt reference. Reassess. Try a later withdrawal on 15 December. Reversing a record on the same day leaves competing claims visible under the daily replacement policy.

For the follow-through test, start from **Buyer agrees**. Add an objection. Record a conditional choice with exact wording, owner, prerequisite and due date before start. Log a timely condition receipt. Simulate the actual delivery, date learned and total TWD. Inspect the comparison with the selected version. A late receipt, new challenge or changed terms require reconsideration. The exercise accepts one first-lot observation. It does not assert that an implementation was permitted.

For another exercise, open **Exercise template or saved history**. The empty ledger retains TSMC’s identifier and the simulated site, timing, costs and proposed board route. TSMC is the only common actor across the three families. A different name cannot establish applicability. Replace all scenario assumptions, use a distinct ID and compare two to four alternatives. Confirm worker, environmental and rights premises for each option explicitly. A true transfer needs the exact grant description including process, revision, entity, recipient, place and term. The model cannot read a contract. Set any unverified premise to null. Use **Edit & record** to add a reviewed record to a specific option. [Field definitions](../wse/commitment.py) · [Dependencies](../wse/commitment_rules.py) · [Input example](../cases/commitment/ramp.json)

The simulator requires a receipt for the prior condition before recording a replacement choice. It has no cancellation procedure. Never record completion of abandoned work. Review surviving duties outside the exercise. Reassessment is prospective through the start date. The separate first-lot closeout can record delivery and spending after that date.

## Reproduce without the browser

Use new output paths. The commands print a history head. Compare the second result with the first or supply the retained digest to `--head` on resume.

~~~sh
python -m wse.meeting --template draft.json
python -m wse.meeting --proposal draft.json --save draft-history.json
python -m wse.meeting --stage 3 --save returned.json --brief meeting.txt --xbrl assessment.zip
python -m wse.meeting --resume returned.json --language zh-Hant --brief meeting-zh.txt
python -m wse.meeting --stage 4 --save delivered.json
~~~

Stages 0, 1 and 2 are the proposal, buyer revision and conditional meeting. Stages 3 and 4 are alternative continuations. A repeated `--event path.json` argument applies each additional event in order. See [event definitions and complete journey](../wse/followthrough.py). Changes preserve the ledger prefix. Use `evidence` in [the joint module](../wse/commitment.py) for a new attestation. Keep older claims bound to their original subject. Import checks projections by replay. An attacker able to replace the entire file can also compute a new digest. A retained trusted head detects this, but cannot establish a signer's identity.

## 操作重點

「演練範本或開啟紀錄」僅清空佐證紀錄，仍保留台積電識別碼、模擬廠址、時程、金額和核決路徑。三類審查名單僅共同涵蓋台積電。系統未提供撤銷原條件的程序，請勿把放棄的工作登記為完成。啟動日之後僅支援首批交貨與支出對照。

在「提案」比較三種方案。單班方案工時超限，分段投產晚十一天。協力方案須等回收水測試完成，僅有一天緩衝。選「客戶同意」查核佐證，再看「會議決議」的條件和異議。「撤回佐證」和「交貨結果」是同一次會議後的兩個不同情境。前者重查環評承諾，後者對照交期與支出。原始評估與決議均保留。

本機版可於「編輯與記錄」選擇方案，更新交期、工時、核決依據或佐證並重算。練習時將資料日改為 2026 年 12 月 14 日，選「客戶同意」及「是」，填寫模擬文件編號。另可記錄異議、附條件決定、條件履行與交貨結果。切換案例前請下載 JSON。僅限模擬資料，不具表決或執行效力，並無企業參與。

## Challenge the decision with another packet

A second machine reviewer used the empty-ledger template at 8aef02d. [CELL-18](../cases/commitment/cell.json) reserves an existing test cell within a simulated delegation. Compare the upper cost estimates of two crews. A known lack of consent initially leaves the weekday plan conditional. Written acceptance lets the TWD 40m option win over the TWD 50m alternative. Withdrawal removes support and the preference returns to the combined crew. The original weekday choice still needs reconsideration. This is a synthetic scenario transfer within the same actor configuration. There is no actual mandate or partner use.

~~~sh
python -m cases.commitment.replay --save cell-history.json
python -m wse.meeting --resume cell-history.json --brief cell.txt --xbrl cell.zip
~~~

Open `cell-history.json` in **Edit & record → Exercise template or saved history**. Inspect all three versions. The [short replay](../cases/commitment/replay.py) gives runnable examples of attaching a claim to the correct option, raising a question and appending a later correction. It checks the independent file’s original digest. When adapting the case, use a new ID, discard its sample evidence and create new bindings for your own exercise. Keep the supplied fixture unchanged.
