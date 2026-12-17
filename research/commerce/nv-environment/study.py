"""Reproduce the environmental evidence study. Local research, no production decision path."""
import argparse
from collections import Counter
import csv
from decimal import Decimal as D
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def records(filename):
    with (HERE / filename).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def read(filename):
    return json.loads((HERE / filename).read_text(encoding="utf-8"))


def ratio(numerator, denominator):
    return str((D(numerator) / D(denominator)).quantize(D("0.0001")))


def growth(current, previous):
    return ratio((current - previous) * 100, previous)


def reconcile():
    data = {(int(row["edition"]), int(row["period"])): {k: int(v) for k, v in row.items()}
            for row in records("inventory.csv")}
    checks = []
    annual = []
    for (year, period), r in data.items():
        component_sum = sum(r[f"c{i}"] for i in range(1, 9))
        energy = r["nonrenewable_mwh"] + r["renewable_mwh"]
        coverage = ratio(r["renewable_mwh"] * 100, energy)
        checks.append({"edition": year, "period": period, "category_sum": component_sum,
                       "reported_less_sum": r["scope3_reported"] - component_sum,
                       "electricity_mwh": energy, "calculated_pct": coverage,
                       "rounded_pct_matches": r["matched_pct"] == round(D(coverage))})
        if year == period:
            annual.append({"period": period, "electricity_mwh": energy,
                           "scope2_location_less_market": r["scope2_location"] - r["scope2_market"],
                           "scope3_c1_share_pct": ratio(r["c1"] * 100, r["scope3_reported"])})
    first, restated = data[2023, 2023], data[2024, 2023]
    revision = {k: restated[k] - first[k] for k in ("c1", "c2", "c6", "scope3_reported")}
    changes = {"FY23_category1_revision_pct": growth(restated["c1"], first["c1"]),
               "FY24_category1_vs_original23_pct": growth(data[2024, 2024]["c1"], first["c1"]),
               "FY24_category1_vs_recast23_pct": growth(data[2024, 2024]["c1"], restated["c1"]),
               "FY26_category1_vs25_pct": growth(data[2026, 2026]["c1"], data[2025, 2025]["c1"]),
               "FY26_electricity_vs25_pct": growth(annual[-1]["electricity_mwh"], annual[-2]["electricity_mwh"]),
               "FY26_location_vs25_pct": growth(data[2026, 2026]["scope2_location"],
                                                data[2025, 2025]["scope2_location"])}
    return {"reconciliation": checks, "own_year": annual, "FY23_revision": revision, "changes": changes}


def physical_comparisons(p):
    a, b = (p["products"][name] for name in ("H100", "B200"))
    low, high = (v["board_kg_co2e"] for v in (a, b))
    raw = D(high) / low
    intensity = D(b["grams_per_exaflop"]) / D(a["grams_per_exaflop"])
    theoretical = D(b["fp16_pflops"]) / a["fp16_pflops"]
    s = p["sensitivity"]
    stress = s["pcf_fractional_stress_pct"]
    per_work = {t: growth(raw / (theoretical * D(t)), 1) for t in s["relative_effective_time"]}
    # Rates are quoted per exaflop of lifetime work. At listed PFLOPS and 365 days/year:
    theoretical_years = {
        name: ratio(pc["board_kg_co2e"] * 10**6,
                    D(pc["grams_per_exaflop"]) * pc["fp16_pflops"] * 365 * 86400)
        for name, pc in p["products"].items()}
    pcf = {"board_delta_kg": high - low,
           "implied_constant_listed_throughput_years": theoretical_years, "board_change_pct": growth(high, low),
           "reported_per_work_change_pct": growth(intensity, 1),
           "relative_lifetime_work_implied_by_rounded_values": ratio(raw, intensity),
           "break_even_relative_lifetime_work": ratio(high, low),
           "break_even_relative_effective_time_at_listed_peak": ratio(raw, theoretical),
           "per_work_change_pct_at_relative_effective_time": per_work,
           "stress_break_even_range": [ratio(high * (100 - stress), low * (100 + stress)),
                                        ratio(high * (100 + stress), low * (100 - stress))],
           "component_delta_kg": {k: b[k] - a[k] for k in ("memory_kg", "ic_kg", "thermal_kg")}}
    factors = p["epa_rates"]["factors"]
    spend = s["spend_2022_usd"]
    rates = {k: [str((D(v) * spend / 1000).normalize().quantize(D("0.001"))) for v in row]
             for k, row in factors.items()}
    changed = D(factors["334413"][2]) * spend * (100 + s["fixed_quantity_price_rise_pct"]) / 100000
    wafer = p["wafer_examples"]
    return {"baseboards": pcf, "tco2e_per_example_spend": rates,
            "semiconductor_constant_quantity_repriced_tco2e": str(changed),
            "TSMC_N3_to_N16_90_per_wafer_ratio": ratio(wafer["N3"], wafer["N16-N90"])}


def paired_cohorts(p):
    """Two hypothetical cohorts. Keep the purchase and use calculations separate."""
    assumptions = p["toy_cohorts"]
    spend_factor = D(p["epa_rates"]["factors"][assumptions["sector"]][2])
    grid_factor = D(assumptions["kg_per_kwh"])
    cases = []
    for q in assumptions["alternatives"]:
        spend = q["count"] * q["purchase_usd_per_unit"]
        kwh = D(q["count"] * q["lifetime_hours"] * assumptions["operating_watts"]) / 1000
        cases.append({"count": q["count"], "purchase_usd": spend,
                      "purchase_tco2e": str(spend_factor * spend / 1000),
                      "lifetime_kwh": str(kwh), "use_tco2e": str(kwh * grid_factor / 1000)})
    return cases


def case_inputs(r, condition):
    """Pass admitted fields only. Public, denied and inaccessible records contain no meter value."""
    if condition == "B":
        return {"status": "no-site-packet", "count": None, "claim": None}
    q = r[f"{condition}_quality"]
    info = {"status": q, "count": r["documented_count"], "claim": r["devices_claimed"]}
    if q != "admitted":
        return info
    return dict(info, meter=r["meter_kwh"], error=r["error_kwh"], hours=r["hours"],
                minimum=r["minimum_w"], aux=r[f"{condition}_aux_max"], other=r[f"{condition}_other_min"])


def meter(info, error_multiple=1, minimum_pct=100):
    if info["status"] != "admitted":
        return info["status"]
    if info["aux"] is None:
        return "unbounded-feed"
    if info["minimum"] is None:
        return "unknown-load-floor"
    usable = info["meter"] + error_multiple * info["error"] + info["aux"] - info["other"]
    needed = info["claim"] * info["hours"] * info["minimum"] * minimum_pct
    return "tension" if usable * 100000 < needed else "no-exclusion"


def conventional(info):
    """Same admitted inputs, independent spreadsheet-style check in decimal kilowatt hours."""
    if info["status"] != "admitted" or info["aux"] is None or info["minimum"] is None:
        return False
    return D(info["claim"]) * info["hours"] * info["minimum"] / 1000 + info["other"] > (
        info["meter"] + info["aux"] + info["error"])


def actual(r):
    return r["truth_active"] < r["devices_claimed"]


def score(cases, hits):
    truth = {r["id"] for r in cases if actual(r)}
    all_ids = {r["id"] for r in cases}
    return {"exceptions": sorted(hits), "correct_flags": len(hits & truth), "false_flags": len(hits - truth),
            "undetected": len(truth - hits), "compatible_unflagged": len(all_ids - (truth | hits))}


def parse_case(r):
    return {k: int(v) if v.isdigit() else (v or None) for k, v in r.items()}


def matched_sites(p):
    cases = [parse_case(row) for row in records("sites.csv")]
    results = {}
    s = p["sensitivity"]
    labor = p["labor_assumptions"]
    for cond in ("B", "C", "D"):
        io = {r["id"]: case_inputs(r, cond) for r in cases}
        state = {k: meter(info) for k, info in io.items()}
        direct = {k for k, info in io.items() if info["count"] is not None and info["count"] < info["claim"]}
        energy = {k for k in state if state[k] == "tension"}
        baseline = {k for k, info in io.items() if conventional(info)}
        new = energy - direct
        result = {"status": state, "counts_only": score(cases, direct), "meter_only": score(cases, energy),
                  "same_input_manual_disagreements": sorted(baseline ^ energy),
                  "combined": score(cases, energy | direct), "additional_to_counts": sorted(new),
                  "meter_flag_as_legal_proxy_in_paired_worlds": {
                      "twins": 2 * len(cases), "unrestricted_held": len(energy),
                      "restricted_missed": len(cases) - len(energy)}}
        if cond != "B":
            def conflicts(**kw):
                return sum(meter(info, **kw) == "tension" for info in io.values())
            result["meter_flags_by_error_multiple"] = {
                str(x): conflicts(error_multiple=x) for x in s["meter_error_multipliers"]}
            result["meter_flags_by_minimum_pct"] = {
                str(x): conflicts(minimum_pct=x) for x in s["assumed_minimum_scale_pct"]}
            minutes = (len(cases) * labor[f"minutes_per_site_{cond}"] +
                       len(new) * labor["extra_review_minutes"])
            cost = minutes * labor["usd_per_hour"] // 60
            result["illustrative_increment_to_count_check"] = {
                "minutes": minutes, "usd": cost, "usd_per_new_tension": ratio(cost, len(new)) if new else None,
                "additional_case_days": len(new) * labor["delay_days_if_new_exception"]}
        results[cond] = result
    marginal = results["D"]["illustrative_increment_to_count_check"]["usd"] - (
        results["C"]["illustrative_increment_to_count_check"]["usd"])
    extras = sorted(set(results["D"]["additional_to_counts"]) - set(results["C"]["additional_to_counts"]))
    results["additional_D_over_C"] = {"cases": extras, "incremental_usd": marginal,
                                     "usd_per_new_tension": ratio(marginal, len(extras)) if extras else None}
    naive = {r["id"] for r in cases if r["C_quality"] != "withheld" and r["meter_kwh"] < 40000}
    results["naive_fixed_grid_threshold"] = score(cases, naive)
    return results


def allocation(r):
    if r["permission"] != "yes":
        return "open"
    if r["assigned_elsewhere"] is None:
        return "open"
    if (r["assigned_here"] + r["assigned_elsewhere"] > r["document_mwh"]
            or any(r[k] != "yes" for k in ("unique_rate", "retired_for_claimant", "period_match", "market_match"))):
        return "conflict"
    return "passes-screen"


def energy_counter(row):
    # This toy contract assumes integer Wh endpoints and a non-wrapping counter.
    # A data sheet alone does not supply authorization or uninterrupted epoch evidence.
    if any(row[k] != "yes" for k in ("authority", "continuous_epoch", "same_asset_window")):
        return "open"
    if row["begin_mj"] is None or row["end_mj"] is None:
        return "open"
    delta = row["end_mj"] - row["begin_mj"]
    if delta < 0:
        return "conflict"
    return format(D(delta) / 3600000, "f")


def instruments():
    outcomes = {r["id"]: allocation(parse_case(r)) for r in records("instruments.csv")}
    counters = {r["id"]: energy_counter(parse_case(r)) for r in records("counters.csv")}
    balance = read("parameters.json")["toy_power_pool"]
    claim = balance["clean_mwh"]
    fossil = balance["other_mwh"]
    emitted = D(balance["other_t_per_mwh"]) * fossil
    rate = emitted / (claim + fossil)
    return {"outcomes": outcomes, "counts": dict(Counter(outcomes.values())), "gpu_counter_wh": counters,
            "power_pool_tco2e": {"physical_total": str(emitted),
                                 "same_grid_average": [str(claim * rate), str(fossil * rate)],
                                 "assigned_to_A": ["0", str(emitted)],
                                 "assigned_to_B": [str(emitted), "0"],
                                 "A_with_claim_B_uses_grid_average": ["0", str(fossil * rate)]}}


def report():
    params = read("parameters.json")
    return {"inventory": reconcile(), "physical": physical_comparisons(params),
            "constructed_cohorts": paired_cohorts(params),
            "constructed_sites": matched_sites(params), "constructed_instruments": instruments()}


def source_index():
    """Readable source locators from the same receipts used for the map."""
    rows = {s["id"][3:]: s for s in read("sources.json")}
    groups = [
        ("Decisions and governance", "NV-10K25 NV-H20 NV-Q1 NV-Proxy2024 NV-Proxy2025 NV-Proxy2026 NV-8Kvote NV-submissions"),
        ("Inventories by issue", "NV-2021 NV-2022 NV-2023 NV-2024 NV-2025 NV-2026"),
        ("Assurance and measurement criteria", "NV-AS21 NV-AS22 NV-PWC23 NV-PWC24 NV-PWC25 NV-PWC26"),
        ("Questionnaires and California disclosures", "NV-CDP20 NV-CDP21 NV-CDP22 NV-CDP23 NV-WATER23 NV-VC24 NV-VC25 NV-SB253"),
        ("Product footprints and operating records", "NV-H100 NV-B200 NV-PCF NV-Fleet NV-Program NV-Collection NV-Reports"),
        ("Separate company comparators", "TS-invest TS-20F24 TS-20F25 TS-2025 MS-2026"),
        ("Accounting references and example factors", "GHG-C1 GHG-C4 GHG-C11 GHG-S2 GHG-S2err EPA-data EPA-v13 EPA-notes"),
    ]
    lines = ["# Environmental evidence register", "[Study](README.md) · [繁體中文](zh-Hant.md) · "
             "[Machine receipts](sources.json) · [Map entries](ecosystem.json)",
             "The short names below omit the EN- prefix. Dates in the right column are conservative study cutoffs. "
             "An issuer date may identify a measurement period, response, signature, article or status date. "
             "The date of a signed review can inform the corresponding internal chronology. "
             "It does not establish first public release. Page numbers count from the first page of the PDF.",
             "The receipts preserve issuer, URL, locator, date basis, byte length, UTC retrieval, SHA-256 and a "
             "lineage label. Shared labels identify overlapping information. Different labels can still rely on "
             "common datasets or assumptions. Each publisher retains its own rights."]
    for title, names in groups:
        lines.extend(["## " + title, "| Record and location | What to inspect | Public by |\n| --- | --- | --- |"])
        for name in names.split():
            r = rows.pop(name)
            name_prefix = "" if r["title"].startswith(r["issuer"] + " ") else r["issuer"] + ", "
            record = (f'<a name="{name.lower()}"></a>[{name}]({r["url"]}) · {name_prefix}'
                      f'{r["title"]}. {r["locator"]}')
            lines[-1] += f'\n| {record} | {r["observation"]} | {r["publicBy"]} · {r["publicBasis"]} |'
    if rows:
        raise ValueError(f"Unlisted sources: {list(rows)}")
    return "\n\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate results.json and SOURCES.md.")
    args = parser.parse_args()
    result = json.dumps(report(), ensure_ascii=False, indent=2) + "\n"
    if args.write:
        (HERE / "SOURCES.md").write_text(source_index(), encoding="utf-8")
        (HERE / "results.json").write_text(result, encoding="utf-8")
    else:
        print(result, end="")
