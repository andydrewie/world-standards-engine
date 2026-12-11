# Portfolio intake v1.0

The transfer boundary includes the [author contract](format.md), [intake and mapping](../../wse/portfolio.py), [brief](../../wse/portfolio_brief.py), shared evaluator, record validation and compiled Lean definitions. A contributor supplies two new issuer decisions, evidence references and data-only mappings. Add source and issuer byte hashes to the local case registry after review. The registry is data. The code loads by identifier, without issuer branches. The independent test compares the original and expanded registries and replays both groups through the same code.

The root of an intake has public and issuers subdirectories and a pins.json registry. In an activated checkout run

```sh
python -m wse.portfolio --request '{"id":"2330-tool-review","knowledge":"2026-12-19","action":"2027-01-15","challenge":"none"}' --language zh-Hant --brief /tmp/tool.md --xbrl /tmp/tool/report.json
```

Use --cases with a local registry for a separate experiment. No service accepts file paths. Additional synthetic control evidence may be supplied locally as records in the request, replacing the simulated schedule. Each revision has six mandatory string fields.

```json
{"id":"2330-tool-review","records":[{"entity":"22099131","scope":"2330-tool-review","period":"2027-01-15","unit":"truth","recorded":"2026-12-12","state":"unknown"}]}
```

Observations form one replacement stream. The last visible revision must match all four dimensions. Wrong scope or a withdrawal removes support. Represent opposing claims at the same instant with conflict. Preserve an empty stream as missing. An action date in January 2027 and a cutoff from 12 December through the proposed action are required. Prior assessments remain separate. The CLI is a research tool. No authenticated record ingestion or private file posting is implied.

A public comparison maps exact decimal strings into evidence for a requirement or an applicability guard. Numbers refer to the source period and population. No implicit currency, group, unit or time conversion occurs. Synthetic challenges change the proffered record and retain the published baseline. The control and all mandatory tests reach the executed Lean evaluator as separate propositions. The alternative is a no-commitment hold. When both choices are eligible a preference would require an additional policy. No unobserved cost or benefit is scored. The preserved Lean proofs cover the wire semantics with declared inputs. They cannot guarantee the completeness of that declaration, source accuracy, the numeric mapping or judgment by a practitioner.
