# Which original reports could we validate?

On 12 December 2026 in Taiwan we checked the [fixed cohort](coverage.json) for FY2025 consolidated XBRL originals. Four issuers had identifiable SEC Form 20-F Inline XBRL filings. We revalidated all four from pinned publisher files with Arelle 2.48.1 offline. The [offline runs](validation.json) processed 18,927 facts with zero warnings or errors in this validation profile. The counts include repeated facts. Only selected facts survive in the published extracts.

| TWSE code | Issuer and extract | SEC filing date | Documents | Processed facts |
| --- | --- | --- | ---: | ---: |
| 2330 | [TSMC](../../../adapters/company_ixbrl/snapshots/tsmc.json) | 16 April 2026 | 39 | 3,565 |
| 2303 | [UMC](../../../adapters/company_ixbrl/snapshots/umc.json) | 30 April 2026 | 38 | 3,440 |
| 3711 | [ASE Technology Holding](3711.json) | 1 April 2026 | 38 | 6,272 |
| 2412 | [Chunghwa Telecom](2412.json) | 15 April 2026 | 34 | 5,650 |

## Which decisions depend on these amounts?

[ASE Technology Holding](../issuers/3711.json) and [Chunghwa Telecom](../issuers/2412.json) each use annual consolidated revenue to size **hypothetical** review limits. The issuer reports the amount. WSE supplies the decision rule. The cited facts establish neither a company spending policy nor a subsidiary's available cash. The supplier and site evidence remains separate.

| Filing and source locator | Context | Scale | Consolidated 2025 TWD | One basis point, TWD |
| --- | --- | ---: | ---: | ---: |
| [ASX](https://www.sec.gov/Archives/edgar/data/1122411/000119312526135585/d50802d20f.htm) `ixv-116053` | `P01_01_2025To12_31_2025` | 3 | 645,387,710,000 | 64,538,771 |
| [CHT](https://www.sec.gov/Archives/edgar/data/1132924/000119312526155848/cht-20251231.htm) `F_dcfa3210-27a1-45ad-ad5a-97b2387fe0ac` | `C_e955ecde-2a66-4bb5-bf7d-dc05d6e1ad4a` | 6 | 236,114,000,000 | 23,611,400 |

The selected `ifrs-full:Revenue` facts have no explicit dimensions. The filing's annual group presentation and identifiers supply the reporting boundary. An undimensioned fact alone cannot prove consolidation. Both selections require the filing's CIK, reporting period from 1 January 2025 to 1 January 2026 exclusive, ISO 4217 TWD and exact accession. In particular, CHT's narrower revenue from customer contracts is a different tagged concept. The processor preserves its source scale separately from the normalized amount. The reported TWD values already include the scale.

[The new catalog](manifest.json) extends the [existing SEC profile](../../../adapters/company_ixbrl/manifest.json) with two reports and their additional artifacts. The standalone command registers these records only in its own process. For each original, the shared processor verifies the pinned artifact bytes, issuer extension and full discoverable taxonomy set, schema, Inline XBRL, units, dimensions, inconsistent duplicates, CIK, document type and period. The filing's DEI declarations must match the expected cover identity. Further EDGAR checks, audit authentication, practitioner interpretation and local legal adoption are outside this result.

## Repeat the checks

Start with the [repository setup](../../../docs/REPOSITORY_SETUP.md). The first two commands work offline without the full originals. They check the 20 coverage rows, the four extracts, both `issuedRevenue` mappings and controlled mismatches. They do not rerun the processor.

```sh
python -m adapters.tw_filings check
python -m unittest adapters.tw_filings.test_mapping -v
```

With permission for the intended use, provision a local cache. A pre-existing cache from the [original issuer adapter](../../../adapters/company_ixbrl/README.md) can be reused. Only `provision` contacts publishers. It checks each length and SHA-256. An authorized offline installation can copy a complete verified cache, omit provisioning and use the last command. A changed or missing input stops validation.

```sh
cache=/tmp/tw20-filings/recheck
python -m adapters.tw_filings provision --cache-dir "$cache"
python -m adapters.tw_filings validate --cache-dir "$cache"
```

The research verification used the [IFRS Accounting Taxonomy terms](https://www.ifrs.org/content/dam/ifrs/about-us/legal-and-governance/legal-docs/taxonomy/taxonomy-terms-and-conditions.pdf) and the [pinned SEC transformation plugin](https://github.com/Arelle/EDGAR/tree/99e94b6c6f5ca2ef06a9c2f29b0a4290a7f959db/transform) for local, as-is, noncommercial checking. Check publisher permissions separately before commercial integration, service use or redistribution. Complete reports, taxonomy bytes and plugin files remain outside this repository. Exported WSE assessments are WSE transformations. The [separate exchange disclosures](../public/README.md) retain original TWSE field strings and have their own source terms.

## What remains unknown?

The [access ledger](coverage.json) records the exact searches, timestamps, identifiers, hashes and remaining inputs. The SEC exchange register contained 10,338 symbol rows when acquired. Sixteen issuer searches did not identify an exact filing candidate. The checks of public company and linked investor pages found no XBRL original in the returned static HTML for those sixteen. Indexes can omit files and change over time. The CTBC investor link returned HTTP 403 and the Formosa Petrochemical landing page presented a verification challenge. Those routes stopped there.

For Taiwan, the MOPS consolidated report route for a MediaTek sample returned an explicit security denial inside HTTP 200 HTML. We stopped on that response. The dated TWSE OpenAPI specification and government catalog contained no XBRL text match. The review does not establish an absence of domestic filings or failures by any issuer. The 20 local filing validations require an authorized original archive, corresponding taxonomy graph, dates, issuer identifiers, applicable terms and review of any amendments. A future review can append a new receipt after confirming identity, scope and units. SEC group filings cannot establish a Taiwan parent-only balance or resolve a local endorsement question.
