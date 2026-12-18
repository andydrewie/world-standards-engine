# Can this line have made all 800 units?

**A meter can challenge an operating claim only when the buyer knows what it measured and what the process requires.** In this fictional file, the meter allows at most 11,988 kWh. The plant needs at least 12 kWh per start. With at most 80% accepted, 999 starts yield at most **799 units**. Ask the production planner for the meter reconciliation, acceptance log and records of opening stock or subcontract work. A single stored or subcontracted unit could explain how the seller supplied 800. The statement that the plant made all 800 that month would still need correction or new evidence.

[繁體中文指南](README.zh-Hant.md) · [Input and decision rules](record.md) · [Primary sources](SOURCES.md) · [Typed example](aligned.json) · [Results](results.json) · [Corrections](corrections.md)

**VI · Carbon and operational cross-verification** · 17 December 2026 · WSE private research · `operations/1`. All companies, transactions, readings, instrument assignments and opinions in the executable cases are invented. The real references below supply context or public factor checks. No check identifies a party, factory, actual itinerary, crime, intent or moral character. None can clear an existing hold or authorize action.

## What the evidence can change

An order can name a site, quantity and delivery date without establishing production. Separate four questions.

| Commercial representation | Independent evidence worth requesting, with permission | What remains uncertain even with a match |
| --- | --- | --- |
| The site made 800 accepted AC-8 assemblies in October. | Line calendar and bottleneck, net input balance, complete electricity meters, process gas records and independently bounded accepted yield. | The work may have served other orders. Meeting an upper limit cannot establish actual production. |
| One packed assembly carries 7.35–7.65 kg CO₂e through the factory gate. | A study for that product revision, unit, plant and period, with upstream factors, allocation, packaging and review scope. | A footprint calculated from the same meters is a second accounting view of those inputs. |
| The November transport service accounts for 210–230 kg CO₂e for the consignment. | Carrier activity and loading records, fuel or electricity data, allocation, leg coverage and independently reviewed boundary. | Neither the actual route nor proof of delivery follows from the scalar. |
| At least 12 MWh of eligible renewable attributes were retired for the operation. | Complete serial register, holder, market, vintage, beneficiary and cancellation or retirement confirmation. | Physical consumption, grid origin and the effect on future generation remain separate questions. |

A report can be independent of the buyer's **declaration** while sharing a meter, estimation model, reviewer or owner with other reports. Ask who collected the observations and which records they use. A second signature on the same calculation supplies no second observation. The evaluator requires a reviewed, authorized basis and checks supplied links. It cannot discover concealed links or authenticate a reviewer.

## A counterexample to inferring the route

The inherited [calculator](../../../wse/freight.py) takes a route as an input. For unchanged packed mass in kilograms, each leg contributes mass × kilometres × grams CO₂e per tonne-km ÷ 1,000,000 in kg CO₂e. Its [original illustration](../../chain/freight.md) gives 220 kg for road–sea–road, 4,810 kg for road–air–road, and a 4,590 kg increase. If the proposed route lacks a leg factor, its total and the emissions difference remain unknown. The current total, cost and time comparisons remain available.

Now keep one tonne, price and days fixed. These two different lists of legs produce identical calculator output.

| Fictional legs | Arithmetic in g CO₂e for the tonne | Total |
| --- | --- | ---: |
| 150 km road, 10,000 km sea, 50 km road | 150 × 100 + 10,000 × 20 + 50 × 100 | 220 kg |
| 2,200 km road | 2,200 × 100 | 220 kg |

A second collision uses [UK government factors](SOURCES.md#uk-freight-reproduction) at their published five-decimal precision. For one tonne, 12,715 km by container ship × 0.01553 kg per tonne-km and 1,553 km by truck × 0.12715 both give **197.46395 kg**. The distances are constructed algebraically. No claim is made that the two paths connect the same cities. For any positive pair of factors an unconstrained distance can offset their ratio. Even identical modes, mass and distance can describe different routes. Identifying a route needs separate transport events, contracts and custody records.

Changing the accounting method can have a much larger effect than a reporting tolerance. Holding the UK example's 8,000 km air leg, 10,000 km sea alternative and common 100 km truck leg fixed gives an air-minus-sea difference of **8,121.10 kg** with the aviation effect included and **5,176.38 kg** without. Neither calculation measures the actual aircraft. A mismatched method should trigger a reconciliation.

## The production calculation

One fresh start can supply at most one good assembly. The commercial claim excludes old stock, incoming work in progress, outside production and unrecorded feeds. These are specific premises to challenge. In the matched fixture the physical bounds come from five families.

| Bound | Inputs and units | Consequence |
| --- | --- | --- |
| Capacity | 1,250 rated starts × 8,000 / 10,000 available on the bottleneck | At most 1,000 whole starts |
| Materials | 100 kg opening + 1,000 kg receipts + 0 kg returns − 50 kg closing − 50 kg other uses | At least 1 kg net input per start allows at most 1,000 starts |
| Metered electricity | 12,000–12,200 kWh over all feeds | At least 12 kWh per start allows a ceiling between 1,000 and 1,016 starts |
| Direct emissions | 40–42 kg CO₂e for the named process after abatement | At least 40 g per start allows a ceiling between 1,000 and 1,050 starts |
| Yield | At most 8,000 accepted units per 10,000 starts | The binding 1,000 starts allow at most 800 accepted assemblies |

The resource minima are **invented engineering premises**, deliberately simple enough to audit. Treat them as unavailable if there is no defensible lower bound for every applicable process, technology and abatement configuration. Industry averages, expected utilization, average yield, annual process emissions and nameplate estimates cannot establish those minima. The direct-emissions comparison is particularly fragile. Cleaner power, fuel changes, abatement, maintenance, different gases or a new process can change the relationship to throughput. Physical kWh and direct process emissions have different boundaries.

Integer ceilings use floor division at each discrete stage. Each eligible resource permits at most `s_i` starts. The accepted-yield ceiling `y` is in basis points.

```text
possible fresh goods ≤ floor(minimum(s_i) × y / 10,000)
minimum possible outside contribution = max(0, 800 − upper ceiling)
```

The evaluator propagates both endpoints of each interval. A strict upper shortfall gives a **conditional conflict**. If the range of ceilings straddles the requirement, the result stays **open**. Even a lower endpoint of 800 concerns a ceiling, never an assertion that 800 actually passed inspection. This is a necessary-condition screen. Timing constraints, linked inputs and mutually incompatible resource maxima can reduce feasible output further.

The synthetic bill of materials assumes a 1 kg assembly and an additional 250 g of packaging per shipped item. It allows 200 kg of process waste or rejects in the exact 1,000-start example. Reconcile scrap, recycling, opening and closing work in progress, other orders and all transfers. Count a return once. The separate 200 kg of packaging brings the shipment to 1 tonne. A die count, wafer area, finished assembly and packed kilogram need a documented conversion at each transition.

## Controlled comparison

The [test agreement](protocol.md) and [31 named expectations](challenge.csv) preceded the candidate. The evaluator produced **2 supported, 12 conflict and 17 open**, with 31/31 matching and replaying. They include a correction, a shared meter, reused data, a deliberate conflict, wrong method, wrong unit, unauthorized and stale records. Three further challenges found unsupported positives in the first code version. [The correction log](corrections.md) preserves those findings.

The second experiment holds commercial declarations fixed. It crosses available starts of 799, 999 or 1,001 for each of four resource families, two yield limits and four accounting conditions. That is 3⁴ × 2 × 4 = **648** dossiers. The last factor selects either no accounting discrepancy or exactly one discrepancy in product, freight or renewable attributes. [Independent integer witnesses](study.py) enumerate possible starts under the selected ceilings. This closed grid intentionally overrepresents shortfalls.

| Evidence family | Tensions with this family alone | Additional tensions in displayed order | Tensions after adding it | Tensions without it, all others held | Lost on removal from full file |
| --- | ---: | ---: | ---: | ---: | ---: |
| Capacity and utilization | 216 | 216 | 216 | 621 | 10 |
| Material balance | 216 | 144 | 360 | 621 | 10 |
| Electricity | 216 | 96 | 456 | 621 | 10 |
| Direct process emissions | 216 | 64 | 520 | 621 | 10 |
| Yield | 0 | 60 | 580 | 616 | 15 |
| Product footprint | 162 | 17 | 597 | 614 | 17 |
| Freight | 162 | 17 | 614 | 614 | 17 |
| Retired attributes | 162 | 17 | 631 | 614 | 17 |

Each column counts files out of 648. The empty file leaves all 648 open. A family can rule out one necessary condition while others are missing. A missing family always prevents complete support in this fixed review. Withholding all independent reviews leaves 648 open by design. Assurance is a control on admissibility and supplies no additional measurement.

**What changed.** Electricity and process emissions each reveal ten discrepancies the other seven families miss. Yield has no discriminatory power alone in this grid. It changes 15 outcomes when added last. The 17 discrepancies recovered by each accounting comparison concern the stated account only. No such comparison identifies a physical shipment. Incremental counts depend on order and overlap. Adding the individual counts would count the same file repeatedly.

**No demonstrated advantage over a careful checklist.** A reviewer could require 1,000 starts at the 80% cap or 800 at 100%, check every independent limit, and compare the three accounts separately. That mechanical checklist matched the evaluator on all 648 files. The reference used the generating coordinates directly, so this compares decision logic under correctly translated inputs. Both were authored in the same research exercise. It measures neither data-entry work nor the accuracy of a human reviewer. Applying the evaluator to the transaction alone gives no independent evidence.

The complete comparison found 631/631 constructed tensions, with 0/17 false alarms on feasible controls and 17/17 supported controls. There were 0/17 definitive answers on the named cases requiring uncertainty. [Saved results](results.json) include 16,848 comparisons across 26 views and 11,016 fresh input replays that remove all but one family, remove one family or remove all opinions. Views of the same file are dependent. These numbers are finite tests of the declared model. They do not estimate real commercial performance.

## When the bounds fail

A [separate experiment](meters.md) challenged the measurement premise after the initial grid. The two known physical cases consume 12,000 and 11,988 kWh. Moving the indicated value by −24, −12, 0, +12 or +24 kWh while allowing ±24 kWh keeps the truth within each range. The interval approach gave **one supported result, one conflict and eight open results**. The point-only shortcut falsely challenged two of the five feasible cases and missed two of the five shortfalls. An open result requests evidence and still fails to detect a shortfall conclusively in four of five cases.

The outcome reversed under an undisclosed ±100 kWh systematic bias. Both deliberately false ±24 kWh bounds produced a wrong physical judgment, **one false reassurance and one false challenge**. The arithmetic still followed the bad inputs. Removing the quality premise reopened both. [All readings and results](meters.json) show why two nominally reviewed records cannot substitute for independent calibration, phase coverage, a balance against utility bills and direct inspection of the complete population.

A separate electricity example gives 4,200 kg CO₂e for both 12,000 kWh × 0.35 kg/kWh and 14,000 kWh × 0.30 kg/kWh. If every kWh of the first case carries eligible zero-rate contractual attributes, its modeled market-based figure is zero with the meter still reading 12,000 kWh. All factors in this example are hypothetical. None permits inverse identification.

## Reproduce on a local checkout

Python 3.12 standard library. Run from the repository root. These commands use only synthetic cases and local reference data.

```sh
python3 -B -m unittest tests.commerce.test_operations tests.scope.test_freight
python3 -B -m research.commerce.operations.study --check
python3 -B -m research.commerce.operations.meters
```

To inspect the shortfall and the effect of dropping yield, run

```sh
python3 -B - <<'PY'
from wse.commerce.operations import DAY, SUBJECT, evaluate, example
r = evaluate(example("tension"), subject=SUBJECT, effective=DAY, known=DAY)
print(r["status"], r["localGoodCeiling"], r["alternativeSupply"])
print(r["ablations"]["without"]["yield"])
PY
```

The [record guide](record.md) specifies valid inputs, the deliberate scope limits and the review owner for each comparison. The [optional workbook check](SOURCES.md#uk-freight-reproduction) uses a separately obtained publisher file. No script fetches evidence, contacts anyone or submits a transaction.

For an authorized field evaluation, first document the process limits and all alternative supply paths with a plant engineer. Keep calibration, carrier, registry and stock evidence under separate custodians. Freeze a blinded comparison with a competent reviewer using the same inputs, adjudicate disputed readings independently and count time spent obtaining evidence. Stop any proposed reliance when permissions, provenance or measurement quality fail. No field trial, legal adoption review, external practitioner sign-off or production authorization occurred here.
