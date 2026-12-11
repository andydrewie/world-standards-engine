# Issued SEC DEI and FASB US GAAP evidence

This profile uses the SEC's 2025 Document and Entity Information element schema and the FASB's 2025 GAAP Financial Reporting Taxonomy element schema. Arelle 2.48.1 validates each report offline with the Unit Type Registry enabled. The manifest pins the original issuer URLs, sizes, and SHA-256 digests for the complete schema closure, including the 2025 SEC Reporting Taxonomy imports. It also records the publication and rights evidence checked on 11 December 2026. [Taxonomy manifest](taxonomy-manifest.json) · [SEC supported operating-company taxonomies](https://www.sec.gov/data-research/structured-data/taxonomies-schemas/standard-taxonomies/operating-companies) · [FASB 2025 issuance](https://www.fasb.org/projects/fasb-taxonomies/2025-gaap-financial-reporting-taxonomy)

## Use and provision the profile

The SEC's DEI, country, and state and province schemas identify themselves as U.S. government works under 17 U.S.C. §105. The Financial Accounting Foundation's terms permit royalty-free use for the specified GAAP reporting purposes and unchanged incorporation into implementation aids, with the first-page Authorized Uses notice condition when distributing such works. The GAAP and SEC Reporting Taxonomy notices retain separate conditions for their third-party content. Provisioning keeps the original publisher bytes in a private local cache. The repository distributes the validator, references, and synthetic reporting facts. Arelle supplies the pinned core XBRL standards resources through its installed package. [GAAP authorized uses](https://xbrl.fasb.org/terms/TaxonomiesTermsConditions.html) · [SRT authorized uses](https://xbrl.fasb.org/terms/SRT_TermsConditions.html) · [XBRL International IP policy](https://www.xbrl.org/Legal2/XBRL-IP-Policy-2007-02-20.pdf) · [XBRL US IP policy](https://xbrl.us/wp-content/uploads/2007/09/ip-policy.pdf)

Run these commands from the repository root after installing the pinned dependencies.

```sh
python -m adapters.issued_reporting provision
python -m adapters.issued_reporting validate tests/issued_reporting/fixtures/valid-two-year.json
python -m unittest discover -s tests/issued_reporting -v
```

Set `WSE_ISSUED_TAXONOMY_CACHE` to a writable cache directory for all three commands when using an isolated environment. `provision` fetches the nine exact issuer documents over HTTPS. An offline environment can use a cache populated separately with those same publisher files. Validation rechecks the pinned bytes and loads them in a fresh processor cache. Any unavailable or changed file yields a structured diagnostic and leaves the report unavailable as evidence.

The hosted job provisions these schema dependencies before running the shared verification script. Each synthetic report in this profile is checked through Arelle. The Taiwan workbench has a separate company Inline XBRL profile with pinned extract replay and optional original-filing revalidation. [Hosted verification](../../.github/workflows/verify.yml) · [Company Inline XBRL](../company_ixbrl/README.md)

## Evidence and scope

The narrow profile validates xBRL-JSON reports using the two published element schemas and their pinned dependencies. Arelle confirms concept, allowed period, unit, and dimensional-member semantics within this profile. The downstream assessment separately considers evidence of consolidated statements, statement dates, audit coverage, and interpretation scope. EDGAR submission rules, extensions, complete presentation and calculation linkbases, and audit authentication remain outside this profile.

The synthetic filing identifies Form 10-K, a zero-filled test CIK, and a fiscal year closing 31 December 2025 through DEI. It supplies the two GAAP balance-sheet anchors `Assets` and `LiabilitiesAndStockholdersEquity` for each year end. The fiscal-year duration in xBRL-JSON is `2025-01-01T00:00:00/2026-01-01T00:00:00`. The balance-sheet instants are midnight 1 January 2025 and 1 January 2026 for the closes of 31 December 2024 and 31 December 2025. The extracted evidence retains the lexical report, expanded names, exact entity and unit, numeric accuracy, fact ID, report digest, and taxonomy digests. [XBRL Open Information Model, period dimension](https://www.xbrl.org/Specification/oim/REC-2021-10-13/oim-REC-2021-10-13.html)

The complete, missing-prior-year, and parent-only-prior fixtures all validate. The parent-only fixture keeps the expanded `srt:ConsolidationItemsAxis` and `srt:ParentCompanyMember` in its assertions. These differing evidential scopes let the evaluator distinguish an issued-taxonomy-valid document from usable evidence of a consolidated balance sheet. [Synthetic fixtures](../../tests/issued_reporting/fixtures)
