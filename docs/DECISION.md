# Review a proposed commitment · 審查擬議承諾

Use Python 3.12, Bash, [Elan](https://lean-lang.org/install/) and an internet connection for the first dependency installation. From the repository, run `./scripts/review --decision`. The script builds the two Lean programs and launches a loopback server. Open [the decision editor](http://127.0.0.1:8765/decision.html). Use `--port 8766` if the default is occupied. With this flag the root opens the [task chooser](http://127.0.0.1:8765/reviews/). [Scope 1](SCOPE.md) stays at [/index.html](http://127.0.0.1:8765/index.html).

[本機審查清單](http://127.0.0.1:8765/reviews/zh-Hant.html)提供四種決策與其他工具。新版決策檔逐版連結，舊檔保留原有的較弱歷程保證，兩者都沒有數位簽章。首次使用需連線安裝相依套件。於專案目錄執行 `./scripts/review --decision` 後，開啟[決策工作區](http://127.0.0.1:8765/decision.html)，選擇「繁體中文」。輸入擬議行動、日期與佐證，修訂時比較前後結論。關閉前請儲存 JSON，檔案未加密。工具僅核對選定條件與輸入紀錄，仍須由權責人員審查。

For a proposal that changes several links in a supply chain, open [Follow a phone](CHAIN.md) on the same server. Its versioned model supports declared order commitments and selected additional questions. The four profiles below retain their own packet format.

1. Choose one of four profiles covering [equipment, design and trial dates](../cases/decision/policy.json) and [buyer electricity](../cases/decision/buyer.json). Use a stable legal entity ID, exact site, item, version, scope and decision owner. State the action date and the last day of evidence to consider. Confirm which obligations and reference editions actually apply. The selected profile sets the questions. It cannot discover every applicable rule.
2. Enter dated review findings with locators in your evidence system. Record a failure as a negative, an unknown as unknown. The records are your assertions and the references are text. Keep the original tests, grants and permits. The tool cannot authenticate them or identify an omitted fact.
3. Enter a single currency, the conditional loss, incremental review cost, delay in days and net cost per day. Enter a low and high reduction in **percentage points**. Use zero for an explicit zero, leave unknown values blank. A financial upside never clears a failed check.
4. Revise the proposal or enter a later finding. Compare any saved revision, download the brief and **save the JSON before closing**. Local files are unencrypted. The workspace is in memory. The file contains all saved revisions, their references and assumptions. Reopen it to run the evaluators on each revision. Use `.venv/bin/python -m wse.decision PATH.json` to inspect the final trace. Up to 50 revisions per file, 16 MiB. New packets link each revision to its predecessor. [Legacy history and integrity limits](DECISION_HISTORY.md) explain what a trusted copy can establish. An unsigned packet cannot authenticate its author.
5. A ready result means the selected checks support human handoff. Confirm current evidence, other obligations, authority and sign-off before execution. This model grants no execution permission.

### Evidence semantics

A check is one replacement stream per tool or proposal. Lean takes every record on the latest visible day. It checks entity, site, action date and scope before reading the assertions. A wrong later binding cannot resurrect an earlier pass. Withdrawal wins on the same day. A simultaneous yes and no remains a conflict. A later confirmed review replaces the prior day's finding. Revisit independent conflicting sources with a qualified reviewer before entering a consolidated assessment. See [definitions](../engine/Wse/BoardEvidence.lean) and [properties](../engine/Wse/BoardProofs.lean).

The Python adapter binds the object and the selected edition to each record. A change to either requires fresh assessment. Cost and owner edits preserve technical checks. Dates are inclusive local calendar days. The cutoff cannot follow the planned action. This tool prepares decisions before action. [Historical reconstructions](../research/decision/README.md) evaluate later disclosures separately.

[Equipment editions](../research/decision/acceptance-sources.md) differentiate historical NIST guidance from the later SP 800-53 Rev. 5 and CSF 2.0. Recovery demonstration is an additional WSE precaution. [Design rights](../research/board/rights.md) draw on Taiwan Trade Secrets Act articles 2 and 10. Independent draft review is a WSE safeguard. [Environmental milestones](../research/board/env.md) require the actual project instruments. The 2024 reference is a project example, not a backdated application of the law as amended in 2025. These dates select a research source set. There is no automated legal update service. Confirm current editions locally.

### Compare a rollout

The [synthetic ledger](../research/decision/revision/ledger.json) is a template for a single fixed plan with two evidence cutoffs. Run `.venv/bin/python -m wse.rollout LEDGER.json --trace`. Each tool needs a stable ID, site and exact build in `object`. Each event identifies its tool, check, state, reference and recorded date. An event inherits the plan's entity, intended action date, site and object unless its own site or object is specified. **Freeze the roster before mapping.** Never edit the plan in place to represent a build or site change. Use the editor to revise the scope while preserving original bindings. The batch import is a one-time mapping, not a signed archive. It binds each event to the reference edition for its recorded day.

For exact reproduction run `source .venv/bin/activate`, then `python -m unittest tests.scope.test_decision`. For browser checks install Playwright and Chromium as in [CI](../.github/workflows) and run `python -m tests.scope.decision_ui`. [Research, authority and economics](../research/decision/README.md) · [XBRL processor setup](REPOSITORY_SETUP.md)

### Has the equipment standard changed?

After saving a current equipment review, run the optional check from the repository root.

~~~sh
.venv/bin/python -m wse.standards --latest --review PATH.json
~~~

Omit `--review PATH.json` to check the sources alone. This requests the latest stable release metadata from the US NIST OSCAL GitHub repository and downloads two public catalogs. Only the static public URLs leave your machine. For offline comparison use `--directory DIR` instead of `--latest`, with files named `nist-53-r5-oscal.json` and `nist-csf-20-oscal.json` in that directory.

The [verified snapshot](../research/decision/catalog-check.json) matched NIST’s [v1.6.0](https://github.com/usnistgov/oscal-content/releases/tag/v1.6.0) on 12 December 2026 UTC. The [prior release comparison](../research/decision/prior-catalog.json) illustrates why a byte change needs interpretation. The two releases have identical text for CM-3(2), CM-4(1) and ID.RA-09. The ID.RA-09 control object changed how risk-party and example metadata are marked. The full file, control object and statement text each have their own digest.

A nonzero exit requires source review. Inspect `reviewChecks`, the affected evidence references and the control comparison. The SP 800-53 catalog feeds the isolated-test question. CSF feeds build integrity. Recovery is an additional WSE precaution. A missing or different file conservatively reopens its mapped source checks, even if selected sentences match. Unknown metadata requires checking both sources. Confirm edition, external context, adoption and effective dates before accepting any revision. The checker cannot automatically amend the interpretation, discover every later publication or change a preserved decision. It covers only the modern equipment reference set.

設備案件另可執行上方指令，查核 NIST 公開目錄。只下載公開資料，案件檔留在本機。檔案變動或無法取得時，請複核受影響的項目。系統不會因此自動改寫規則或過往判定。

### Prepare a customer response

Run `./scripts/review --decision` and [select the buyer review](http://127.0.0.1:8765/decision.html?profile=buyer). [繁體中文](http://127.0.0.1:8765/decision.html?profile=buyer&lang=zh-Hant) · [Read the case](../research/decision/apple/README.md)

Open `runs/decision/offer-v2.json` for a six-revision fictional buyer response or start a new review. Use a separate packet for each reporting boundary. Enter the global production scope, reporting period and request in the description. Supply the electricity used and the amount supported by qualifying sources for that scope. Zero or missing consumption cannot establish full matching. Mark the source review separately from the arithmetic. Enter a commercial scenario or leave values unknown.

The offer comparison uses exact decimal input strings for unit price, cost, premium, incremental cost and investment, up to four decimal places. Percentage inputs accept hundredths of a percentage point. Base and offered chances are assumptions for the same order. Evidence fit cannot confer an award and commercial upside cannot cure a missing condition. Save and replay the packet with `.venv/bin/python -m wse.decision runs/decision/offer-v2.json`.

[Find dated issuer leads](../research/decision/network/README.md) using `.venv/bin/python -m wse.customers 2330` or `.venv/bin/python -m wse.customers --source apple-2022`. The output identifies public commitments. It imports no affirmative evidence into the buyer workspace.
