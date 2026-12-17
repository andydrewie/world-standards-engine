# Replay the minimum supplement

Python 3.11+ standard library. Run these commands from the directory containing this note. Use separate checkouts for earlier and later revisions. No script writes in either checkout. Redirect a new score to its own private file if retention is needed.

## Before grading

`design.sha256` binds the [protocol](protocol.md) and original sources at e0e32ab061c65e3a58e6b069b93deb09293478a9. `challenge.sha256` binds that design, the manually labelled [generator](prepare.py), [raw requests](cases.jsonl) and [key](key.jsonl). A request is the exact UTF-8 encoding of the decoded `request` string. This preserves the deliberately repeated JSON member. `freeze.sha256` adds the [worksheet](worksheet.py), [register](register.csv), first worksheet comparison, [scoring harness](score.py) and [preflight error](preflight/README.md). The fourth-column unpack fix preceded the first inspection of the candidate. No case or label was changed. An ancillary search for an earlier api.py path failed. The prior CLI was identified through its `__main__` entry point.

| Stage | SHA-256 of the named checksum file |
| --- | --- |
| design.sha256 | e5980dc8f75d2d7971145208317d32d3b99390a9fbb2ea8994e4cebc9e446f4a |
| challenge.sha256 | b6ceb805b15b20c3e5a076f06a022e8a0997f6f26d89870c4e8133bf7d47cb8d |
| freeze.sha256 | 55cf0e8fb379d27ab68689d05cc462648393bd4abc52bef37eeb6f5a57c5e20d |
| first.sha256 | a84e3f437a2b52eefd014e87008d11384b54399fa83e6f7e47d1fdb078ba704d |

These digests record what was shared with the owner. They do not authenticate an officer or supply an external time stamp.

~~~sh
python3 -B score.py --controls-only --check control.json
python3 -B compare.py --later first.json
python3 -B remedies.py --check
~~~

## First frozen revision

Set OLD to a checkout of 128b0d874db724353189816b0f454303979092fb. The earlier five source pins and the five candidate source pins were matched before scoring. The scorer invokes the prior and expanded CLI using standard input. It checks the authorized outputs on 61 complete files and the expanded CLI's rejection of 22 malformed files. A full run starts 144 subprocesses and can take a minute or more. The result preserves status and both output digests per file, decisions, differences and every scored issue. The original exact replay passed. Online publication, credentials and permission to transact are outside scope.

~~~sh
python3 -B score.py --root "$OLD" --check first.json
python3 -B diagnostics.py --root "$OLD" --check posthoc.json
python3 -B remedies.py --root "$OLD" --check
~~~

The manual key was prepared without inspecting the candidate. The owner reported the candidate frozen while the independent grader was being written. The first candidate inspection and execution came after the complete lock. The narrower procedure lacks the supplemental fields. Its score against the expanded policy appears separately in `priorSupplementDifferences`. The check of its embedded output against its standalone version is a preservation check only. It supplies no expected loan decision.

## Later revisions

Set NEW to the later checkout. To compare without retaining a new result use the first command. For a preserved later run use the next two commands in a private working directory with no pre-existing later.json.

~~~sh
python3 -B compare.py --root "$NEW"
python3 -B score.py --root "$NEW" > later.json
python3 -B compare.py --later later.json
~~~

The comparison prints source drift and counts changed file responses. It compares graded outcomes and issue lists while permitting changes to raw reporting bytes. It cannot assess new policy fields or prove that a changed explanation is adequate. Keep the original exact comparison distinct. The optional extra timing and remedy controls are post hoc. Their results carry no weight in the first score.

## Public document

The [locator ledger](passages.json) records 18 slices in the normalized text of DN-CW40. Indexing uses zero-based Unicode character offsets with an exclusive stop. The issuer, filing date and original SHA-256 come from the existing public source register under research/commerce/nv-downstream. I used a previously obtained normalized copy and verified its SHA-256 before inspecting the clauses. The optional command below accepts that normalized text or the exact public exhibit HTML. It makes no network call and stores no exhibit.

~~~sh
python3 -B passages.py --source /path/to/local-exhibit --check
~~~

## 繁體中文

在本說明所在目錄使用 Python 3.11 以上版本。四個雜湊分別固定設計、題目與答案、完整測試程序、首次評分。重算原版請將 OLD 指向上述固定版本。新版請將 NEW 指向另一份工作目錄。核對程式保留首次分數，可另比對欄位結果和異動的輸出筆數。這無法驗證後加的說明是否充分。兩份事後診斷及公開條文核對均與首次評分分開。全部程式皆可離線執行。
