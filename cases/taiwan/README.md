# Taiwan enterprise research release

Taiwan issuer rules are evaluated separately from foreign filing evidence and from an evidenced local Japanese operating context. TSMC and UMC use the same workflow logic with separate filing and facility configurations. All company actions and preparation concerns remain scoped research.

## Workflows

| Workflow | Scope and inputs | Inspectable result |
| --- | --- | --- |
| Issuer requirements and change impact | Taiwan domestic filing, board and audit-committee approval, sustainability report, assurance and annual report chapter. Select `next-cycle` for a proposed FY2026 preparation review in 2027 using the known source snapshot. | Reviewed earlier and later provision hashes, the reports and control records affected, and preparation actions for each open requirement. |
| Reporting fact reuse and comparability | Selected FY2025 IFRS facts bound to the issuer, reporting period, currency and consolidated boundary. UMC sustainable-product revenue uses a different set of reporting entities in 2025. TSMC Scope 1 changes its GWP basis. | Financial-only reuse where the evidence matches. The comparative sustainability series needs a bridge. Wrong scope and contrary evidence remain visible. |
| Hypothetical Taiwan–Japan operation | Taiwan issuer and regulator-facing preparation together with a separately identified local installer at JASM or USJC. The modeled Japan route covers selected Articles 5 and 9 conditions. | Proceeding under the selected assumptions, uncertain shortening, and deferral have distinct findings. Public company presence supplies the relationship alone. |
| Related-party asset acquisition | Public separate-report issuer denominators and hypothetical acquisition terms, appraisals and approvals. | The same NT$56 billion property transaction crosses UMC’s shareholder-approval threshold and falls below TSMC’s. In both cases the baseline needs review. [Source and replay](../investigations/corporate-governance-tw-related-party/README.md) |
| Facility change of use | Fictional New Taipei C-2 warehouse to G-2 office, with site authority, approval record and modeled size scenarios. | Missing or mismatched approval requires review. The scoped 499 m² exception and the 500 m² boundary produce different outcomes. A historical corrective order can remain open on deferral. [Source and replay](../investigations/facilities-local-operations-tw-change-use/README.md) |
| Assurance evidence fit | Selected FY2025 Scope 1 opinion and exact reporting period, population and assurance level. Public engagement documents and simulated variants have separate provenance. | TSMC’s DNV opinion supports its own specified assertion. UMC’s opinion is blocked for the ISO 14064-1:2018 request because it uses GHG Protocol inventory criteria. Exact site correspondence remains open. [Source and replay](../investigations/assurance-ethics-tw-evidence-fit/README.md) |

Refer to the [company configurations](companies/README.md), [operative Taiwan instruments](law/README.md), [Taiwan change records](law/changes.json), [endorsement evidence](law/endorsement-evidence.json), and [comparison network with Japan scope](network/README.md). All 17 domains remain in the [domain catalog](../../catalog/domains.json). The comparison countries add evidenced business and research context to this release.

## Verification and scope

The [Inline XBRL adapter](../../adapters/company_ixbrl/README.md) replays selected values from actual Arelle runs. Company publication, analyst-derived observations, hypothetical controls and missing internal evidence have distinct roles. Whole filings and taxonomy files stay outside Git. Exact Chinese ISSB edition acquisition, GRI rights, broader IFRS integration rights and practitioner review remain open. The modeled rules check the domestic requirement for a scoped endorsed basis and evidence. They do not establish paragraph-by-paragraph conformity.

Use the browser route `/taiwan`, or run the same Lean-backed assessment from the CLI.

```sh
python -m wse --company umc --workflow fact-reuse --brief /tmp/umc-brief.md
python -m wse --company tsmc --workflow regulatory-change --variant next-cycle
python -m wse --company umc --workflow cross-border-operation --variant uncertain-exemption --language zh-Hant --brief /tmp/umc-japan.md
python -m wse --company umc --workflow facility-change-of-use --inputs '{"permitRecord":"construction-consent"}'
python -m wse --company tsmc --workflow assurance-evidence-fit --variant underlying --brief /tmp/tsmc-opinion.md
python -m operations.taiwan_replay
```

The [release contract](../../research/releases/taiwan-v1.json) and [evidence matrix](../../research/releases/taiwan-v1-matrix.md) define scope. The [frozen benchmarks](../../research/benchmark/taiwan-README.md) record independent expectations and preserved scores.

For a durable record, use the [assessment history commands](../../operations/README.md). They store exact inputs and results, select affected issued assessments by provision and recorded scope, preserve prior outputs, and link revised outputs to the incident. Revisions remain held until the release checks are recorded.
