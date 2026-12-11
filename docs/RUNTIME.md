# Runtime contracts

The assessment bridge is in [wse/service.py](../wse/service.py). The shared [record schemas](../schemas/records-v1.json) describe rule, source, interpretation, evidence, cost, scenario, and decision records. A scenario selects the proposed alternative and declares its material omissions, profiles, action date, and knowledge date. A source reference identifies a specific edition. The evaluator input and executable are identified by separate SHA-256 values.

## Evaluation and evidence

`wse-eval` executes the four-valued predicate language in [Semantics.lean](../engine/Wse/Semantics.lean). Known false applicability can settle a finding even if unrelated evidence is missing. Exceptions are explicit predicate terms. Each rule distinguishes applicability evidence, requirement evidence, interpretation review, and the evaluated requirement. The result retains the assessed scope, findings, versioned links, and research review status.

For the proposed alternative, an established blocking constraint gives **Blocked under assessed rules**. A material omission or unresolved applicable evaluation gives **Review required**. An unmet condition gives **Conditional**. The remaining modeled case is **Ready within assessed scope**. A separately named narrower question has its own coverage. The caller validates which registered profiles answer each question. The raw executable takes its scope from the supplied question and inputs. A narrower question still carries a coverage gap when its date precedes the pinned edition and an earlier edition remains unassessed.

The release example connects the BOM product, revision, firmware version, and SHA-256 to the exact proposed configuration. The XBRL assertion supplies entity, instant, and revision. A fictional approval sidecar adds the supplier identity, applicability date, review state, digest of the same report, and fact ID. A missing artifact, wrong time, or wrong version leaves the relevant conclusion unresolved. The fixtures are fictional and contain no authenticated company evidence.

The WSE xBRL-JSON profile uses Arelle in offline validation mode. An invalid concept, type, unit, period, typed dimension, unresolved taxonomy, or inconsistent duplicate fails ingestion. The decision report carries a typed decision axis and can be re-imported. Inline XBRL, xBRL-CSV, and executable XBRL Formula are future capabilities.

## Alternatives and costs

Only eligible alternatives are ranked. An explicit objective compares selected cost categories with complete comparable amounts in a single currency. Forecast, remediation, delay, and statutory categories have separate identities. The scenario's XBRL cost mapping accepts one matching EUR estimate for a declared scope and horizon, converts it to minor units exactly, and preserves its reporting accuracy separately from estimation uncertainty.

`wse-eval --gdpr-cap` is a separate exact conditional computation in the same binary. The application outcome does not depend on the cap. See the [Article 83 package](../cases/investigations/eu-gdpr-cap/README.md) for its conditions and commands.

## Reproduction and correction

The [benchmark](../research/benchmark/README.md) describes frozen expectations, severities, recorded failures, and how to score a new build. The [proof audit](../engine/check_proofs.py) replays release declarations against frozen definitions. Theorems apply to the identified Lean semantics. Parser, source assessment, evidence mapping, browser, and forecasts have separate checks.

The [operations journal](../operations/README.md) appends detection, containment, impact, correction, replay, and release events. Replaying a decision preserves its original result. A source or evidence change can affect a specific dependency and time window without invalidating unrelated decisions.
