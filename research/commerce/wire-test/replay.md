# Reproduce the lender clock exercise

Use the Python standard library, preferably version 3.11 or later, from this directory. Set ROOT to a checkout containing the timed review. The first command below needs no application checkout. The second also checks the three receipt sizes against the corrected application. The third runs the full 111-file comparison and allows reporting bytes to change. A full run launches 111 local CLI processes and can take a minute or more.

~~~sh
python3 -B verify.py
python3 -B verify.py --root "$ROOT"
python3 -B grade.py --root "$ROOT" --graded --check first.json
~~~

For a separate score omit both `--graded` and `--check first.json` and redirect stdout to a new private file. Retain the original. An exact replay also compares the return code and SHA-256 of each stdout and stderr stream. To replay exactly set OLD and FIXED to clean checkouts of the two recorded revisions.

~~~sh
python3 -B grade.py --root "$OLD" --check first.json
python3 -B grade.py --root "$FIXED" --check fixed.json
python3 -B grade.py --check worksheet.json
python3 -B lag.py --check
~~~

The first application modules were verified before and after the blind run against 0454cf0763b2294189730740f8599fe3b13dfb4e. See [candidate pins](candidate.sha256). The live CLI dispatcher had already added a separate public-inspection path. Its wire entry point was unchanged. [Dispatcher digests](dispatch.sha256) document that difference. The correction at ecb1a013b43a012d2073f28f0c9876dcc1fc8fc7 raised the combined receipt ceiling. The corrected output embeds a different implementation digest on every valid file. The 97 changed output byte streams left all graded answers unchanged. The first 14 malformed rejection streams were unchanged. The corrected result also passed a second exact run.

## Precommitment and data

| Frozen stage | SHA-256 of the named checksum file |
| --- | --- |
| design.sha256 | 45ff0517698e369ed7d278e038d980785d22832016cf119f8996e9d4655967e7 |
| challenge.sha256 | 54b1369ba87890328ce2272f8c3938331006cf63bb8940f0dcc681d865eee3a8 |
| freeze.sha256 | 86466cb51c1a62a6011d9e05ab1aca4277d9c5c488bade13cf2233a82a25b06a |
| first.sha256 | 824e629f5763d250b2276d6deec7a27455242e7e504846fdbb865006f0afa842 |

I read [clocks](../record/clocks.md) at f66e3625e0b34616c3eecc33a8190c6016259551 and received an interface clarification. The raw files and manual key preceded any worksheet evaluation. The candidate was reported ready while the schedule was being built. I froze the conventional register and grader before first inspecting or running the implementation. The hashes above were shared with the owner. They identify the material without proving external time or commercial authenticity.

- [prepare.py](prepare.py) builds [cases](cases.jsonl) and [key](key.jsonl) independently of both procedures. The decoded request string gives the exact input bytes after UTF-8 encoding. Duplicate keys in malformed raw JSON are preserved.
- [prior.py](prior.py) is the untouched earlier independent worksheet. [schedule.py](schedule.py) filters authorized observations, uses an enumerated six-day calendar and derives the independent remaining commitment. Only on-time facts enter either limit. [register.csv](register.csv) gives one line per observation or malformed input. Monetary fields use whole USD cents. Blank amounts are unresolved or inapplicable. `minutesToDeadline` is signed time relative to 1 p.m.
- IDs starting E or B are the ten histories at five observation times. F rows are additional policy controls. X rows are structurally invalid. In [grade.py](grade.py) response pairs with identical visible inputs are compared after parsing and canonical JSON serialization. This is a bounded privacy test. It excludes inference through timing, external lookup and other side channels. A separate hash records the output bytes.
- [edge.py](edge.py) and [lag.py](lag.py) are post hoc tests. The former is excluded from the locked score and retains two first failures. The latter is an elapsed-time sensitivity. It never passes the retrospective wire into the earlier review as a known fact.
- [passages.py](passages.py) verifies the original HTML or the exact retained normalized text. The normalized file used here matched the pre-existing SHA-256 of DN-CW40, CoreWeave 8-K Exhibit 10.1, accession 0001769628-26-000129. Passage offsets are zero-based Unicode characters with the stop excluded. The source ledger records both document digests. No primary document, account, instructions for delivery to a real person or authentication material is distributed.

~~~sh
python3 -B passages.py --source /path/to/local-exhibit --check
~~~

## 繁體中文

在本目錄使用 Python 標準函式庫即可重算。第一個指令只驗證保留的結果、獨立覆核表及事後時間界線。提供 ROOT 後可另測更正版的收件筆數。完整題組每次啟動 111 個本機命令。使用 `--graded` 時只容許原始輸出位元組改變，仍比較全部已評分結果。OLD 與 FIXED 分別代表上列兩個固定版本。另測的收件上限失敗及更正均保留，沒有改寫最初分數。實際匯款時間只用於事後核對，當時尚未獲報便不能列為已知。
