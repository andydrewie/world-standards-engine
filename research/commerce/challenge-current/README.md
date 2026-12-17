# What changed when the same merchant file was reviewed again?

**Two eligible financing requests went back for evidence.** Under the unchanged [earlier criteria](../challenge/README.md), both should have reached a human reviewer. No mandatory hold was missed. The two failures remain in the [failure ledger](failures.json) and the [complete score](score.json). A separate [supplemental filing experiment](diagnostic/README.md) tests the proposed explanation.

This replay was conducted on 17 December 2026 by a second machine reviewer who knew the implementation and could see the earlier results. The records and the mandate are fictional. Referral conveys no operating authority. This is an independent repetition within the project, with no claim of blinding, external practitioner approval or observed business benefit.

| Fixed set | Exact matches | Required holds delivered | Eligible referrals delivered | Unwarranted referrals | Identical repeats |
| --- | ---: | ---: | ---: | ---: | ---: |
| Evidence and malformed requests | 60/60 | 13/13 | 16/16 | 0/44 | 60/60 |
| Funding variations | 20/20 | 9/9 | 7/7 | 0/13 | 20/20 |
| Later probes | **10/12** | 5/5 | **2/4** | 0/8 | 12/12 |
| Access contrasts | 20/20 | 4/4 | 8/8 | 0/12 | 20/20 |

The four denominators answer different questions. The 112 positions contain **109 distinct canonical requests**. A01 repeats as M03. E16 and A16 repeat as their respective private-value-zero, separate-source controls. The repetitions test determinism. They supply no additional business observations. No cases were dropped or relabeled.

## Two false alarms under the original key

* **W03** requests USD 35,000 on USD 50,000 of invoice collateral with a documented zero haircut and USD 15,000 of senior claims. Exactly USD 35,000 remains before documentary eligibility.
* **W06** has USD 42,500 remaining after the 15% haircut. A filing dated effective 13 December was first recorded on 16 December. It cannot supply a current claim in the 15 December review. The preserved file still includes that later row.

Both originally called for `human-review`. Both now return `seek-evidence`. The exposure record lacks the buyer, invoice and contract in its scoped review. The priority record lacks governing law. The assignment record lacks the buyer, contract and governing law. The two affected buyer references also lack the corresponding entity fingerprint. Each of the three topics loses the supporting pair for the proposed scope. The conditional security finding then stays open. The ledger records all six excluded observations and their reasons for each request.

These differences are consistent with narrower acceptance of earlier statements. Both are failures under the agreed criteria. Whether that additional review is justified in a real transaction requires independent judgment on the legal and economic facts. A false alarm in this test is a missed referral, without a finding of an unlawful refusal or a quantified loss.

## What was compared

The earlier [lock](../challenge/lock.json), [graded observations](../challenge/observations.tsv) and [financing key](../challenge/funding-reference.csv) supply the original judgments. The [original graders](../challenge/assess.py), [probe checks](../challenge/measure.py) and [paired access checks](../challenge/access.py) are reused unchanged. [score.py](score.py) checks the original order, requests and labels, supplies the archived requests to those graders and separately compares each prior decision.

* The primary comparison checks the exact instruction, designated link states, permissions, rejected inputs and repeated results. All six malformed inputs were rejected. The 54 valid records account for 738 assigned link states, including 699 supported states. E25 and E26 both retained the stipulated earlier view. The worksheet also matched all 60.
* Funding compares the reserve, gross limit, recovery test, gross cents and cash after stress for each request. All 100 individual field comparisons matched, as did the handoffs. A one-cent error remains a failure even when the instruction happens to agree.
* The twelve probes use their stored instructions and named issues, including the unavailable loss estimate in W12. Access compares the instruction and named link state across five conditions, two topics and both values of the restricted assertion. Within each pair the hidden value left both outcomes unchanged. These later diagnostics were selected after the first comparison.
* The original receipt checks cover returned primary and financing decisions, including visible references, work list, dates, digest and denied permissions. The probes and access sets retain their own checks. Every returned decision denied approval, authorization, execution and publication.

[Changes by request](changes.json) compare the earlier second build with this captured build. A changed input basis is distinct from a changed finding or route. Of the 1,800 primary checks, all 1,800 basis digests changed and 62 states changed. The affected states were outside the designated evidence key. None changed the primary handoff. There were 145 follow-up rows across 54 valid primary requests, including 128 open or blocking findings. Of those, 39 came from the original evidence judgments and 89 were additional findings whose merits remain outside that key. The eight access route changes correct the historical second build's eight access disagreements. The two probe route changes introduce the two failures above.

## Archived inputs and build

The earlier comparison command reconstructs the twelve probes from the installed example builder. At this revision the first comparison stopped at W01 because the reconstructed request hash differed. This is an input identity failure before grading. No newly issued case was substituted here.

1. The [second probe archive](../challenge/probes-second.json.xz) contains each actual request. The [second observations](../challenge/second.json.xz) and [second access archive](../challenge/access-second.json.xz) retain request digests. To recover the latter sets once, [frozen.py](frozen.py) read the two committed historical templates at `599a2b72ca19f4cbea94b63699cf14c012a43a86` through Git with the original materializers. The access archive has no checkout field value. Its source stamp matches the second build. An initial check requiring that field to contain the commit was corrected to use the common stamp and exact input hashes.
2. Every recovered byte sequence must match the corresponding historical SHA-256 before inclusion. The [catalog](catalog.json) lists the set, line, byte count and digest. [requests.jsonl.xz](requests.jsonl.xz) holds one unwrapped canonical request per line. Canonical encoding is the original sorted compact UTF-8 JSON. Line delimiters are LF and excluded from individual request digests. The uncompressed file hashes to `5905ef55101477637f04b01437d462fc55a639c8d0b3b1e56ca95d6517660180`. Exactness here means the bytes hashed in the original study. There is no separate claim about prior transport or whitespace.
3. Replay reads these lines directly. The original scores and key inputs are protected by [source-lock.json](source-lock.json). The combined second-study lock and the original access lock independently check requests with their judgments. The routine check requires no live example, Git history, candidate installation or network. The optional Git check re-derives every line and verifies both historical source manifests.
4. A source check refused the first attempted capture after concurrent changes to the working tree. The saved [observations](observations.json.xz) were then captured from a fresh, temporary extraction of `cfd293ad4f594cc351f65ac3bc6d577fbacf0fda` using the local Lean executable. That source revision contains the merchant engine under test. The separate linked facility evaluator is outside its implementation manifest. The interval was 13:07:29–13:07:42 UTC under CPython 3.12.14. Each result is stored with the repeat digest. The recorder would also preserve a differing second response.
5. The recorded implementation manifest hashes to `bdffb9d15e8e31a316e7a43bf3017fa15905ed3e06c60d69bf2209ce5a1d51d7`. The executable hashes to `e422abf63658d1db3dc19980d8ea2ba53e782b6e40375b15e0cf26018b01e321`. A further isolated run reproduced every response. A later live implementation `e6caf933f471a9487af80bb198a64077d12eca87df214a66a1d705103bf06c4f` changed 106 response digests with zero changes to routes, check states, scopes or bases. The live option reports fresh comparisons without fixing that later hash as a requirement.

The [artifact manifest](SHA256SUMS) records package hashes. The archives establish correspondence to retained bytes. They do not authenticate any issuer, establish an external timestamp or prove that a binary implements its source.

## Reproduce

From the repository root, regrade the retained requests using only Python 3.12 and its standard library. The first command returns success if the evidence, grades and failure ledger reproduce exactly. The second checks substitutions, changed labels, omitted or duplicate cases, a wrong cash amount with valid receipt hashes and a divergent repeat.

```sh
python3 -B research/commerce/challenge-current/verify.py --check
python3 -B -m unittest discover -s research/commerce/challenge-current -p test_replay.py -v
```

The following strict check intentionally exits **1** because W03 and W06 missed their original referral labels.

```sh
python3 -B research/commerce/challenge-current/verify.py --check --require-pass
```

With the project dependencies and the built `wse-commerce` executable, compare the local evaluator against every preserved request twice. This works from a portable checkout without Git. It checks the same labeled outcomes and reports additional changes separately. A change in either direction to a scored result calls for review.

```sh
python3 -B research/commerce/challenge-current/verify.py --live
```

With full local Git history, independently verify the historical blobs. The second command additionally needs a built local kernel and `TMPDIR` set to an existing writable scratch directory. It checks every original response against a new isolated run.

```sh
python3 -B research/commerce/challenge-current/verify.py --check --git
python3 -B research/commerce/challenge-current/verify.py --historical "$TMPDIR"
```

### 繁體中文摘要

以原先保存的請求及評分標準重測，主要證據組 60/60、融資組 20/20、存取權限組 20/20。額外診斷組 10/12，兩筆原可交由人員覆核的應收帳款融資案 W03、W06 改為要求補件。所有原本必須攔下的案件均已攔下。這兩項失敗保留在原始評分中。另行補件的測試只說明結果如何改變，不代表實際債權成立、付款獲准或已避免損失。
