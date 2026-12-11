# Taiwan company evidence packages

TSMC and UMC use the same company configuration shape. Each package identifies the Taiwan issuer, SEC filing, fiscal period, currency, financial boundary, sustainability facts, and disclosed Japanese site. The workbench consumes these records as evidence for a scoped research decision. The example operating change and its alternatives are hypothetical. [TSMC configuration](tsmc/company.json) · [UMC configuration](umc/company.json)

## Financial facts

Both calendar FY2025 SEC submissions are Form 20-Fs and identify IFRS Accounting Standards as issued by the IASB. The selected consolidated financial facts use TWD measurements and retain the original Inline XBRL concept, identifier, context, scale, decimals, and dates. USD convenience translations stay distinct. Evidence for a domestic paid-in-capital threshold comes from the separately pinned Traditional Chinese annual reports and retains their published precision.

| Company | SEC filing | FY2025 TWD revenue from contracts with customers | FY2024 TWD comparative |
| --- | --- | ---: | ---: |
| TSMC | Filed 16 April 2026, accession 0001628280-26-025362 | 3,809,054,300,000 | 2,894,307,700,000 |
| UMC | Filed 30 April 2026, accession 0001193125-26-193757 | 237,553,199,000 | 232,302,584,000 |

The separate processor adapter validates the original document and its taxonomy graph, including issuer extensions. The package verifier checks selected lexical assertions and source bytes. [Arelle profiles and validation](../../../adapters/company_ixbrl/README.md)

The domestic audited FY2025 and reviewed 2026 interim reports disclose the Taiwanese basis and their own reporting boundaries. Both 2026 interim reports describe IFRS 18 as FSC-endorsed and distinguish Taiwan's FY2028 application from the IASB's 2027 effective date. These disclosures support the edition investigation at their issuer and period scope. [Domestic primary source records](../law/endorsement-followup.json)

## Sustainability comparability

**UMC.** Page 214 of the FY2025 Sustainability Report presents 82.3% in FY2024 and 85.6% in FY2025 for sustainable products as a percentage of total revenue. The reported FY2022–FY2024 values cover UMC. The FY2025 population expands to UMC and HJ, USCXM, Wavetek, and USJC. A comparable trend requires evidence that reconciles that reporting population. SGS assurance covers specified FY2025 information. The report’s GRI Content Index marks the KPI, and the separate assurance statement specifies its own scope and limitations. This example concerns comparability. [UMC original-language sustainability reporting library](https://www.umc.com/zh-TW/Download/corporate_sustainability_reports)

**TSMC.** Page 97 of the FY2025 Sustainability Report describes Scope 1 emissions under an operational-control boundary. The report used the IPCC Fifth Assessment Report GWP100 values through FY2024 and Sixth Assessment Report values in FY2025. The package distinguishes reported figures from an analyst sum of the chart’s FY2024 components. Facility-population reconciliation and a same-method comparison remain separate evidence questions. [TSMC original-language FY2025 sustainability report](https://esg.tsmc.com/file/public/2025-TSMC-Sustainability-Report-c.pdf)

The issuer documents separately identify JASM’s first Kumamoto facility and USJC’s Fab 12M in Mie. Public site and ownership disclosures establish the scenario location. Approval records, deployment changes, equipment revisions, and actual Australian, Japanese or Taiwan regulatory filings require their own evidence.

## Reproduce the acquisition

From the repository root with the project Python requirements installed, provision a private local cache and verify it:

```sh
python cases/taiwan/companies/verify_sources.py --fetch --cache-dir /tmp/wse-company-sources
python cases/taiwan/companies/verify_sources.py --cache-dir /tmp/wse-company-sources
```

The first command downloads the named original issuer and SEC documents. The second runs without networking. The verifier returns separate byte-match and selected-assertion results. A changed document requires review even when its selected financial assertions remain stable. PDF records carry page references and rights information for manual review. The repository keeps hashes, selected facts, and independently written summaries. Publisher reports and third-party taxonomy bytes stay in the local cache.

The SEC data API supplies the filing dates. The exact PDF versions in these packages use their actual observation date as a conservative knowledge cutoff. UMC's stated July 2026 edition date and 29 July Board approval disclosure remain separately recorded. The original-language UMC report places the approval in the third quarter. Its English edition prints the second quarter beside the same date. The original-language TSMC report states August 2026, while the English edition prints August 2025 for the full FY2025 report. The source records preserve the observation cutoff for each exact file. [Observed acquisition and byte-change check](verification.json)
