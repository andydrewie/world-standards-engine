# 市場書車能入圍嗎？

[試看繁體中文版](https://andydrewie.github.io/world-standards-engine/community/?lang=zh-Hant) · [English guide](#can-the-book-cart-make-the-shortlist) · [在本機重播](#replay)

**書車希望服務 40 戶，但市場同意借用廣場了嗎？** 這個虛構案例只有一筆新臺幣 12,000 元的補助。榕巷共讀基金希望讓社區家庭免費參加 2027 年 1 月 23 日的親子共讀活動。

依照[基金的模擬辦法](../cases/community/reading.json)，提案團隊要書面承諾免費參加，也要取得當天的場地使用同意書。工作人員或 AI 可以協助草擬提案。**1 月 8 日由評審委員決定入圍名單。只有董事會能決定補助哪一案，也可以從缺。**

- **親子故事屋**打算在活動中心陪 16 戶家庭讀繪本。上次活動的統計是 12 戶。免費承諾和場地同意書都已備齊。
- **市場書車**打算在廣場陪 40 戶家庭讀故事。這是本次目標。沒有上次的出席紀錄，不能當作零戶。團隊已承諾免費，場地回函則有變化。

| 切換日期 | 市場管理處的回覆 | 志工可以怎麼說 |
| --- | --- | --- |
| [1 月 4 日](https://andydrewie.github.io/world-standards-engine/community/?date=2027-01-04&lang=zh-Hant) | 尚無市場管理處的回覆紀錄。 | 「我先查一下信箱。如果還缺回函，再請管理處書面確認。」 |
| [1 月 5 日](https://andydrewie.github.io/world-standards-engine/community/?date=2027-01-05&lang=zh-Hant) | 管理處表示場地已有人借用，明確拒絕。這份提案不符合入圍條件。 | 「我先請管理處再查一次登記簿，再決定要不要另找場地。」 |
| [1 月 6 日](https://andydrewie.github.io/world-standards-engine/community/?date=2027-01-06&lang=zh-Hant) | 管理處更正重複登記，書面同意借用。兩案都符合兩項條件。 | 「我會保留兩封信，註明哪一封更正了先前的回覆。」 |

點開「查看書面紀錄」便能核對回函日期。委員還可以問家長，什麼時段最方便參加。WSE 不替提案排名，也不為人打分數。所有人數、文件與情節均為虛構，未收集任何家庭的個人資料。

## Can the book cart make the shortlist?

[Try the example](https://andydrewie.github.io/world-standards-engine/community/) · [Read the fictional policy and applications](../cases/community/reading.json)

The fictional Banyan Lane Reading Fund offers one NT$12,000 grant for a family reading event on 23 January 2027. Each team must promise free entry in writing and have written permission to use its venue that day. Staff or AI may help draft applications. Committee members decide the shortlist on 8 January. Only the board can fund a project. It may choose neither.

**Story hour** has both letters. Its team hopes to reach 16 families. A tally from one previous event shows 12 families. **Market book cart** aims for 40 and supplies no past attendance count. Both targets are plans. The tally and the targets carry no points.

1. **4 January** · No market reply is on file. A volunteer can check for a letter and follow up if needed.
2. On **5 January** the office refuses because the square is booked. The cart fails the venue condition at this site. Ask the office to check its calendar.
3. On **6 January** the office corrects a duplicate booking and grants permission. Open **Read the records** under the cart to see both replies. Both proposals meet the two conditions. The committee still has a choice.

A parent might ask, “I work on Saturdays. Can we arrive halfway through?” A sponsor might ask, “What would help families who usually miss out take part?” These are questions for people. No project is ranked, no person is scored and no award is made. All figures and letters are invented.

<a id="replay"></a>

## Replay locally · 在本機重播

After [setup](REPOSITORY_SETUP.md#run-a-reviewed-checkout), use the project environment at the repository root. The first command returns the two results in application order. The second builds a standalone reader. The [browser checks](../tests/atlas/test_community.py) require [Playwright and Chromium](REPOSITORY_SETUP.md#processor-and-test-modes).

完成安裝後，在專案根目錄執行下列指令，依序查看兩案的結果、產生單一網頁檔案、執行測試。日期可改為 2027-01-04 或 2027-01-06。

~~~sh
python -m wse.community --date 2027-01-05
python -c 'from wse.community_site import page; print(page())' > /tmp/reading-grant.html
python -m unittest tests.atlas.test_community -v
~~~

[The example](../wse/community.py) passes each application separately to the existing [source review](../wse/atlas.py) with a local copy of the fictional policy. The public [reader](../wse/community_site.py) accepts only the pinned example and checks its captions against the results. It requires no uploads or model calls. There is no additional decision API workflow or catalog entry.

The JSON field `catalogDate` carries the source review engine’s reference snapshot date, `2026-12-14`. The fictional grant policy is supplied only for this exercise. Read its edition, `2027-01-04 v1`, in `sources[0].edition`. The field `cutoff` gives the date through which the example considers records.

`catalogDate` 是原有審查工具採用的參考目錄日期（2026 年 12 月 14 日）。這份虛構補助辦法只供本例使用，未列入目錄。辦法版本請看 `sources[0].edition`（2027 年 1 月 4 日第 1 版），資料納入到哪一天則看 `cutoff`。

[Lean selects dated evidence](../engine/Wse/BoardEvidence.lean) and [checks each condition](../engine/Wse/Semantics.lean). Inspect `reading-grant.venue` in the cart’s `findings`. It changes from `unresolved` to `condition-unmet` to `satisfied`. A refusal supplies evidence of an unmet condition. The corrected reply replaces that refusal for the same project, site and event date. A conflict, withdrawal or wrong date leaves the answer open. The result includes the review date, source version, record references and executable digests.

人員仍須核對文件真偽、授權和活動安排。網頁只重播本例的兩項條件，不驗證授權，也不能撥款。People still verify the documents, authority and event arrangements. These checks establish no operational use, measured benefit or new proof.
