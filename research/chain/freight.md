# Would a faster shipment justify its cost and emissions?

**In the fictional bid, air freight saves 20 days, adds US$4,500 and increases modeled transport emissions by 4,590 kg CO₂e.** Before paying for speed, confirm the delivery deadline and how much a delay would cost. The added charge works out to US$225 per day saved. A contract restriction, buyer approval or carbon budget needs a separate check.

This exercise compares one tonne of packed electronics. The manufacturer, routes, duration, prices and intensities are assumptions. The results describe no actual Apple shipment, carrier, order or product footprint.

## Trace the shipment

The [GHG Protocol distance method](https://ghgprotocol.org/sites/default/files/2022-12/Chapter4.pdf#page=13), formula 4.6 on printed p. 61, sums transport legs. For each leg multiply the packed mass in kg by distance in km and intensity in g CO₂e per tonne-km. Divide by 1,000,000 to convert kg of freight to tonnes and g of emissions to kg. Maintain the same gross mass, including packaging and pallets, on every leg. Use the stated common fuel-cycle boundary for both routes.

| Alternative | Road to terminal | Main leg | Road to destination | Total kg CO₂e | Days | Shipment price |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Current | 150 km × 100 | Sea 10,000 km × 20 | 50 km × 100 | 220 | 24 | US$900 |
| Proposed | 75 km × 100 | Air 8,000 km × 600 | 25 km × 100 | 4,810 | 4 | US$5,400 |

The illustrative intensities include upstream fuel production and vehicle operation, with no additional aviation multiplier. Check actual legs, freight documents, route-specific energy data, loading, coverage of empty journeys, factor sources and methods. Confirm how storage, terminal handling and repositioning are treated. The calculation adds no unlisted transfers, hubs or empty mileage. Compare routes with equivalent start and end points. A split shipment or changed load needs its own calculation.

**Who bought the transport?** The same outbound route can have different consequences for the reporting company. Under [Chapter 4, pp. 49–50](https://ghgprotocol.org/sites/default/files/2022-12/Chapter4.pdf), third-party outbound transport the company buys belongs in category 4. [Chapter 9, p. 102](https://ghgprotocol.org/sites/default/files/2022-12/Chapter9.pdf) covers qualifying distribution after sale outside company ownership or control, excluding services the company bought. Transport from tier 2 to tier 1 can already be counted in the reporting company's purchased goods. Check the contract, purchaser, sale point, asset control and earlier allocations before assigning a category or adding emissions to an inventory.

## How much does the factor choice matter?

A **separate UK-bound sensitivity** starts at the dispatch terminal. Assume 10,000 km on a container ship or 8,000 km on a long-haul flight to the UK, then 100 km on a UK truck in either case. For one packed tonne, the [UK government's 2026 full set v1](https://www.gov.uk/government/publications/greenhouse-gas-reporting-conversion-factors-2026) gives the following factor inputs. Both source columns use kg CO₂e per tonne-km. Add them and multiply by 1,000 for the WSE input. Use each factor once.

| Freight class | Freighting goods | WTT- delivery vehs & freight | Combined g CO₂e per tonne-km |
| --- | ---: | ---: | ---: |
| Average non-refrigerated diesel HGV, average laden | D63 · 0.10356 | D58 · 0.02359 | 127.15 |
| Container ship, 8,000+ TEU | E153 · 0.01266 | E148 · 0.00287 | 15.53 |
| Long-haul air to/from UK, with radiative forcing | D100 · 0.89939 | D95 · 0.13516 | 1,034.55 |
| Same air class, without radiative forcing | H100 · 0.53130 | E95 · 0.13516 | 666.46 |

Sea plus road yields **168.015 kg CO₂e**. Air plus road yields **8,289.115 kg** with radiative forcing or **5,344.395 kg** without. The corresponding differences are **+8,121.1 kg** and **+5,176.38 kg**. These decimals reproduce the arithmetic. Real shipment accuracy depends on the factors and distances. The workbook recommends including the indirect aviation effects and describes uncertainty in their magnitude. Record the chosen treatment explicitly. Do not add a second multiplier to a factor that includes it.

The UK release describes UK use. Recheck suitability for any other geography. Its July correction concerns missing car and hotel data represented as zero in a separate flat file. The full workbook used here was unchanged.

## Replay and review boundaries

[Python arithmetic](../../wse/freight.py) checks a shared basis label, one currency (USD or TWD), and 1–64 explicit legs per route. Enter mass, km, whole-shipment cost and intensity as nonnegative decimal strings up to 16 whole and six fractional digits. Mass and distance must be positive. Enter durations as nonnegative whole days. An explicit null intensity leaves that route's total and the emissions difference unknown. It preserves the other route, cost and time comparisons. A stated zero remains zero. The reviewer must justify the factor, common basis and lane comparability.

The result reports proposed minus current for emissions and cost. Days saved equal current minus proposed. No ranking, assurance, approval or automatic Scope 3 classification follows. A product life-cycle estimate may already include distribution. Adding this shipment to a product figure requires a reconciled unit, allocation and replacement of any overlapping transport estimate.

Run `python -m unittest tests.scope.test_freight` in the project environment for both examples and adverse controls.

The [source register](freight-sources.json) holds SHA-256 hashes of public response bodies acquired 12 December 2026 UTC. GHG Protocol chapter months follow the [publisher index](https://ghgprotocol.org/scope-3-calculation-guidance-2). The UK workbook date is the publication date and the UK web page date is the last update. The page can change. Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). GHG Protocol material remains subject to its publisher's rights. The research references the originals without bundling them. Practitioner review remains open.

**中文摘要。** 假設同一批含包材的電子產品重一公噸。海運改空運可提早 20 天，整批多付 4,500 美元，運輸排放估計增加 4,590 公斤二氧化碳當量。這是虛構情境。排放係數缺漏時，該路線總量及差額均保留未知，仍可比較成本和天數。先核對貨運契約、服務採購方、銷售時點、各段距離、係數範圍及是否已列入產品足跡，再決定如何申報。
