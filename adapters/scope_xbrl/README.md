# Carry a Scope 1 assertion into review · 匯入範疇一聲明

The [example](example.json) is a fictional **342.500 tCO₂e** for a single production line. The trailing zeros matter. The reporting period, population and namespaced identifier travel with the quantity. The preparer supplies the intended use, relying party, required assurance level, cutoff and reviewed source correspondence separately.

In the public example, the second revision narrows the requested scope to the opinion’s own Annex A. Its export contains a technical match for the direct opinion and a mismatch for the sustainability report engagement. Both show unresolved reliance. These are WSE transformations. Neither an issuer filing nor a verifier’s endorsement is claimed.

[範例](example.json)以虛構產線的 **342.500 公噸二氧化碳當量**示範。匯入時保留小數位、主體識別碼及命名空間、起訖日期與報導母體。編製人員另填使用目的、預定信賴者、確信程度、截止日，並核對來源與聲明的對應。公開案例第二版將請求修正為意見書附錄 A 的範圍。直接查證意見符合比對條件，永續報告書確信不符，兩者的信賴權限仍待釐清。此為 WSE 轉換，無發行人申報、查證背書或授權效力。

## Reproduce the exchange

After [setup](../../docs/REPOSITORY_SETUP.md#run-a-reviewed-checkout), run from the repository root. Keep the native packet alongside the exchange files and retain its trusted head separately.

~~~sh
python -m unittest tests.scope.test_xbrl -v
dst=$(mktemp -d)
python -m wse.scope assertion adapters/scope_xbrl/example.json > "$dst/checked.json"
python -m wse.scope example > "$dst/review.json"
python -m wse.scope export "$dst/review.json" --version 2 --format zip > "$dst/review.zip"
python -m zipfile -e "$dst/review.zip" "$dst/exchange"
python -m wse.scope assertion "$dst/exchange/assertion.json" > "$dst/reused.json"
~~~

## Input profile · wse-scope1@1.0.0

Use one UTF-8 [xBRL-JSON](../../docs/SOURCES.md#xbrl-and-structured-reporting) document up to 65,536 bytes. Follow the sample’s exact structure and prefixes. The [adapter](../../wse/scope_xbrl.py) requires the local [WSE schema](scope-1.0.0.xsd) and [definition linkbase](scope-1.0.0-definition.xml), one fact named `scope1`, no links and no duplicate facts or keys. WSE maintains this private research vocabulary. An arbitrary taxonomy, iXBRL, PDF or ZIP cannot enter through this import.

| Aspect | Supported meaning |
| --- | --- |
| Entity | `entity` maps to a simple HTTP(S) namespace or URN, at most 256 characters. Namespace comparison is literal. The identifier contains 1–128 ASCII letters, digits, dots, hyphens or underscores. Example `entity:0001046179` retains leading zeros. |
| Concept and value | `wse:Scope1` is a decimal fact. Use an unsigned base-ten string up to 40 digits with no exponent, grouping or superfluous leading zeros. Zero is valid. Nil is missing and cannot seed a numeric request. |
| Accuracy | Set `decimals` to the count of digits after the point. This profile rejects omitted or inconsistent accuracy, even where broader OIM permits another encoding. Evaluation compares exact numeric values. Accuracy and the original lexical amount remain inspectable. The comparison gives no estimate of measurement error. |
| Unit | `utr:tCO2e` or `wse:kgCO2e`. The latter is a WSE measure. The adapter checks this pair independently because the generic decimal datatype does not limit units. Any exact tonne/kilogram conversion in the evidence comparison requires its own reviewed election. |
| Reporting period | A midnight-to-midnight duration, no timezone. The end instant is exclusive. The request uses inclusive calendar dates and requires the last day to precede 9999-12-31. |
| Population | `wse:PopulationAxis` is the exact single-line description, 1–1,000 printable characters without surrounding whitespace. A leading `!` is reserved. Matching labels alone establish no legal-entity or site crosswalk. |

The native record retains the imported bytes in Base64. Replay revalidates them. Changing a bound field requires re-import or explicit detachment. A source may still be inaccurate or incomplete. A matching result never establishes permission to publish or rely.

## What the archive preserves

- `assertion.json` is a reusable projection of the request’s one fact. Formatting can differ from the supplied report. `mapping.json` separately identifies the original bytes when imported and the regenerated report.
- `review.json` includes that fact plus policy, cutoff, level, intended use and relying party. Each `wse:CandidateAxis` binds separate technical and reliance results for one candidate. The period identifies the reviewed claim. The cutoff is a separate date.
- `validation.json` records both processor runs, taxonomy and mapping digests. Arelle 2.48.1 runs offline with validation and UTR checks. Processor failure, unresolved taxonomy, error or critical diagnostics, missing facts and projection mismatches block the exchange.
- The native [review](../../wse/scope.py) replays the packet before export. `mapping.json` links its revision hash, interpretation, target, result and candidate source digests. Native passages and reviewer decisions stay in the packet. Generated hashes permit comparison with a trusted copy. They cannot authenticate the underlying source.

[Tests](../../tests/scope/test_xbrl.py) change the metric context and value, reject duplicates, challenge forged reliance and follow a fresh import through Lean and CLI export. For the separately authorized original financial filings see the [company adapter](../company_ixbrl/README.md).
