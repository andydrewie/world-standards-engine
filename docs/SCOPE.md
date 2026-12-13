# Review a reported Scope 1 claim

[繁體中文](#本機審查) · [Prepared example](https://andydrewie.github.io/world-standards-engine/scope/) · [Offline ZIP](https://github.com/andydrewie/world-standards-engine/raw/main/runs/scope/review.zip) · [Acceptance](../research/scope/acceptance.md) · [Release evidence and limitations](https://github.com/andydrewie/world-standards-engine/blob/main/runs/scope/README.md)

A preparer checks whether each document supports a particular assertion. A reviewer gets the brief and can inspect the source passages, challenge a mapping and reproduce prior assessments. The software cannot authorize publication or reliance.

## Start locally

Use a [repository checkout](REPOSITORY_SETUP.md), Bash, Python 3.12 with venv, and [Elan](https://lean-lang.org/install/). From the repository root run `./scripts/review`. It creates or reuses `.venv`, checks the [pinned dependencies](../requirements.txt), builds the Lean evaluator and serves [the workspace](http://127.0.0.1:8765/). The first start needs access to missing packages and the pinned toolchain. Stop with Ctrl+C. Tested on Linux. If the port is occupied, `./scripts/review --port 8766` opens a **different storage origin**. Return to the original address for the original draft.

For the offline copy of the prepared case, unzip `review.zip` and open `index.html` in a modern browser. If file navigation is disabled, serve that **extracted directory only** with `python3 -m http.server 8009 --bind 127.0.0.1 --directory /path/to/extracted` and open [the reader](http://127.0.0.1:8009/). It embeds the same evaluated public snapshots as the public site. No editor, document submission or live evaluation is available there.

## Try a fresh review

1. **Claim.** Import the [fictional assertion](../adapters/scope_xbrl/example.json) or use the download in the workspace. The processor binds the declared entity key, FY2025 period, East site • line 4, metric, **342.500 tCO₂e** and accuracy. Give the label Example Components Ltd, your preparer label, reasonable assurance, internal review for Finance and cutoff 1 April 2026. Re-import or explicitly detach to change the bound fields.
2. **Evidence.** Use the [fictional text](../cases/scope/line4.txt) or [training PDF](../runs/scope/sample/training.pdf). Record a title, version lab-1, reference identifying the file and page 1, acquisition on 1 April 2026 and documented availability on 21 March 2026. These are exercise dates. The signed date inside the example is 20 March. Leave availability blank when unknown. A later acquisition can support reconstruction at an earlier cutoff only with a separately justified availability date.
3. **Review.** Check the twelve suggestions against their passages. For this exercise only, record the fictional company registry and line list as your grounds for accepting the entity and population correspondence. Do not infer either from a similar name. Terms of reliance are absent. Leave them open. You may reject suggestions, correct a value with the lines and reason or keep competing readings. [Extraction limits and locators](../research/scope/extraction.md).
4. **Compare.** The verified example has eleven technical matches, with **reliance unresolved**. Ask the engagement owner which uses are covered. Inspect the amount and line 7. Export the [brief](../runs/scope/sample/training-1-en.txt), JSON and WSE XBRL ZIP. JSON preserves all versions through the selected assessment. The ZIP projects that assessment and includes a reusable assertion and validation receipts.
5. **Revise.** In Evidence withdraw the document effective 1 April, give a reason and assess again. Support from this document ends across all eleven comparisons. [The second brief](../runs/scope/sample/training-2-en.txt) preserves the cause. Select the first revision to recover the match. To replace a document, withdraw the old one and add a new candidate. Review the new passages before use. To correct a prior interpretation, update that reading and record why. Preserve genuine competitors as separate readings. Never mark an unresolved issue resolved just to advance.
6. **Return.** Wait for the saved indicator. Close and reopen the same address in the same browser profile. To transfer the assessment, export JSON first and open it in the new local workspace. Confirm the selected revision and digest against a separately trusted receipt. Protect both copies.

### What stays on the computer

The service accepts JSON only on its loopback origin and does not keep a server-side packet store. Do not expose it through hosting or a tunnel. Use only trusted, authorized local material. One unencrypted IndexedDB workspace per origin holds the draft, extracted text, proposals, accepted readings, imported assertion and history. A selected file must be extracted before its contents are retained. Original PDFs stay with their custodian. Text, identifiers, passages and references can be sensitive in **all exports**. The preparer is a declared label. Neither a hash nor that label authenticates a human.

Keep a separate backup. Browser clearing, quotas and private browsing can remove work. If saving fails, keep the tab open, export assessed versions and resolve storage or conflicting tabs. Check permission before transferring any packet. If a replay fails, check the server and model first, then restore a trusted export. Erase in the storage menu removes the local browser copy. Downloaded files, other profiles and backups remain. No secure deletion guarantee. Limit of 12 documents, 50 revisions and 16 MiB per local assessed packet. Archive before reaching a limit. Repeated revisions retain the extracted text.

## Exactly what is assessed

[scope1-fit/1](../research/scope/interface.md) applies only to a declared request for direct verification under ISO 14064-1:2018 inventory criteria and ISO 14064-3:2019 procedure. The assurance level must match exactly. A missing edition needs judgment. Do not translate uncertainty into an asserted mismatch or substitute another standard by editing a label. Assessment uses the stated evidence cutoff. Acquisition, documented availability, issue date and reporting period are separate.

One candidate goes into one Lean alternative. The evaluator compares document availability, direct verification, legal entity, metric, amount, unit, period, population, procedure, criteria and level. Quantities are unsigned exact decimals. Only a reviewed factor of 1,000 between kilograms and tonnes is supported. Separate documents cannot jointly fill gaps in this version. A known mismatch can be decisive alongside unknown or conflicting readings. An unresolved identity or site mapping is visible. Corrections preserve the prior revision. An availability change or withdrawal changes which readings can contribute. Known use restrictions can be recorded separately. **No state grants permission.**

The [pinned interpretation](https://github.com/andydrewie/world-standards-engine/blob/240cd51b70cf3981affcafab408d5216684d5550/cases/investigations/assurance-ethics-tw-evidence-fit/bundle.json) supplies the seven WSE research expressions. [The bridge](../wse/scope.py) scopes them to this request. It does not import Taiwanese legal eligibility, determine full standards conformity, establish actual emissions, authenticate signatures or replace professional judgment. [Proof and test boundaries](../ARCHITECTURE.md#scope-1-evidence-review).

## Verify and replay

From the checkout after setup, keep generated files outside the repository. These commands use public summaries and fictional data.

~~~sh
. .venv/bin/activate
work=$(mktemp -d)
python -m wse.scope example > "$work/public.json"
python -m wse.scope export "$work/public.json" --version 2 --format en
python -m wse.scope assertion adapters/scope_xbrl/example.json
python -m wse.scope extract --kind text cases/scope/line4.txt
python -m wse.scope reopen runs/scope/sample/training-2.json > "$work/reopened.json"
python -m wse.scope verify-source "$work/reopened.json" c1 runs/scope/sample/training.pdf
python -m wse.scope export "$work/reopened.json" --version 1 --format en | cmp - runs/scope/sample/training-1-en.txt
python -m wse.scope export "$work/reopened.json" --format zip > "$work/exchange.zip"
~~~

For a [structured draft](../research/scope/interface.md), run `python -m wse.scope assess draft.json` and add `--previous packet.json` to append a revision. [XBRL input contract](../adapters/scope_xbrl/README.md) · [Full regression](REPOSITORY_SETUP.md#processor-and-test-modes) · [Static deployment assembly](review-legacy.md#reproduce-the-static-checks).

## 本機審查

1. 安裝 Python 3.12、Bash 和 [Elan](https://lean-lang.org/install/)，在專案根目錄執行 `./scripts/review`，開啟[本機工作區](http://127.0.0.1:8765/?lang=zh-Hant)。首次執行可能需要下載套件。[線上範例](https://andydrewie.github.io/world-standards-engine/scope/?lang=zh-Hant)只能檢視預先評估的結果，請在本機工作區處理新案件。
2. 匯入[虛構聲明](../adapters/scope_xbrl/example.json)，核對 2025 年度東區第四產線的 342.500 公噸 CO₂e。填寫 Example Components Ltd、編製人、合理確信、財務部內部複核用途與 2026 年 4 月 1 日截止日。更改匯入的欄位前，須先解除連結或重新匯入。
3. 加入[練習文件](../runs/scope/sample/training.pdf)，註明版本 lab-1、檔名與第 1 頁。設定練習用取得日 4 月 1 日、可取得日 3 月 21 日，文件出具日為 3 月 20 日。沒有依據時請保留可取得日空白。掃描、加密或過大的文件可改用有權處理並標明出處的文字摘錄。
4. 逐欄核對十二項建議。練習中以模擬登記資料及產線清冊說明法人與母體對應。請勿只憑名稱相近就認定相同。更正須註明引文及理由，互相矛盾的解讀請分別保留。文件未說明信賴條款，請保留未決。
5. 比對後可見技術條件吻合，信賴權限仍待釐清。請委任負責人確認用途。匯出[摘要](../runs/scope/sample/training-1-zh-Hant.txt)、JSON 及經驗證的 WSE XBRL。模擬於 4 月 1 日撤回文件，註明原因並重新評估。查看[第二版摘要](../runs/scope/sample/training-2-zh-Hant.txt)及第一版紀錄。替換文件須另建候選文件並重新審閱。
6. 資料保留在相同瀏覽器與網址的 IndexedDB，未加密。確認儲存成功後再關閉。請另存 JSON 備份並保管原件。匯出內容可能含敏感文字，分享前應查核使用權。若重播失敗，先檢查服務與版本，再由可信備份還原。清除本機資料不會刪除下載的檔案。請勿公開本機伺服器。

研究政策按文件分別核對十一項條件，包括 ISO 14064-1:2018 盤查準則、ISO 14064-3:2019 查證程序及確信程度。技術吻合不代表允許發布、信賴、法規認可或完整符合標準。
