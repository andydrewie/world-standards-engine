# Decision histories · 決策修訂歷程

**Keep the JSON packet and a trusted copy of its checksum.** In the [local decision editor](DECISION.md), **Save JSON** includes the revisions of the proposal that you assessed. **Open JSON** replays each one. A downloaded brief describes a particular assessment. It cannot restore the review history.

Start with the [six linked revisions](../runs/decision/offer-v2.json?raw=true). The fictional buyer offer changes in revisions 4 and 5 while the evidence stays the same. Removing revision 4 or reversing those quotes leaves the same final business finding. The new reader rejects either change even if the outer checksum has been recomputed.

**請保留 JSON 檔案，並將校驗碼另存於可信的位置。** 在[本機決策工作區](DECISION.md)選擇「儲存 JSON」，即可保存已審查的各次修訂。「開啟 JSON」會逐次重新評估。摘要只描述單次審查，無法還原完整歷程。範例的第 4、5 次修訂只調整報價。即使重新計算檔案校驗碼，新版仍能偵測到中間的修訂遭刪除或順序變動。

## Opening older files

The [original six-revision file](../runs/decision/offer.json?raw=true) retains its original checksum. The editor labels it **Legacy file**. Saving it without changes preserves the original record and its checksum. The first assessed change asks whether to create a linked copy. Declining keeps the original open. If you agree, save the copy separately. The copy records how many initial revisions came from the original, and retains that file's checksum. The reader checks that prefix on every replay. Confirm the sequence in the original independently.

舊檔案會標示「舊版檔案」。未修改即儲存會保留原有紀錄及校驗碼。第一次修改並重新審查時，工作區會詢問是否建立串連副本。若同意，請另存新檔。副本會保留舊檔的修訂筆數及校驗碼，重播時會比對原有紀錄。請另行確認舊檔原始順序。檔案未經簽署，無法驗證作者身分或排除整份檔案遭替換。

## What replay establishes

The [Python reader](../wse/decision.py) reports `historyIntegrity` in the decision CLI and in the headless audit record. The [browser serializer](../apps/scope/ui/decision.js) and [fixture writer](../research/decision/offer.py) use the same format. This applies to the buyer, equipment, design and trial-date profiles.

| Mode | Meaning |
| --- | --- |
| `linked` | Each revision links to the prior revision. The last link matches the declared head. |
| `legacy-unlinked` | Individual drafts, cumulative evidence and checksum replay. No predecessor links exist. |
| `linked-from-legacy` | Links cover a copy of an older sequence followed by any new revisions. `legacyCount` identifies the older portion. |

The packet version is `decision-history/2`. The assessment policy remains `decision/1.0`. Each native assessment digest still covers the draft, selected policy and substantive result. The first previous link is null. Each revision hashes the canonical JSON array `[version, policy, example, legacy, previous, digest]` with SHA-256. The last revision hash is the packet's `head`. A separate checksum covers the entire packet apart from the checksum field. The history links and checks are implemented in Python and browser code. Existing Lean evaluation and proof boundaries are unchanged.

All files are unsigned. Someone who can rewrite all links and checksums can replace the sequence. A shorter valid prefix could also be presented as the complete file with a new head and checksum. Compare with the separately trusted original to detect that substitution. The checks cannot prove that all proposals were entered, establish identity or grant approval.

## Reproduce the correction

The [native reproduction](../research/decision/history-before.json) records both cases before the correction at [7be10d0](https://github.com/andydrewie/world-standards-engine/tree/7be10d02f908637b0ff36fcb06247900c2b01a45). The [regression suite](../tests/scope/test_decision_history.py) repeats them against both versions, including a repaired predecessor pointer and a stale head. All six [assessment identities](../runs/decision/offer-results.json) are preserved.

From a [configured checkout](REPOSITORY_SETUP.md), run the following.

~~~sh
python -m wse.decision runs/decision/offer-v2.json
python -m wse.decision runs/decision/offer.json
python -m research.decision.offer --check
python -m unittest tests.scope.test_decision_history
python -m tests.scope.buyer_ui
python -m tests.scope.decision_ui
~~~
