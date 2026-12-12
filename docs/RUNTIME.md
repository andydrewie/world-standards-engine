# Runtime contracts

The Python bridge assembles a scoped assessment and sends it to the pinned Lean executable. The returned record identifies the proposed alternative, source editions, findings, and material omissions. It includes separate SHA-256 digests for the evaluator input and executable. [Scenario bridge](../wse/service.py) · [Record schemas](../schemas/records-v1.json)

## Entry points

| Entry point | Request and result |
| --- | --- |
| `python -m wse.board --example labor` | [CLI](BOARD.md) also accepts `--proposal` and `--resume` with append-only `--event` records. |
| `python -m apps.board.server` | Local decision room for fresh input and export. Add `--output DIR` instead to compile the static reader. |
| `python -m wse.portfolio --request '<JSON>'` | Evaluate a [Taiwan 20 proposal](../research/tw20/interface.md) with dated evidence. Use `--brief`, `--language` and `--xbrl` for exports. |
| `python -m operations.portfolio_site --output <empty-directory>` | Build the [hosted library](https://andydrewie.github.io/world-standards-engine/#2330-tool-review). Each choice selects an existing assessment in a verified packet. No HTTP submission or upload is available. |
| `python -m wse.change --request '<JSON>'` and `POST /api/change` | Run a [bounded pilot](../cases/change/README.md) from a partial [request](../research/enterprise/acceptance.md) such as `{"company":"tsmc","knowledge":"2026-12-18"}`. Omitted fields take the documented defaults. The API adds English and Traditional Chinese briefs to the [same assessment](../schemas/change-assessment-v1.json). |
| `POST /api/change/xbrl` | Supply `request` and the original `decisionId`. The server re-evaluates the request, rejects snapshot drift with HTTP 409, and returns a ZIP with validated report, taxonomy files and receipt. The CLI uses `--xbrl <report.json>` for a directory export. |
| `python -m wse --list` | Lists the registered generic scenario IDs. |
| `python -m wse <scenario>` and `POST /api/assess` | Run a named generic scenario with its modeled profile, alternatives, and optional overrides. The CLI can export supported WSE xBRL-JSON assessment facts with `--xbrl-output`. |
| `python -m wse --company <issuer> --workflow <workflow>` and `POST /api/taiwan/assess` | Assess a Taiwan company workflow. The request identifies TSMC or UMC, a workflow, and any selected preset or dates. Workflows with declared inputs can accept scoped choices. The CLI can export a Markdown brief in English or Traditional Chinese. The HTTP response includes both briefs alongside the assessment. |
| `GET /api/meta` and `GET /api/taiwan/meta` | Provide the current scenario and workflow choices to the generic explorer and Taiwan workspace. |

The change review is at `/change`. The Taiwan workspace is available at `/taiwan` on the local explorer. Its registered workflow families share package bindings with generated coverage. All explorer views use the structured status, evidence and citations returned by the service. [Local setup](REPOSITORY_SETUP.md#run-a-reviewed-checkout) · [HTTP implementation](../apps/explorer/server.py) · [Taiwan workbench registry](../catalog/workbench-packages.json)

For workflows that declare input fields, pass explicit choices as a JSON object in `--inputs` on the CLI or at `overrides.inputs` in the HTTP request. `GET /api/taiwan/meta` exposes each workflow's accepted fields and options. The server rejects unknown fields and unsupported values. Each accepted request runs a new assessment against the selected scope. [CLI](../wse/__main__.py) · [Input validation](../wse/taiwan.py)

## Evaluation and evidence

`wse-eval` executes the four-valued predicate language in [Semantics.lean](../engine/Wse/Semantics.lean). Known false applicability can settle a finding even if unrelated evidence is missing. Exceptions are explicit predicate terms. Each rule distinguishes applicability evidence, requirement evidence, interpretation review, and the evaluated requirement. The result retains the assessed scope, findings, versioned links, and research review status.

For the proposed alternative, an established blocking constraint gives **Blocked under assessed rules**. A material omission or unresolved applicable evaluation gives **Review required**. An unmet condition gives **Conditional**. The remaining modeled case is **Ready within assessed scope**. A separately named narrower question has its own coverage. The caller validates which registered profiles answer each question. The raw executable takes its scope from the supplied question and inputs. A narrower question still carries a coverage gap when its date precedes the pinned edition and an earlier edition remains unassessed.

The generic device release example matches the CycloneDX product, revision, firmware version and SHA-256 to the proposed configuration. The XBRL assertion supplies entity, instant and revision. A fictional approval sidecar identifies the supplier, applicability date, review state, report digest and fact ID. A missing artifact, wrong time or wrong version leaves the relevant conclusion unresolved. [Native evidence mapping](../adapters/native/README.md) · [WSE xBRL-JSON profile](../adapters/xbrl/README.md)

The Taiwan workflow record separates observed issuer evidence and hypothetical transaction inputs. Action dates control applicability. Knowledge dates control which editions and facts can contribute. Conflicting and unverified inputs remain visible in the findings. [Issuer evidence](../cases/taiwan/companies/README.md)

T4 remains partial. It requires an authorized, date-matched copy of the FSC-designated SFB inventory or a written FSC designation. The records must identify the locally recognized editions, amendments, effective dates and transition conditions for FY2025 and FY2026 domestic financial reporting and for IFRS S1 and S2 in the first cohort's FY2026 sustainability chapter. [Exact edition evidence requirements](../cases/taiwan/law/edition-verification-requirements.json)

## Taiwan scoped reruns

**Facility change of use** evaluates a hypothetical whole-floor conversion from a C-2 warehouse to a G-2 office in New Taipei. The baseline is **Review required** when the final record is unavailable. In the command below, interim construction consent alone leaves the proposed change **Blocked under assessed rules**. The result and Traditional Chinese brief identify the applicable approval requirement and the simulated evidence. [Source and rule bundle](../cases/investigations/facilities-local-operations-tw-change-use/bundle.json) · [Frozen cases](../cases/investigations/facilities-local-operations-tw-change-use/expected-cases.json)

```sh
python -m wse --company tsmc --workflow facility-change-of-use --variant baseline \
  --inputs '{"permitRecord":"construction-consent"}' --language zh-Hant \
  --brief /tmp/wse-facility-change-zh.md
```

**Assurance evidence fit** evaluates support for one requested Scope 1 assertion. TSMC’s published underlying verification opinion supports its own scoped FY2025 assertion. A request for FY2024 is blocked. UMC’s published DNV opinion uses GHG Protocol inventory criteria, which blocks the requested ISO 14064-1:2018 fit even though the FY2025 amount and assurance level match. The exact site-to-inventory bridge and full engagement terms remain open. A knowledge cutoff before the PDF was inspected still requires review. [Investigation](../cases/investigations/assurance-ethics-tw-evidence-fit/README.md) · [Source and rule bundle](../cases/investigations/assurance-ethics-tw-evidence-fit/bundle.json)

```sh
python -m wse --company tsmc --workflow assurance-evidence-fit --variant underlying \
  --brief /tmp/wse-tsmc-assurance.md
python -m wse --company tsmc --workflow assurance-evidence-fit --variant underlying \
  --inputs '{"period":"fy2024"}' --brief /tmp/wse-tsmc-assurance-fy2024.md
```

## Reporting evidence

| Profile | Supported behavior |
| --- | --- |
| [WSE xBRL-JSON](../adapters/xbrl/README.md) | Offline Arelle validation of the WSE taxonomy. The generic CLI exports a scoped status and rule count with a typed decision axis. The same profile can read that export. |
| [U.S. issued-taxonomy xBRL-JSON](../adapters/issued_reporting/README.md) | Local offline Arelle validation of synthetic annual-reporting evidence against pinned SEC DEI and FASB US GAAP 2025 schemas. Provision the original schema dependencies before validation. |
| [TSMC and UMC Form 20-F Inline XBRL](../adapters/company_ixbrl/README.md) | Taiwan fact reuse verifies and replays selected public facts with `frozen-processor-run`. Explicit offline revalidation uses the original SEC filings, their discoverable taxonomy sets, and the pinned SEC transforms. The Python reader labels extracted evidence from that revalidation `local-processor-run`. |

The company adapter's `provision` command downloads pinned publisher artifacts into a local cache when access and use terms permit. A changed or missing original fails revalidation. The committed extracts retain the evidence from their recorded runs. The `validate` command returns processor diagnostics for a company profile. The `snapshot` command returns its pinned extract. Default company tests exercise replay and negative cases. Set `WSE_COMPANY_IXBRL_CACHE` to also run checks against the cached originals. [Local company validation](../adapters/company_ixbrl/README.md#offline-revalidation)

The profile checks distinguish processor completion, diagnostics, taxonomy resolution, and source identity. Evidence fitting still depends on issuer, reporting boundary, period, currency, version, and knowledge date. The rich JSON assessment and Markdown brief retain the supporting records. The WSE xBRL-JSON export carries its two defined reporting facts. xBRL-CSV, Inline XBRL export, executable XBRL Formula, general calculation-linkbase evaluation, and EDGAR filing compliance are outside the supported profiles. [Reproduction and setup](REPOSITORY_SETUP.md#processor-and-test-modes)

## Alternatives and costs

Only eligible alternatives are ranked. An explicit objective compares selected cost categories with complete comparable amounts in a single currency. Forecast, remediation, delay, and statutory categories have separate identities. The scenario's XBRL cost mapping accepts one matching EUR estimate for a declared scope and horizon, converts it to minor units exactly, and preserves its reporting accuracy separately from estimation uncertainty.

`wse-eval --gdpr-cap` is a separate exact conditional computation in the same binary. The application outcome does not depend on the cap. See the [Article 83 package](../cases/investigations/eu-gdpr-cap/README.md) for its conditions and commands.

## Reproduction and correction

The [benchmark](../research/benchmark/README.md) describes frozen expectations, severities, recorded failures, and how to score a new build. The [proof audit](../engine/check_proofs.py) replays release declarations against frozen definitions. Theorems apply to the identified Lean semantics. Parser, source assessment, evidence mapping, browser, and forecasts have separate checks.

The [operations journal](../operations/README.md) appends detection, containment, impact, correction, replay, and release events. Replaying a decision preserves its original result. A source or evidence change can affect a specific dependency and time window without invalidating unrelated decisions.
