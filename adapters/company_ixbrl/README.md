# TSMC and UMC Form 20-F Inline XBRL

This research profile supports pinned evidence replay and offline validation of the original SEC filings. Original-file validation uses the complete Inline XBRL entry point and its discoverable taxonomy set. Arelle 2.48.1 checks Inline XBRL, schema, dimensions, units and inconsistent duplicates. The pinned upstream SEC transforms plugin handles SEC-specific transformation rules. EDGAR Filer Manual compliance, audit authentication and Taiwan statutory readiness each require separate evidence.

| Issuer | Fiscal year end | Filing date | Form and accession | Exact graph | Processed facts |
| --- | --- | --- | --- | --- | --- |
| TSMC | 2025-12-31 | 2026-04-16 | [20-F 0001628280-26-025362](https://www.sec.gov/Archives/edgar/data/1046179/000162828026025362/tsm-20251231.htm) | 39 documents | 3,565 |
| UMC | 2025-12-31 | 2026-04-30 | [20-F 0001193125-26-193757](https://www.sec.gov/Archives/edgar/data/1033767/000119312526193757/d91630d20f.htm) | 38 documents | 3,440 |

Both full offline validations completed without warnings or errors. Each graph includes the issuer extension and IFRS Accounting Taxonomy of 27 March 2025. The initial plain Arelle probe lacked the SEC transforms and returned 44 TSMC and 30 UMC transformation errors. The profile loads the pinned upstream implementation and retains all non-information diagnostics. [Manifest with identity, byte pins and rights](manifest.json) · [SEC transforms at the tested EDGAR revision](https://github.com/Arelle/EDGAR/tree/99e94b6c6f5ca2ef06a9c2f29b0a4290a7f959db/transform)

## Evidence replay

Taiwan fact reuse calls `read_snapshot(company_id)` to load selected public financial observations from a pinned processor run. The reader verifies the extract SHA-256, filing identity, graph hash, exact fact IDs and recorded validation result. The result says `frozen-processor-run`. The `snapshot` command exposes the same extract. This is the workbench path even when a caller has provisioned an original-filing cache. [Taiwan runtime](../../docs/RUNTIME.md#reporting-evidence)

The extract retains expanded QNames, source fact and context IDs, issuer scheme and identifier, period, currency and other units, dimensions, decimals, scale and the transformed value. Year-end instants follow the XBRL interval convention. The 2025-12-31 closing position appears as `2026-01-01T00:00:00`. The primary TWD amounts and convenience USD translations have distinct units. Dimensional revenue facts from customer or segment disclosures are distinct from consolidated total revenue. The selected extension facts preserve their issuer namespaces. The report knowledge date is the SEC filing date. [TSMC extract](snapshots/tsmc.json) · [UMC extract](snapshots/umc.json)

## Offline revalidation

Use the project's Python environment from the repository root. The `provision` command acquires the exact pinned publisher artifacts in a caller-controlled local cache under their terms. It checks SHA-256 and byte length. Validation stages these verified bytes in a fresh offline Arelle cache and checks the full document graph and annual cover identity. The `validate` command returns structured diagnostics. The Python API `read_report(company_id, cache_dir=...)` returns selected assertions with the `local-processor-run` label after successful revalidation.

```sh
python -m adapters.company_ixbrl snapshot tsmc
python -m adapters.company_ixbrl provision --cache-dir /tmp/wse-company-ixbrl
python -m adapters.company_ixbrl validate tsmc --cache-dir /tmp/wse-company-ixbrl
python -m adapters.company_ixbrl validate umc --cache-dir /tmp/wse-company-ixbrl
WSE_COMPANY_IXBRL_CACHE=/tmp/wse-company-ixbrl python -m unittest discover -s tests/company_ixbrl -v
```

Default company tests verify the public extracts and exercise failure handling. `WSE_COMPANY_IXBRL_CACHE` enables the additional test that revalidates both originals and compares the selected assertions with the extracts. Missing or altered originals fail local revalidation. The hosted verification job runs the default company tests. [Verification setup](../../docs/REPOSITORY_SETUP.md#processor-and-test-modes)

The IFRS Foundation's taxonomy-specific terms permit as-is use subject to their conditions and reserve commercial reporting software and service uses for permission. This profile records a limited local, noncommercial research validation. Commercial software integration and broader redistributable use remain open. The repository contains fact identifiers, selected observations from the issuer filings, source links and hashes. Filing and taxonomy material stay in the caller's local publisher cache. [IFRS Taxonomy terms](https://www.ifrs.org/content/dam/ifrs/about-us/legal-and-governance/legal-docs/taxonomy/taxonomy-terms-and-conditions.pdf)
