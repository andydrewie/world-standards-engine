# A license claim and a recipient notice need different evidence

**17 December 2026 · Profile 3 · Synthetic research · Specialist review pending**

A public-law challenge found that the earlier screen could treat the recipient notice as inapplicable on the strength of a checked license box. This mattered when no other modeled trigger made the reviewer test the license dates. In the Japan example a license ending 14 December, a proposed shipment on 15 December and no recipient notice yielded a supported summary. The Taiwan example and Singapore's qualified reporting route had the same problem. Reopen any dependent review of those situations. There is no finding about any real shipment.

## What changed

The notice finding now checks the same five license premises as a positive licensing trigger. A reviewer supplies a match to the action, the inclusive first and last covered dates, satisfied applicable conditions and a verified absence of refusal. Compare validity to the **action date**, using only evidence available by the **knowledge date**. Reject malformed or reversed dates. Investigate unknown, stale and inconsistent records. Where the legal route is unresolved, a notice alone cannot settle it.

| Situation under the post-change profile | Recipient notice | Other review |
|---|---|---|
| An independent modeled EAR license requirement applies | Outside the selected unlicensed route | Test authority on the actual trigger. A stale document keeps that review open. |
| Otherwise, the actor relies on a current, matching license | Outside this narrow notice rule | Retain the license evidence. Review its own notification terms. |
| Otherwise, the asserted license is stale, future, incomplete or contradicted | Open | An express refusal or confirmed conflict with an applicable condition independently blocks the proposal. Resolve the conflict even if a notice was given. |
| Authority is confirmed absent, the recipient notice conditions apply and further grounds have been excluded | Supported if evidenced, block for a confirmed omission, open if unknown | Retain the notice and reassess later changes. |
| The authority route, knowledge predicate, other grounds, exception or savings basis is unresolved | Open unless a separate established requirement already disposes of this narrow question | Obtain a specialist determination before relying on this route. |

A confirmed omission is a stop for the proposed plan. No evaluator result establishes an earlier violation. A stale match supplies insufficient evidence to identify the legal route. The record cannot tell the examiner whether the instrument was extended or replaced or the actor instead intended an unlicensed transaction. Do not infer absence from a failed currency check.

## Why the two documents differ

- [15 CFR §744.24(e)](https://www.ecfr.gov/on/2026-12-15/title-15/section-744.24) concerns the **initial** qualifying export, reexport or transfer on or after 19 November 2026 without authorization because the actor lacks the specified prohibited-use knowledge and no other EAR license requirement applies. The recipient must be informed of the authorization requirement for a qualifying subsequent change in end use and of the transferor’s authorization and diligence duties. Check the specific access, aggregation and parties. An individualized BIS instruction and other grounds remain for the specialist. See also [§762.2](https://www.ecfr.gov/on/2026-12-15/title-15/section-762.2) for retained records.
- [§742.6(a)(6)(iii)(A)(1), Note 1](https://www.ecfr.gov/on/2026-12-15/title-15/section-742.6) and [§743.10(a)–(d)](https://www.ecfr.gov/on/2026-12-15/title-15/section-743.10) concern a destination exclusion, including Singapore, tied to a qualifying US headquarters link and reports to BIS. The rule uses “or” between ultimate consignee and end user. The narrower experimental policy requires verified links for both before accepting the plan. A mixed case goes to review. A documented plan only supports the prospective review. An actual report is due by the first business day of the next month. The monthly report cannot discharge the recipient notice duty.
- [§750.7](https://www.ecfr.gov/on/2026-12-15/title-15/section-750.7), especially (a), (g) and (i), addresses scope, validity and possible termination of conditions. The (g) export/reexport validity language includes an automatic legal-holiday adjustment and addresses extensions. The reviewer must establish the instrument-specific legally operative dates, applicability to the leg, approved changes and continuing conditions. Do not infer a universal duration or apply the export/reexport rule mechanically to an in-country transfer. A previously applicable condition can cease to bind under (i) in specified circumstances. Resolve that issue before asserting a current conflict. [§750.8](https://www.ecfr.gov/on/2026-12-15/title-15/section-750.8) addresses revision, suspension and revocation. Its (a) text refers to exports or reexports. Review standing for the precise activity. The independent refusal stop is internal policy. See [§736.2(b)(9)](https://www.ecfr.gov/on/2026-12-15/title-15/section-736.2) for conflicts with applicable terms.

The five 15 December XML responses for §§744.24, 742.6, 743.10, 750.7 and 750.8 were rechecked on 17 December against the byte digests in [sources.json](sources.json). All five matched. This note adds the more precise §750.7(g) and (i) locators to the existing section receipt. These checks introduce no new effective date. The 1 December FAQ is guidance. Its continuing-service discussion does not supply an authorization for new hardware.

## Implementation limits

The [crosswalk](interpretations.json) lists every possible input. An outside finding carries `reliesOnLicenseFile` only when the supporting fact is in the license dossier. For `ear.rs` that is reliance on the reporting plan. For `ear.notice` it is reliance on a verified license absent a separate modeled license requirement. Withholding that file reopens only the dependent exclusions. The integrated packet separately verifies the evidence. The stand-alone consequences function assumes that work is complete.

The direct evaluator accepts exact nonnegative integer aggregate TPP through 9,007,199,254,740,991. The integrated packet accepts at most 1,000,000,000,000. These are implementation limits. The selected legal test is **more than 12,000,000** under its actual scope. Do not round or truncate out-of-range values. Escalate them for technical review.

## Reproduce the correction

The [21 known cases](notice-review.json) were recorded against revision `90ab0f9d69b88549846804fb53859681dfe3815a` before revising the code. Fifteen notice findings change. Nine summaries move from supported to open. Six remain blocked by the independent adverse finding. The six controls retain their outcomes. The cases were selected for the discovered flaw. They estimate no population error rate. The original 41 named findings and summary expectations remain unchanged.

From the repository root run the following with the project Python environment and GNU patch. Use isolated copies to reproduce superseded outputs only.

```sh
python3 -B -m unittest discover -s tests/commerce -p test_license_freshness.py -v
python3 -B research/commerce/regimes/replay.py
tempdir=$(mktemp -d)
patch -o "$tempdir/v2.py" wse/commerce/regulation.py < research/commerce/regimes/before-notice.patch
patch -o "$tempdir/v2.json" research/commerce/regimes/interpretations.json < research/commerce/regimes/before-notice-register.patch
python3 -I -B - "$tempdir" <<'PY'
import json, sys
from hashlib import sha256
from pathlib import Path
root = Path("research/commerce/regimes")
tmp = Path(sys.argv[1])
def digest(record):
    data = json.dumps(record, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    return sha256(data).hexdigest()
cases = json.loads((root / "notice-review.json").read_text())
raw = (tmp / "v2.py").read_bytes()
assert sha256(raw).hexdigest() == cases["beforeSource"] == "1f723a465d9f6048a367454da69c707ecd673b41acda738843a8b7674327ec43"
assert sha256((tmp / "v2.json").read_bytes()).hexdigest() == cases["beforeRegister"]
old = {}
exec(compile(raw, "v2.py", "exec"), old)
for case in cases["cases"]:
    f = old["example"]() | case["patch"]
    assert digest(f) == case["inputSHA256"]
    assert digest(old["screen"](cases["action"], cases["knowledge"], f)) == case["beforeSHA256"]
data = json.loads((root / "expectations.json").read_text())
rows = [(data["asOf"], data["asOf"], *r[1:]) for r in data["cases"]] + data["transitions"]
assert digest([old["screen"](a, k, old["example"]() | p) for a, k, p, *_ in rows]) == cases["beforeResults"]
print(len(cases["cases"]), len(rows), "historical comparisons verified")
PY
```

The [earlier replay](verification.md) continues from this isolated version 2. Frozen expectations, previous correction records and prior experiment outputs remain separate. No version authorizes an operation.

## 繁體中文摘要

2026 年 11 月 19 日起，特定免授權交易須在原交付時告知收受人，日後改變用途可能需要許可，並說明移轉方申請許可與盡職調查的責任。新加坡案件依美國總部條件及申報安排排除一項目的地許可要求，仍須另查收受人通知。向主管機關申報無法取代告知收受人。

舊版可能只憑許可符合的勾選欄位就排除通知問題。第三版另外核對適用期間、條件以及有無遭拒。證件過期、尚未生效、資料不足或相互矛盾時，須重新確認所依據的授權途徑。已確認遭拒或牴觸現行許可條件時，另行停止提案。這是虛構案例的研究結果，仍待專業人員審查，不能據以交貨。
