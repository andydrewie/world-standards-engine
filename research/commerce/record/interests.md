# Who checked the checker's interest?

**Private post-test correction · 17 December 2026 · [Independent study](../rights-test/README.md) · [原試驗](../rights-test/zh-Hant.md)**

A complete calendar solved the first test. It did not establish independence. An observer then used two conventional controls outside the scoring set. The customer itself and a declared group member affirmed both promises. The first test treated their favorable attestations as corroboration because the issuers differed from the operator and named distinct sources. Both passed to a human as if the evidence were complete.

[Revision 1.1](service.md) keeps the input shape, takes a more conservative view of the second witness and adds a request for the missing period. A named participant, group member or declared participant source can trigger another inquiry. An otherwise admissible adverse statement still counts. An unauthenticated statement, an unreported grant, a disguised common origin or a conflict absent from the file remains a separate problem. A direct match is grounds for a question, never proof of control or wrongdoing. An external assurance provider could be retained by a party and still be qualified. Independent professional review of scope and conflicts is essential.

| Separately retained control | Original review | Current review |
| --- | --- | --- |
| Independent reviewers on both topics | Human review | Human review |
| Identical file, unreported idle grant stipulated outside the file | Human review | Human review |
| Visible rights objection | Hold | Hold |
| Customer as reviewer | Human review | Seek evidence |
| Sole shareholder as reviewer | Human review | Seek evidence |
| Knowledge acquired after the action date | Reassess | Reassess |

[First control results](../rights-test/cautions.json) · [Current results](interests.json) · [Current live tests](../../../tests/commerce/test_service.py). A current report concerning the earlier period can be reconstructed after the deadline. Its existence then cannot be used as evidence of timely knowledge. Human review is a route to a person with no approval or execution permission attached.

**Correction to the archived study.** The two descriptions on line 48 of the archived English and Chinese accounts refer to the issuer `owner` as an equipment owner. The supplied I01 record puts `owner` in the controller role with 10,000 basis points of `customer`. The equipment title and proposal both name `maker`. No statement about title to the earlier pool follows. We preserved the locked reports and corrected the interpretation in the current paper. Both reviewer IDs are parties, so these two controls alone do not isolate affiliation. [Check the actual roles](editorial.py).

## Recheck

Use an empty destination. The first command verifies the preserved bytes. The second invokes the current branch separately on the original files through the terminal. The last comparison includes the unexpected pass under a hidden grant and the two corrected conflicts.

```bash
d=$(mktemp -d)
python -B research/commerce/rights-test/verify.py
python -B research/commerce/rights-test/score.py --root . --check research/commerce/rights-test/first.json --save "$d/review.xz"
python -B research/commerce/rights-test/cautions.py --root . --save "$d/recheck.xz" > "$d/current.json"
cmp research/commerce/record/interests.json "$d/current.json"
python -B -m unittest tests.commerce.test_service
```

All 88 route decisions and 19 malformed-file rejections remain unchanged. The separate controls were known before the fix. They are regression checks. A future blinded test should include indirect interests, professional duties, authorization to disclose, appeals, source substitution and adverse facts that become invisible between reviews.

## 繁體中文摘要

兩份來源不同的文件，仍可能由有利害關係的人出具。舊版允許客戶或其唯一股東自行佐證。原報告兩個語言版本第 48 行誤稱該股東為設備所有人。I01 的識別碼 `owner` 代表持有客戶全部股權的控制者，`maker` 才是訂單所列的設備所有人。既有容量的產權仍未知。原始檔封存供比對。修訂後，兩案都要求其他來源。已有效提出的反面紀錄仍須處理。88 件原始案件的分流和 19 件格式不合的退件結果均未改變。

若雙方都漏掉曾經授予卻未使用的權利，檔案可能看似齊全。新舊兩版和試算表都無法單靠已知資料區分。簽署前應由具資格的人員確認來源完整性、利益衝突與異議管道。修正前已知道這兩個反例，後測只能確認修正有沒有生效。
