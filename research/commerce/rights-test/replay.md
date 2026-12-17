# Offline replay

Use Python 3.11 or later from this directory. The compressed archives contain fictional review material, with no credentials or production records. The first four checks need no application checkout.

~~~sh
python3 -B verify.py
python3 -B score.py --archive raw-first.jsonl.xz --check first.json
python3 -B witness.py --check
python3 -B cautions.py --check
~~~

Set ROOT to a local checkout of 154cd7677463eea1c1cc99bb82c512eceeb4480e with its standard `wse-commerce` kernel already built. The second command below launches 107 separate local CLI processes. It can take a minute or longer. To preserve the bytes of another run, supply a new private path with `--save /path/to/new.jsonl.xz`. Existing archives are never overwritten by that option. Later revisions can change wording while retaining the same scores.

~~~sh
python3 -B score.py --check controls.json
python3 -B score.py --root "$ROOT" --check first.json
~~~

## What was fixed when

| Artifact | SHA-256 of its named checksum file |
| --- | --- |
| design.sha256 | 8172e6277457b5984d90b90eda66b67c5fdd1d9085ec354fea7407e1481dc2bc |
| challenge.sha256 | 25bb17bd5997bbac61b38aba74b50d3497898fd1e0253f6eb43eb8b41d973564 |
| freeze.sha256 | c166a388a2181966d808742700fcfb57476a7dfca85ef61fec6a69d80edca2b3 |
| first.sha256 | 708f01b86e8616a44a83352d40026ec66dd6bd79d4d5d3ea63c290222566cffd |

The earlier protocol and dependencies are pinned at 7d4da26e55ec79480c87aed2de258262109b148d. I read only the frozen [service contract](../record/service.md), the older principal rules and required prior modules before the new lock. The owner supplied the interface and clarifications. The candidate was reported ready while I was constructing the inputs. I used a temporary archive of the **older revision** to create the permitted fictional principal example. The first import attempts lacked supporting schemas and adapters. Those were included from the same older revision and no service application was invoked. With local Git history, `git`, `tar` and a temporary directory, the optional `python3 -B recover.py --root "$ROOT" --tempdir /path/to/temporary-directory` verifies the base file against that older constructor. No network request is made.

I independently wrote manual answers in [prepare.py](prepare.py) and locked the cases and answers before running [register.py](register.py). The disagreement on E14 was recorded and the separate adjudication frozen, together with the scorer and register, before inspecting the candidate. The first run checked all seven [candidate file hashes](candidate.sha256) before and after execution. The owner received the four digest values above at the corresponding stages. The hashes identify material. They are no substitute for a signed timestamp or attestation of commercial facts.

## File structure and scope

- `principal.json.gz` is the exact earlier synthetic principal. The conventional worksheet accepts this limited family with stated changed professional opinions, role dispositions, dates, share, allocation period and ordering. It checks the baseline merchant and assignments, applies the stipulated earlier gates locally and never calls the prior or new product for an answer. It is no general validator for other principal inputs.
- `cases.jsonl.xz` and `key.jsonl.xz` contain original requests and manual answers. Decode each request string directly to UTF-8. Re-parsing before submission would lose the intentionally duplicated member. W rows form the joint disclosure grid. I rows cover visibility and equipment. P, E and T test lineage, interval contradictions and time. M and U test subject alignment and inherited decisions. V01 and X rows test the size boundary and malformed inputs.
- `raw-first.jsonl.xz` preserves return codes, the input SHA-256 and the **exact** stdout and stderr bytes encoded in Base64. The score compares routes, alignment, both topic states, matched calendars, witness field presence, hidden-input invariance, invalid handling and denied permissions. The worksheet's [CSV](register.csv) can be read without running the software. Preserve leading zeros by importing both mask columns as text. Unmatched mandates have blank masks. Day 1 is the first day of the individual mandate.
- [first.json](first.json) includes the original calendar disagreement as well as the pre-run adjudicated score. `--check` checks those decision criteria and issues. Use the frozen response archive to inspect exact first bytes. The subsequent [witness audit](witness.json) and [separate interpretation controls](cautions.json) received no weight in the original score. Their raw extra outputs are in `raw-cautions.jsonl.xz`.

## 繁體中文

在本目錄用 Python 3.11 以上版本即可離線核對。第一組四個指令直接重算保留的資料。若要重跑受測程式，請將 ROOT 設為已建置原有核心的固定版本目錄。107 次本機執行可能超過一分鐘。原始輸入與答案分開封存。首次輸出逐筆保留結束碼、輸入雜湊和兩個輸出串流的原始位元組。首次人工答案 E14 的錯誤、執行前更正與事後見證檢查都分開記錄。匯入 CSV 時請將兩個日期遮罩欄位指定為文字，保留開頭的零。
