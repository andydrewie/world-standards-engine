# World Standards Engine xBRL-JSON profile 1.0.0

**Arelle 2.48.1 validates imports and exports against the WSE taxonomy.** Keep the exported report and its two colocated taxonomy files together for independent use. The original XBRL and the parsed assertions retain their fact identity, context, numerical accuracy, and provenance.

---

## Concepts and supported profile

WSE governs the namespace `https://github.com/andydrewie/world-standards-engine/taxonomy/1.0.0`.

| Concept | Datatype and period | Meaning |
| --- | --- | --- |
| `SupplierApprovalPresent` | Boolean, instant, required typed revision dimension | A company assertion that supplier approval is present for that revision at that instant. The report carries the assertion and its context. Evidence of the actual approval, its authority, and its scope requires further examination. |
| `RemediationCostEstimate` | Monetary, duration, ISO 4217 currency | The company's estimated remediation expenditure over the fact period. `decimals` expresses reported numerical accuracy. The method, uncertainty, assumptions, and evidence for the estimate belong in the associated decision record. |
| `DecisionAssessmentStatus` | String, instant, required typed decision dimension | The status from the engine's scoped assessment for the proposed action date. The decision ID identifies the corresponding rich assessment, scope, and findings. |
| `AssessedRuleCount` | Nonnegative integer, instant, required typed decision dimension | Count of distinct rule IDs represented among assessed alternatives' findings. |

The API accepts UTF-8 xBRL-JSON files of up to 8 MiB with the profile entry point `wse-1.0.0.xsd`, an explicit facts object, named entities and periods, single-measure units, and the OIM `xbrl:allowedDuplicates` feature set to `consistent`. Keep the original JSON as evidence. The ingestion API also retains the lexical value, original context dimensions, expanded concept and unit names, resolved datatype, nil status, decimals presence, source digest, and fact ID for each mapped assertion. For non-nil numeric facts an omitted decimals property represents exact reported accuracy under OIM conventions. An omitted numeric unit represents the OIM implicit pure unit when applicable. Interpret a numeric fact using exact decimal arithmetic. Consistent duplicate facts remain distinct and a consumer must declare how it resolves them before using a number.

Arelle runs offline with its bundled base taxonomies and Unit Type Registry enabled. The WSE adapter stages a trusted local taxonomy and prevents a report from choosing remote or arbitrary local resources. The diagnostic level `error` or `critical` blocks ingestion. Successful process completion, absence of crashes, and the existence of parsed fact objects are insufficient. The gate also checks that the required model, entry point, definition linkbase, and fact IDs resolved. The test suite includes cases when the processor completes and still emits blocking validation diagnostics.

`read_report(path)` returns normalized assertions and validation provenance, or raises `XbrlValidationError` with the structured validation record. `validate_report(path)` returns that validation record even when the report is invalid. `write_result(assessment, path)` exports the two assessment facts and returns their validation record. The caller supplies `decisionId`, `reportingEntity` with its `scheme` and `identifier`, `actionDate`, `status`, and alternative findings. The caller retains the assessment record, which carries its legal scope, prerequisites, and support.

This profile covers xBRL-JSON with the WSE taxonomy and single-measure units. Its duplicate handling preserves distinct facts for a caller's explicit resolution policy. Footnotes and extension fact metadata remain outside this profile. Official SEC and FASB xBRL-JSON fixtures and the two pinned company Inline XBRL filings have their own profiles. The shared runtime guide records output limits and unimplemented XBRL formats. [U.S. issued-taxonomy profile](../issued_reporting/README.md) · [Company Inline XBRL profile](../company_ixbrl/README.md) · [Reporting evidence modes](../../docs/RUNTIME.md#reporting-evidence)

## Verification

From the repository root, with the pinned dependencies installed in the project environment, run:

```sh
python -m unittest discover -s tests/xbrl -v
```

Positive cases include approvals present and absent, a reported nil, and separately preserved values with compatible rounding intervals. Negative cases check processor diagnostics for the concept, datatype, period, malformed unit, unrecognized currency, missing dimension, unresolved taxonomy, and inconsistent duplicates. The export test verifies the result's context, exact status label, count, and taxonomy artifacts. One importer test also verifies that omitted report facts cannot bypass the WSE profile.

### Validate an export directly

With the exported report and both taxonomy files together, run the pinned processor without WSE code. Set `report_file` to the report path. To exercise the negative control independently, place `tests/xbrl/fixtures/invalid-currency.json` alongside the taxonomy files and point the command at it.

```sh
python -m arelle.CntlrCmdLine --disablePersistentConfig --internetConnectivity offline \
  --validate --utr --file "$report_file" --logFile validation.log.json --logFileMode w
python - <<'PY'
import json
from pathlib import Path

log = json.loads(Path("validation.log.json").read_text())["log"]
print([entry["code"] for entry in log if entry["level"] in {"error", "critical"}])
PY
```

The positive fixture yielded an empty blocking-diagnostics list. The negative control yielded `utre:error-NumericFactUtrInvalid`. Both processes completed.

### Primary references

Acquisition digests below identify the public HTML observed on 11 December 2026. External specifications remain with their issuer.

- Open Information Model, Recommendation of 13 October 2021, §3.3 on facts and §6 on duplicate facts. Acquired at 16:46:41 UTC. SHA-256 `4c13ac4d59a772cf251324e3c2f5f92a8635fe7c01bee53d86753e15a3d14e60`. [XBRL International](https://www.xbrl.org/Specification/oim/REC-2021-10-13/oim-REC-2021-10-13.html)
- xBRL-JSON, Recommendation of 13 October 2021 with corrected errata of 19 April 2023, §5.1 on facts and §6.1.2 on duplicates. Acquired at 16:46:41 UTC. SHA-256 `524234381170c2ee0681add803914b040fa533d3ccf5f8ed9071ecf94d1d0d8d`. [XBRL International](https://www.xbrl.org/Specification/xbrl-json/REC-2021-10-13%2Berrata-2023-04-19/xbrl-json-REC-2021-10-13%2Bcorrected-errata-2023-04-19.html)
- Processor package for this profile. [Arelle 2.48.1](https://pypi.org/project/arelle-release/2.48.1/)
