# Taiwan issuer reporting sources and rules

This package evaluates specified annual reporting and preparation decisions for ordinary domestic TWSE-listed issuers under the pinned editions. It covers the annual financial filing and approval route, the domestic reporting basis, standalone sustainability filing and climate assurance, and the first FSC annual-report sustainability chapter cohort. Each rule links to a dated interpretation and original Chinese sources. Public evidence can establish listing and selected reporting attributes. Actual approvals, signatures, engagement scope, exceptions, and filing receipts require evidence for the exact issuer, report and period.

本套件依已固定版本之法源，評估一般臺灣證券交易所上市公司特定年度申報及準備決策。涵蓋年度財務報告申報與核准程序、國內財報編製依據、永續報告書與氣候確信，以及金管會首批年報永續資訊專章。核准、簽章、確信範圍、例外及申報收件紀錄，均須有對應報導個體、報告及期間之證據。

## Dated changes

- The February 2026 FSC amendment moves the financial report and specified attachments and copies to electronic transmission beginning with FY2026. The calendar 2026 filing of FY2025 follows the prior regime. Article 4's separate revision begins in FY2028.
- The May 2026 TWSE amendment adds the Article 4-1 route for an issuer that has applied the recognized standards and disclosed the dedicated annual report chapter. The optional relief covers Article 4-1 paragraphs 1 through 5. Standalone report filing, its standards index, its assurance-status disclosures, and its filing controls still apply.
- The November 2025 FSC amendment adds the board-approved annual-report sustainability chapter. The separate FSC order starts the first cohort with FY2026 and filing in 2027. Standalone Article 4-1 consolidated assurance begins in the 2027 disclosure and assurance cycle under its own applicability conditions. The two 2027 milestones have separate instrument and period anchors.
- For the FSC chapter, flag any reliance on first-year climate-only or assurance timing relief. Check the board-approved filing and any end-of-October correction or assurance submission against their own dates. The December 2026 consultation is recorded as a draft.

金管會2026年2月修正之電子申報自2026會計年度施行。證交所同年5月修正之第4-1條增訂年報專章適用路徑。金管會第一階段專章之2027年申報與證交所第4-1條之2027年合併確信時點，各有獨立的依據、期間及適用條件。

## Reproduction and coverage

The untracked source snapshots can be verified with the repository Python environment. Use a fresh untracked directory to acquire a new set from public publisher URLs.

```sh
python cases/taiwan/law/verify_sources.py /tmp/wse-tw-sources --fetch
python cases/taiwan/law/verify_sources.py /tmp/wse-tw-sources
```

[`acquisition.json`](acquisition.json) records the acquired bytes and provision fingerprints. The verification script reports byte and selected provision comparisons separately. A changing wrapper can preserve the same text. A provision mismatch calls for review of the official amendment history and interpretation. [`changes.json`](changes.json) records such comparisons, effective periods, and affected controls. The archived TWSE Chinese edition supports the change comparison, while execution of prior periods requires its own explicit rule coverage. [`references.json`](references.json) records the legal relationship and applicability of each reference.

[`sources.json`](sources.json) records rights and limits for each source. It includes selected official statute, regulation, and order quotations under Taiwan Copyright Act Article 9. Copyrighted exchange and standard text is retained by its publisher. [`endorsement-evidence.json`](endorsement-evidence.json) links the IFRS Foundation's jurisdiction profile and S1/S2 publication history to the FSC adoption order. The FSC order identifies legally recognized standards through the SFB download index. Acquisition of that index returned a publisher security denial. Exact recognized version and licensed IFRS and GRI content remain separate evidence dependencies. The adopted legal requirements and issuer-level evidence conditions remain evaluable. Practitioner review is pending.

The original Gazette order confirms that the FSC designated the separately published SFB inventory to identify recognized sustainability editions. The enacted Article 10-1 names IFRS S2 for greenhouse-gas measurement disclosures. The follow-up annex also records the domestic audited FY2025 and reviewed 2026 interim statements for both issuers. Download each `publisherUrl` and compare the PDF bytes with its `sha256`, then inspect the listed printed pages. The annex records issuer disclosures and official authority with separate scopes. [Primary source follow-up](endorsement-followup.json)

T4 remains partial. The required official evidence identifies the editions, amendments, and applicable dates separately for the FY2025 and FY2026 financial reports and the FY2026 first-cohort sustainability chapter. [Edition verification requirements](edition-verification-requirements.json)
