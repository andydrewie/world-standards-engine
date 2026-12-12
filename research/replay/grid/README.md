# Can a growing site use more electricity and report fewer tonnes?

Yes, within a defined accounting boundary. Consider a **hypothetical** Taiwan site buying all its electricity from the public electricity retailer. Hold the site, purchase channel and accounting scope fixed. Meet the full load in each scenario. Only the annual factors below are observed. No company's electricity, production, avoided emissions or cost savings are inferred.

| Year and case | Assumed purchases | Published factor | Allocated electricity emissions | Change from 2023 |
| --- | ---: | ---: | ---: | ---: |
| 2023 reference | 100,000 MWh | 0.494 | 49,400 tCO₂e | — |
| 2024 +3% | 103,000 MWh | 0.474 | 48,822 tCO₂e | −578 tCO₂e |
| 2024 +10% | 110,000 MWh | 0.474 | 52,140 tCO₂e | +2,740 tCO₂e |

One kg CO₂e/kWh equals one tCO₂e/MWh. Multiply MWh by the matching factor. At these published values the equality point is a load ratio of 494/474, about 4.2194% growth. At 10% growth the site would need a comparable factor strictly below 49,400/110,000 to reduce total tonnes. That target gives procurement a measurable question while preserving the service requirement. An annual factor cannot show that a particular procurement choice delivers it.

## Which factor could a reviewer use?

Source and attribution under [Government Data Open License v1.0](https://data.gov.tw/license) — Taiwan Ministry of Economic Affairs, Energy Administration (經濟部能源署), **電力排碳係數**, page 1 of each linked issue. WSE transcribed the numbers and prepared the examples. The formula divides emissions associated with wholesale supply to the public retailer, less the amount assigned to line losses, by public retailer sales. The 2023 and 2024 notes cover indirect fuel combustion emissions allocated to purchases and use of that supply. The 2023 note 2 specifically excludes direct and wheeled green electricity from renewable suppliers.

| Consumption year | Official page date, Taiwan | Factor and use |
| --- | --- | --- |
| [112年度 (2023)](https://www.moeaea.gov.tw/ecw/populace/content/ContentDesc.aspx?menu_id=26391) | 2024-04-26 | 0.494 on that purchase boundary |
| [113年度 (2024)](https://www.moeaea.gov.tw/ecw/populace/content/ContentDesc.aspx?menu_id=26678) | 2025-04-14 | 0.474 on that purchase boundary |
| [114年度 (2025)](https://www.moeaea.gov.tw/ecw/populace/content/ContentDesc.aspx?menu_id=27028) | 2026-06-02 | 0.467 aggregate for regulatory oversight. Note 2 assigns 0.466 to 表燈營業、低壓電力、高壓電力、特高壓電力. Note 3 assigns 0.471 to 表燈非營業、包燈. |

For 2025 require dated tariff evidence from each meter's bill. Leave unknown classes unresolved. The [annual energy indicators](https://data.gov.tw/dataset/8308) confirm all three headlines and omit that tariff distinction. A time series crossing the split needs a documented population reconciliation.

Use the later year's number only from its supported public date. Each annual page's DC.Date agrees with DC.Coverage.t.min. The 2024 issue PDF was created on 2025-04-11, three days before the page date. All three content panels show an update on 2026-09-09. The page dates are day-end publication proxies. A time-stamped archive would be needed to demonstrate the exact historical bytes or an earlier release. For an earlier decision, a future factor can only be a separately labeled assumption.

## Where the inference stops

- **Inventory.** These factors describe public retailer sales. A location-based grid factor requires the relevant geographical generation and consumption boundary. A market-based claim requires qualifying instruments and supply data. Check uniqueness, retirement, period, market and the treatment of uncovered consumption. See [GHG Protocol Scope 2 Guidance](https://ghgprotocol.org/scope-2-guidance), tables 4.1, 6.2, 6.3 and 7.1.
- **Physical impact.** To estimate incremental tonnes, compare generation and dispatch with and without the change, matched by time and location. To attribute new supply, establish what capacity the intervention caused. Accounting eligibility alone leaves both questions open (§11.3).
- **Reliability and value.** Request interval loads, peak MW, firm interconnection and supply capacity, outage and backup tests, tariff schedules and contract costs. Compare options delivering the same output, timing and resilience. No annual MWh total establishes continuous delivery.

[Factor receipts](factors.json) contain the URLs, exact file digests, timestamps, license notice and mappings. [Guidance receipts](guidance.json) identify the technical reference and correction. To challenge a number, fetch each PDF, check SHA-256, and compare page 1 including the notes with the matching year. Verify the dated metadata and linked file on the agency page separately. Dynamic HTML and rolling CSV files can change. Preserve the previous receipts and review changed content before updating a replay.
