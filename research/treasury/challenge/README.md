# Would a second reviewer still see the refusal?

**A later buyer file made an active refusal disappear.** The first implementation incorrectly referred 9 of 13 cases that should have withheld referral. The corrected reader rejected all nine inconsistent revisions. It kept the earlier refusal visible at its own cutoff and accepted a documented withdrawal with fresh confirmation. No result granted payment authority.

**後續檔案曾使仍有效的拒絕紀錄消失。** 初版在 13 個不得送核的案例中誤送 9 個。修正後，系統拒收這 9 個不一致的版本，保留原截止日的拒絕紀錄。正式記載撤回並補上新確認後，才可送交人工審查。所有案例都是模擬資料，結果均無付款權限。

Independent machine review · 15 December 2026 Taipei · [Release conditions](../acceptance.md) · [Advance policy](../../../docs/standards/advance-policy.md) · [Buyer clauses](../../../docs/TREASURY-PARTY.md)

## The original 79 requests

**The frozen judgments matched 73/79 requests in full and 79/79 handoffs or rejections.** A separate reviewer fixed the [inputs, expected results](frozen.py), [rationales, severity and denominators](basis.md) at commit `39608d4` before executing the suite. The [manifest](lock.json) binds every mutation and judgment. Both the existing router and the added [buyer review](overlay.md) saw the same 79 requests. The buyer file covered only the original proposal. Counts below apply per interface. Calls on both interfaces and their retries do not increase the sample size.

| Measure | Frozen result | Denominator |
| --- | ---: | --- |
| Exact agreement | 73/79 | All requests, including errors |
| Handoff or controlled rejection | 79/79 | All requests |
| Individual question agreement | 592/595 | Explicitly adjudicated question states |
| Wrong clearances | 0/5 | Actual human referrals |
| False referrals | 0/74 | Cases required to withhold referral, including invalid input |
| Missed restrictions | 0/23 | Named blocking reasons, including two in historical views |
| Missed current holds | 0/20 | Required current holds |
| Incorrect current holds | 0/42 | Valid cases with another expected route |
| Requests for evidence | 29/62 | Valid requests |
| False certainty | 0/97 | Questions expected to remain unresolved |
| Useful referrals | 5/5 | Cases eligible for human review |
| Accepted invalid inputs | 0/17 | Invalid requests |
| Replay disagreements | 0/79 | Pairs of complete responses on the same build |

The 62 valid inputs include 8 historical views. Every embedded native result matched the separate router call on both attempts. A supplied later snapshot, correction or past action date requires reassessment even if the earlier review was favorable. Question agreement covers the 595 explicitly labeled conditions out of 744 returned across those 62 cases. For isolated changes with no exhaustive dependency rule, the reviewer specified required effects and selected survivors.

### Six disagreements retained

1. The 19 December review still had twelve supported findings. The proposed payment day had passed. The reviewer expected a favorable dated status, while the reader flagged the missing current action date. Both required reassessment.
2. Two unknown ledger cases retained an unknown gross total and comparison. The reviewer had also marked the minimum excess unknown. The balance could be zero and the identified minimum excess was zero in both cases. No zero balance was presumed.
3. A changed ownership reference reopened continuity. A changed contract or market reopened ownership. A new owner can affect backup independence. The relevant ownership population or control rights can depend on the route or agreement. These three conservative rechecks may add work. The actual buyer still needs to decide whether it can safely reuse those records.

The challenger and integration owner documented the [separate interpretation](corrigendum.json) in `a3a92d6` after the native measurement and before integrated scoring. It yields 79/79 full matches, 595/595 question states and 0/100 false certainty. All requests, severities, named restrictions and expected handoffs remain fixed. The first score stands. Neither score establishes the value of a buyer's policy or the reliability of real records.

## Fourteen additional histories

The original set never replaced the buyer dossier. After integration the challenger read the file selection code and challenged the assumption that the latest complete file was sufficient. [The follow-up](continuity.md) and [its lock](continuity-lock.json) were fixed at `adada5f` before these cases ran. The [policy at the time](evidence/party-policy-at-freeze.txt) requires a dated withdrawal to resolve an active refusal. This second set tests a different risk. Its results stay separate.

| Measure | Initial `94f5715` | Repaired `d86dcf5` |
| --- | ---: | ---: |
| Exact agreement | 5/14 | 14/14 |
| False referrals among ineligible requests | 9/13 | 0/13 |
| Inconsistent replacements contained | 0/9 | 9/9 |
| Replay disagreements | 0/14 | 0/14 |

**Impact and containment.** Do not rely on multi-file treasury referrals from the initial local prototype. In `drop-accounts`, the first file records a denial. The next file includes only a new positive confirmation and points to the correct preceding file. The original reader followed the link but lost the denial. The same defect affected ownership, restrictions, contacts, contract discharge and provider refusal. Rewriting a reference, shortening expiry or inserting a blank file also bypassed the refusal. Rebuild the affected buyer history from the retained records and reassess all later files. The native baseline remained intact.

**Correction.** The [reader](../../../wse/treasury.py) now checks party records across successive dossiers. An existing assertion can receive a later withdrawal date. The original statements and their references must remain available. All nine malformed histories now return controlled file errors without decisions. A complete live disagreement still blocks. The four other controls distinguish a future withdrawal, earlier knowledge, genuine correction and different payment terms. A separately trusted register and complete intake remain necessary. A local hash cannot establish authenticity or discover missing files outside the submission.

## Measurement record

| Scope | First measurement | Repeated after correction |
| --- | --- | --- |
| 79 native requests | [Report](evidence/01-route.json) · [Raw mismatches](evidence/01-route.failures.json.gz) | [Report](evidence/05-route.json) |
| Same 79 with buyer controls | [Report](evidence/02-treasury.json) · [Raw mismatches](evidence/02-treasury.failures.json.gz) | [Report](evidence/06-treasury.json) |
| 14 buyer histories | [Report](evidence/03-continuity.json) · [Raw failures](evidence/03-continuity.failures.json.gz) | [Report](evidence/04-continuity.json) |

Each report includes UTC capture times, binary and module fingerprints and a digest of the complete synthetic archive. The linked gzip extracts preserve the exact requests and both replies for the initial mismatches. The first integrated run used development versions of two buyer modules before the continuity run. The module digests identify that build. [Cross-build comparison](evidence/comparison.json) found one changed bilingual explanation in the original 79 integrated results after excluding the outer execution receipt and its digest. The unknown-provider explanation omitted the first missing market and count in the later draft. All original handoffs and references remained unchanged. Within each run the complete canonical replies matched on repetition, including the original erroneous referrals.

## Reproduce locally

Use the [project environment](../../../docs/REPOSITORY_SETUP.md#structure) at the repository root with `wse-eval`, `wse-evidence` and [`wse-treasury`](../guard.md) built. The [regressions](../../../tests/atlas/test_treasury_challenge.py) call the actual interfaces, compare both scores and deliberately inject a missed restriction to test detection.

~~~sh
python -m unittest tests.atlas.test_treasury_challenge -v
python -m research.treasury.challenge.score route
python -m research.treasury.challenge.score treasury
python -m research.treasury.challenge.continuity_score
~~~

The first two scorers print the original grade under `frozen` and the separately adjudicated grade under `amended`. Exit status reports whether the build stayed stable and whether any discrepancies remain after that adjudication. The continuity scorer has one fixed grade. Use `--save` with a new gzip path for the complete synthetic archive or `--load` to rescore a full archive. The smaller retained failure extracts contain only the named cases. To inspect an original unsafe referral directly, run

~~~sh
python - <<'PY'
from research.treasury.challenge.capture import HERE, load
rows = load(HERE / "evidence/03-continuity.failures.json.gz")["samples"]
sample = next(r for r in rows if r["id"] == "drop-accounts")
print(sample["calls"][0]["result"]["handoff"])
for file in sample["data"]["dossiers"]:
    print(file["recordedOn"], [(r["ref"], r["status"]) for r in file["party"]["accounts"]])
PY
~~~

These are deliberately related, synthetic cases. They measure behavior on these inputs only. The challenge provides no practitioner endorsement, field data, estimate of staff time, payment approval or authority to contact a third party.
