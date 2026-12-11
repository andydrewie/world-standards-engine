# TSMC and UMC Form 20-F Inline XBRL

This research profile uses the complete original SEC Inline XBRL entry point and its discoverable taxonomy set. Arelle 2.48.1 validates Inline XBRL, XBRL schema, dimensions, units and inconsistent duplicates. The pinned upstream SEC transforms plugin handles SEC-specific transformation rules. The scope covers processor validation and evidence extraction. EDGAR Filer Manual compliance, audit authentication and Taiwan statutory readiness each require separate evidence.

| Issuer | Fiscal year end | Filing date | Form and accession | Exact graph | Processed facts |
| --- | --- | --- | --- | --- | --- |
| TSMC | 2025-12-31 | 2026-04-16 | [20-F 0001628280-26-025362](https://www.sec.gov/Archives/edgar/data/1046179/000162828026025362/tsm-20251231.htm) | 39 documents | 3,565 |
| UMC | 2025-12-31 | 2026-04-30 | [20-F 0001193125-26-193757](https://www.sec.gov/Archives/edgar/data/1033767/000119312526193757/d91630d20f.htm) | 38 documents | 3,440 |

Both full offline validations completed without warnings or errors. Each graph includes the issuer extension and IFRS Accounting Taxonomy of 27 March 2025. The initial plain Arelle probe lacked the SEC transforms and returned 44 TSMC and 30 UMC transformation errors. The profile loads the pinned upstream implementation and retains all non-information diagnostics. [Manifest with identity, byte pins and rights](manifest.json) · [SEC transforms at the tested EDGAR revision](https://github.com/Arelle/EDGAR/tree/99e94b6c6f5ca2ef06a9c2f29b0a4290a7f959db/transform)

## Evidence replay

Applications can use `read_snapshot(company_id)` to load the selected public financial observations from a pinned processor run. It verifies each extract against its SHA-256, filing identity, graph hash, exact fact IDs and successful validation. The result explicitly says `frozen-processor-run`. Discovery and rendering work without acquiring an issuer taxonomy library.

The extract retains expanded QNames, source fact and context IDs, issuer scheme and identifier, period, currency and other units, dimensions, decimals, scale and the transformed value. Year-end instants follow the XBRL interval convention. The 2025-12-31 closing position appears as `2026-01-01T00:00:00`. The primary TWD amounts and convenience USD translations have distinct units. Dimensional revenue facts from customer or segment disclosures are distinct from consolidated total revenue. The selected extension facts preserve their issuer namespaces. The report knowledge date is the SEC filing date. [TSMC extract](snapshots/tsmc.json) · [UMC extract](snapshots/umc.json)

## Offline revalidation

Use the project's Python environment from the repository root. The provision step explicitly downloads the exact pinned original artifacts to a local cache. It uses SHA-256 and size checks, and stops if the publisher response differs. Validation loads the same bytes into an ephemeral offline Arelle cache. It checks the full document graph and the Form 20-F, fiscal year, CIK and annual cover context before returning assertions. The API `read_report(company_id, cache_dir=...)` performs this revalidation and labels it `local-processor-run`.

```sh
python -m adapters.company_ixbrl snapshot tsmc
python -m adapters.company_ixbrl provision --cache-dir /tmp/wse-company-ixbrl
python -m adapters.company_ixbrl validate tsmc --cache-dir /tmp/wse-company-ixbrl
python -m adapters.company_ixbrl validate umc --cache-dir /tmp/wse-company-ixbrl
WSE_COMPANY_IXBRL_CACHE=/tmp/wse-company-ixbrl python -m unittest discover -s tests/company_ixbrl -v
```

Default tests replay the public fact extracts and exercise failure handling without external downloads. Providing the indicated local cache also runs the actual Arelle revalidation tests. Missing or altered originals leave processor evidence unavailable.

The IFRS Foundation's taxonomy-specific terms permit as-is use subject to their conditions and reserve commercial reporting software and service uses for permission. This profile records a limited local, noncommercial research validation. Commercial software integration and broader redistributable use remain open. The repository contains fact identifiers, selected observations from the issuer filings, source links and hashes. Filing and taxonomy material stay in the caller's local publisher cache. [IFRS Taxonomy terms](https://www.ifrs.org/content/dam/ifrs/about-us/legal-and-governance/legal-docs/taxonomy/taxonomy-terms-and-conditions.pdf)
