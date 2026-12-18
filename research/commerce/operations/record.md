# Reviewing the AC-8 example

[Research question](README.md) · [Complete input](aligned.json) · [Code](../../../wse/commerce/operations.py) · [Tests](../../../tests/commerce/test_operations.py) · [Sources and qualifications](SOURCES.md)

This internal comparison asks whether a specific claim fits eight authorized, dated records. Its requirements are the research team's invented policy `operations/1`, frozen on 17 December 2026 for a simulated December 15 file. The [agreement](protocol.md) defines the question. The rules below specify the translation to numbers. They implement no statutory, ISO, industry or supplier requirement. The owner roles below describe how an authorized organization could investigate. No engineer, counsel or practitioner has approved these thresholds or reviewed any real case.

## Scope and authority

`example(variant="aligned")` returns a fresh dictionary. The variants in [challenge.csv](challenge.csv) are the supported fixtures. `evaluate(payload, *, subject, effective, known)` returns a dictionary and has no external effects. Call `wse.commerce.wire.decode` on untrusted JSON bytes first. The envelope parser enforces UTF-8, a 2,000,000-byte limit, bounded structure, unique fields and integer numbers. Passing an already parsed dictionary cannot reveal duplicate input fields.

For a repeatable example, run the following from the repository root.

```sh
python3 -B - <<'PY'
from pathlib import Path
from wse.commerce import operations, wire
data = wire.decode(Path("research/commerce/operations/aligned.json").read_bytes())
result = operations.evaluate(data, subject=operations.SUBJECT,
                             effective="2026-12-15", known="2026-12-15")
print(result["status"], result["localGoodCeiling"])
print(result["signals"]["electricity"])
PY
```

The comparison subject must contain exactly `order=PO-800`, `lot=LOT-08`, `product=AC-8`, `site=FAB-1`, `quantity=800`. The fallible commercial declaration asserts local production of the entire lot, a packed-gate footprint per conforming unit, a transport account per load and a procurement floor. The enclosing proposal supplies only the comparison key and dates. The maker of this declaration can differ from a seller. Matching the key cannot authenticate either party or bind a shipment to a buyer. The freight service is a historical leg to a depot in this experiment. It provides no evidence that a proposed export occurred.

- **Outside scope** returns `outside` and no usable evidence if the caller's subject and packet subject differ, the subject differs from the fixed five values, or the declared action date differs from `effective`. The effective date can be changed with a correspondingly rebound file. The experiment uses 15 December. A record for a different lot within a valid packet is excluded on its own.
- **Malformed** input raises `ValueError` before evaluation. Unknown versions, unknown families, missing or extra fields, invalid dates or IDs, wrong types, duplicate record IDs, reversed intervals and impossible observation chronology are examples. A parse failure supplies no substantive result. A missing measurement is represented by omitting its row. A missing review uses `null`.
- **Authorization** must already exist before any source is obtained, transformed, stored or supplied to a reviewer. The test processes structurally valid mock rows marked denied to verify that their values never affect a result. The evaluator still parses and validates them. It provides no access-control perimeter, user authentication or consent process. Withhold unauthorized data upstream.

## Dictionary and date rules

Use exact field sets as shown in [aligned.json](aligned.json). Tokens match `[A-Za-z0-9][A-Za-z0-9_.-]{0,95}`. Principal, control group, source, record, review and declaration identifiers use uppercase and exclude `UNKNOWN`, `NONE`, `NA`, `NULL`, `TBD` and `REDACTED`. Records, reviews and the declaration have distinct IDs. Quantity and other inputs are integers from zero through 10¹² except positive subject quantity and basis points capped at 10,000. Booleans cannot stand in for integers. Intervals are ordered, closed two-element arrays. A precise value uses equal endpoints. Never round a bound inward or convert an unknown quantity to zero.

| Object | Fields | Meaning |
| --- | --- | --- |
| Packet | `version id issuer control subject effective records sensitivity` | Local policy, declaration, issuing principal, ultimate control group, subject, action date, zero to 48 rows, and two hypothetical alternative counts. |
| Sensitivity | `stock subcontract` | Possible completed units from earlier stock or outside production. No support or permission follows from changing either number. |
| Observation | `id issuer control subject claim family` | Source and group, exact lot key, declaration digest, and one of the eight families below. |
| Observation | `start end known through withdrawn access` | Inclusive period, first date available to the reviewer, last usable date, withdrawal visible from this date or null, and approved purpose. |
| Observation | `method unit boundary quality instrument lineage roots values review` | Accounting basis, measurement unit, population, error status, source series, provenance, up to 16 distinct raw references, intervals and reviewed statement. |
| Review | `id by control issued known through withdrawn covers level opinion independent` | Opinion ID, practitioner and group, issue date, knowledge window and withdrawal, digest of the covered statement, level, conclusion and independent status. |

All dates are ISO calendar days `YYYY-MM-DD`, with no ordering within a day. `known` for the call is the information cutoff. Keep `start ≤ end ≤ row.known` and `end ≤ review.issued ≤ review.known`. An opinion can predate the buyer's receipt of the underlying record. A withdrawal date precedes neither item's own availability date. For use, both items must have reached the reviewer by cutoff, with `through ≥ max(effective, known)`. Exclude from the withdrawal day onward. A later correction can alter the retrospective assessment when known, without changing the earlier snapshot. Keep the original, withdrawal and substitute records to replay both dates. The code receives this history from the caller. It stores no archive.

The observation window is 1–31 October 2026 for production, product and attribute assignments. For instruments this means the covered consumption period. A registry confirmation can arrive later. Freight covers 1–24 November 2026. Match the exact window, require the period to have ended by the effective date and reconcile local clock, tariff periods, meter resets, generation vintage and invoice lag before transcription. Never prorate annual totals into those windows solely by days or unit volume.

## Evidence and review controls

For a row to contribute, require `access=buyer-internal`, `boundary=complete-lot`, `quality=bounded` and `lineage=separate`. The purpose owner determines access to both observation and review. The production engineer and data custodian confirm the entire relevant population, all feeds and alternative manufacturing paths. A quality owner needs hard bounds and a documented measurement basis. Sampling, estimates, externally shared sites and weak allocation can leave comparisons unresolved. No exemption applies within this profile.

The claim digest is `wire.sha` over just the packet's `version id issuer control subject effective`. The review digest is `wire.sha({"version":"operations/1","statement":…})`, where the statement includes all observation fields except `review access withdrawn`. These last two are separate current controls. A corrected number or changed lot needs a new covered statement. The shared [wire rules](../../../wse/commerce/wire.py) use SHA-256 on compact UTF-8 JSON with sorted keys. A hash mismatch identifies a stale link. It provides no protection against a party able to rewrite the data and both links. The mock opinions are unsigned.

- Require a nonempty series of `RAW-` references with a nonempty, resolved token after the prefix. Compare both forms to detect a disguised identifier. Exclude intersections of the source, control group, instrument, record ID or roots with the declaration, issuer, control group, order or lot. Ask a records custodian to resolve aliases, undocumented estimates and beneficial control.
- Require independent review marked `independent=true`, `level=reasonable` and `opinion=unmodified` on this exact observation. Exclude a practitioner, group or opinion ID overlapping the claimant or the source of the observation. These strict choices are local research conditions. A real practitioner must assess competence, conflicts, population, materiality, reliance and underlying evidence.
- Compare usable origins across families, including references, series, observation IDs and opinion IDs. If an account shares an input with a production measurement, keep the underlying measurement and withhold the account as separate evidence. When two production families or two accounts reuse a stream, withhold both families. A linked row can therefore cause an entire family to remain unresolved. Multiple reports from one practitioner or group may share errors even where origin IDs differ. There is no claim of statistical independence.

## Direct input map

The method names below are exact local identifiers. In names, `ar5-100` denotes an assumed common 100-year characterization basis using IPCC Fifth Assessment Report global warming potentials. No conversion table or gas-level calculation executes. A reviewer must verify the applied factors and version externally. WTW covers fuel production through operation. RF refers to an added aviation radiative forcing effect. [Source IDs](sources.json) orient the inquiries. All limits, tolerances and units for the invented order come from the [local agreement](protocol.md).

| Family · method · unit | Required values and rule | Who checks what | Background |
| --- | --- | --- | --- |
| `capacity` · `installed-and-available` · `starts-and-bps` | `ratedStarts × utilizationBps / 10,000`. Round down to whole starts. | Production planner verifies rated capacity in the month and maximum fraction allocable to the lot after downtime, changeovers and competing orders. | C1, C5 |
| `materials` · `net-feed` · `g` | `opening + receipts + returns − closing − other`. Divide by 1,000 g per start and round down. | Stores controller reconciles weighed feed, returns and other jobs. Process loss is part of the 1,000 g minimum. Avoid subtracting it twice. | C5 illustrates different manufacturing units. Mass model invented here. |
| `electricity` · `all-sources-meter` · `Wh` | `meter` divided by 12,000 Wh per start, rounded down. | Energy manager reconciles all feeds to the process against submeter maps, on-site sources and independently read invoices. Shared consumption needs defensible full coverage. | E1–E4, M1 |
| `process` · `direct-after-abatement-ar5-100` · `gCO2e` | `emitted` divided by 40 g per start, rounded down. | Process engineer checks gas use, by-products and actual abatement. Withhold this test if any valid process can emit less per start. | G1, C2–C6 |
| `yield` · `accepted-units-ceiling` · `bps` | `goodBps / 10,000` caps accepted units per start. Round goods down. | Quality lead checks test records, rework and one-good-per-start assumption. Distinguish yield from utilization. | Synthetic engineering constraint only |
| `product` · `packed-gate-mass-ar5-100` · `gCO2e-per-unit` | `intensity` within [7,350, 7,650]. | Product analyst checks one conforming packed unit, cradle-to-gate, mass attribution for shared stages, complete upstream coverage, exclusions and factor vintage. | G4, I4, P1–P2 |
| `freight` · `carrier-wtw-no-rf-ar5-100` · `gCO2e-per-load` | `allocated` within [210,000, 230,000]. | Transport buyer checks a separate 1,000 kg packed consignment, gate to depot, all agreed operations and carrier allocation. The figure excludes extra aviation RF. | F4, F9, I5, U1–U3 |
| `renewable` · `retired-matched-attributes` · `MWh` | `retired` at least 12. | Procurement lead checks whole one-MWh retirements across the complete registry population. Confirm exclusive assignment for the correct market, period and user. | G2, E2–E3 |

An integer just below a threshold can change a comparison. This requires that much measurement precision. If a scale reports to the nearest kilogram, a claimed 999,999 g ceiling deserves immediate challenge. Bounds on differences use the opposite endpoint for subtracted values. Their independent worst cases may be unattainable together. This makes the test incomplete for physical feasibility. A strictly negative net balance signals a reconciliation problem. Clamp a negative lower endpoint to zero when nonnegative possibilities remain.

## Reading a result

Each family in `signals` reports a state, reason code `why`, contributing observation and opinion IDs, exclusion categories, linked families, interval and unit. A production input can be `available` even when, combined with another input, it produces a shortfall. For each same-family input field, disjoint active observations give `conflict` with no combined value. When they overlap, preserve the most cautious lower endpoint of the production ceilings and apply the upper ceiling possible within every applicable interval. For accounts, `interval` spans all observations. The common part `commonInterval` tests strict impossibility. Only containment of the full span can support an account. Never average discrepancies away. See the [adverse repeat examples](corrections.md).

The top-level `evidence` is the sorted union of admitted IDs, including conflicting records. `tensions` localizes independent breaches and binding shortfalls. `localGoodCeiling` is a range of upper limits, never a production count or confidence interval. With no usable resource ceiling it is normally null. A zero yield ceiling alone caps output at zero. If yield is missing, grant the most optimistic one-good-per-start ceiling when testing impossibility. Keep full support unavailable.

| Result | Rule and next action |
| --- | --- |
| `conflict` | Any surviving strict shortfall, inconsistent observation or disjoint account takes precedence. Ask the named owners to reconcile that specific claim, including possible stock, outside work and errors. An unrelated missing record cannot erase it. |
| `open` | A missing input, uncertain basis or range crossing a limit prevents full support. Obtain the excluded or missing records and reassess. |
| `supported` | All eight comparisons survive the stated assumptions and uncertainty. Actual production, sale, shipment, destination and performance remain unverified. |
| `outside` | The comparison cannot be applied to the presented subject or date. Select a supported scope before any interpretation. |

`alternativeSupply.minimumElsewhere` is the smallest gap between 800 and the optimistic local ceiling, clipped at zero. `residualGap` subtracts the two hypothetical alternative sources, also clipped at zero. Both remain null without a ceiling. A zero gap in this sensitivity cannot authenticate stock or authorize substitution. Compare contracts, lot traceability, external capacity, purchase rights and origin restrictions before changing the declaration.

`ablations` retains the question while omitting all observations (`baseline`), retaining a single family (`alone`), omitting one family (`without`) or withdrawing the required reviews (`withoutAssurance`). Eligibility is fixed on the original file. Literally deleting a linked row can change another family's eligibility. The [648-case study](study.py) checks literal removal on the constructed distinct-origin grid, where the two methods agree. No count is a probability.

For any returned status `advisoryOnly` is true and `approve execute publish authorize` are all false. The module never creates a statutory block, releases an existing block, grants an export or payment decision, or transmits records. Its only appropriate use here is an internal evidence challenge.
