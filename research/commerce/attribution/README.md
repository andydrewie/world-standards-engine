# When the operator signs as the reviewer

[繁體中文摘要](#同一份聲明能否同時不算佐證又值得暫停) · [Original test](../rights-test/README.md) · [Exact difference](compare.py) · [Isolated variants](isolations.json) · [New score](current.json)

**One extra hold. The current edition misses a positive control.** The original [rights and service key](../rights-test/protocol.md) treats two improperly attributed objections in E08 as ineligible. Complete favorable evidence from both parties remains. The original program and worksheet referred the file. On the first integrated rerun after the [role correction](../continuation-test/README.md), the program held the same file. The old key and register stay unchanged.

| Earlier test under its preserved interpretation | First candidate | Current edition |
| --- | ---: | ---: |
| Matches after the original calendar adjudication | 88/88 | 87/88 |
| Holds detected | 23/23 | 23/23 |
| Eligible referrals | 21/21 | 20/21 |
| Unneeded holds under that key | 0/65 | 1/65 |
| Inquiries and retrospective cases correct | 44/44 | 44/44 |
| Invalid files refused | 19/19 | 19/19 |

## Two records with different problems

* `ev5` is a rights exception issued under the known operator's ID with the reviewer role. It counts as a **question for the responsible office** sufficient to pause. It provides no independent corroboration and establishes no fact of breach. The matching interval has positive support from both desks. The conflict itself needs resolution. If the identity token was merely forged or mistyped, the extra hold is costly.
* `ev6` is a service exception from a different issuer claiming to be the operator. That issuer has no established authority for that role. The row appears as `unconfirmed-issuer`. Without `ev5` the file is referred. This rule could let a legitimate but misregistered warning through. Escalate credible incident reports through the institution's independent reporting channel. A reviewer needs authenticated issuer and role history.

Removing both leaves the positives. Correcting either role or issuer separately makes that exception admissible. Only the active registered operator can generate the special disputed-role flag. A report made on the last covered day fails the existing closed-interval rule. If on-call teams need immediate warnings, that requires a separate, time-specific event policy. The exercise does not prove those records false.

**Why preserve the new behavior?** A party cannot corroborate itself. That does not justify ignoring its own adverse statement. An independent [later challenge](../continuation-test/README.md) isolated the same identity error even for an internally consistent report. This judgment favors protecting a potential stop at the cost of one extra internal pause. No measured harm, real incidence or regulatory requirement follows. Do not resolve incompatible rubrics by giving privileged treatment to a test identifier.

The second [raw transcript](raw-fc8d7ce.xz) came from a clean checkout at `fc8d7cea66f4771d96aa4ee06e9957aea0034cdd`. It changes no old score, response or case. From the root the first command requires all graded observations except this exact difference to match their original values. It also compares every new raw reply with the retained second transcript. The second command has the same checks and fails the original positive criterion with exit code one.

~~~sh
python -B research/commerce/attribution/compare.py --live
python -B research/commerce/attribution/compare.py --live --require-pass
~~~

## 同一份聲明能否同時不算佐證又值得暫停？

舊版 E08 有兩份異議的身分和角色不符。原評分把兩份都排除，其他證據足夠，應交人工審議。現行版本認為，若由已知營運方以覆核人名義提出異議，不宜逕自略過。該紀錄無法當獨立佐證，卻足以暫停並釐清出具者身分。另一人自稱營運方的異議仍不計入；這種做法也可能錯過登記有誤的真實警告。

依原評分標準，88 份有效輸入從全數吻合降為 87 份，應暫停的 23 件均已攔下，合格正例從 21 件全數送審降為 20 件。新增的暫停保留為未達標。機構仍需確認身分、角色、緊急通報管道及成本。沒有資料能證明這個判斷取捨在實務中一定更好。
