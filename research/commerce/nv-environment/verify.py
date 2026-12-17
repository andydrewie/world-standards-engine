"""Check the local reproduction, then optionally compare the primary documents byte for byte."""
import argparse
from datetime import date, datetime
import csv
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlparse

import study


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def catalog():
    require((study.HERE / "SOURCES.md").read_text(encoding="utf-8") == study.source_index(), "Stale source index")
    sources = study.read("sources.json")
    registry = {s["id"]: s for s in sources}
    cutoff = date(2026, 12, 17)
    require(len(registry) == len(sources), "Duplicate source ID")
    require(len(registry) == len({s["file"] for s in sources}) == 48, "Source coverage")
    for s in sources:
        when = datetime.fromisoformat(s["retrieved"]).date()
        require(date.fromisoformat(s["publicBy"]) <= when <= cutoff, s["id"])
        require(s["file"] == Path(s["file"]).name and s["file"] not in {".", ".."}, s["id"])
        require(re.fullmatch("[0-9a-f]{64}", s["sha256"]) and s["bytes"] > 0, s["id"])
        require(urlparse(s["url"]).scheme == "https" and s["locator"] and s["publicBasis"], s["id"])
    links = study.read("ecosystem.json")
    require(len({e["id"] for e in links}) == len(links) == 20, "Observation coverage")
    required_fields = {"id", "known", "period", "from", "to", "relationship", "status", "en", "zh",
                       "limit", "limitZh", "source", "issuer", "url", "locator", "sha256", "root"}
    for link in links:
        require(set(link) == required_fields, link["id"])
        ref = registry[link["source"]]
        require(all(isinstance(v, str) and v.strip() for v in link.values()), link["id"])
        require(re.fullmatch(r"EN-\d{3}", link["id"]) and link["status"] == "documented", link["id"])
        require(link["known"] == ref["publicBy"], link["id"])
        require(all(link[k] == ref[k] for k in ("url", "sha256", "issuer", "root")), link["id"])
        require(all(len(link[k]) <= 240 for k in ("en", "zh", "limit", "limitZh")), link["id"])
    print(f"{len(sources)} source receipts, {len(links)} dated bilingual observations")
    return registry


def replay():
    p = study.read("parameters.json")
    r = study.report()
    require(r == study.read("results.json"), "Rebuild results with study.py --write")
    rows = r["inventory"]["reconciliation"]
    require({(q["edition"], q["period"]) for q in rows} ==
            {(e, f) for e in range(2021, 2027) for f in range(max(e-2, 2021), e+1)}, "Period coverage")
    require(len(rows) == len(study.records("inventory.csv")) == 15, "Duplicate periods")
    require(all(q["rounded_pct_matches"] for q in rows), "Matching percentages")
    mismatch = [(q["edition"], q["period"], q["reported_less_sum"]) for q in rows if q["reported_less_sum"]]
    require(mismatch == [(2022, 2021, 102025), (2023, 2021, 102025)], "Unexpected reconciliation")
    delta = r["inventory"]["FY23_revision"]
    require(delta["scope3_reported"] == sum(delta[k] for k in ("c1", "c2", "c6")), "Recast components")
    first, second = r["constructed_cohorts"]
    require(first["count"] == 2 * second["count"], "Cohorts must differ")
    for key, amount in (("purchase_usd", 1000000), ("purchase_tco2e", 215),
                        ("lifetime_kwh", 800000), ("use_tco2e", 320)):
        require(study.D(first[key]) == study.D(second[key]) == amount, f"Constructed cohorts {key}")
    cases = [study.parse_case(row) for row in study.records("sites.csv")]
    require(len(cases) == len({q["id"] for q in cases}) == 16 and sum(map(study.actual, cases)) == 8,
            "Unbalanced challenge set")
    for q in cases:
        true_load = q["truth_active"] * q["hours"] * q["actual_w"]
        demand = true_load + 1000 * (q["actual_other"] - q["actual_aux"])
        require(q["actual_w"] >= (q["minimum_w"] or 0), q["id"])
        for cond in ("B", "C", "D"):
            i = study.case_inputs(q, cond)
            if i["status"] == "admitted":
                require(abs(demand - 1000 * i["meter"]) <= 1000 * i["error"], q["id"])
                require(q["actual_other"] >= i["other"], q["id"])
                require(i["aux"] is None or q["actual_aux"] <= i["aux"], q["id"])
            else:
                require("meter" not in i, "Inadmissible meter exposed")
            require("truth_active" not in i and "design" not in i, q["id"])
            if i["count"] is not None:
                require(q["truth_active"] == i["count"], "Wrong independent count")
    for condition, expected in {"B": [], "C": ["E02", "E07", "E14"],
                                "D": ["E02", "E05", "E07", "E09", "E14", "E16"]}.items():
        section = r["constructed_sites"][condition]
        require(section["meter_only"]["exceptions"] == expected, condition)
        require(not section["same_input_manual_disagreements"], f"Recheck spreadsheet parity for {condition}")
        # Each site becomes a pair, differing only in an external hypothetical restriction finding.
        twins = [(study.meter(study.case_inputs(q, condition)) == "tension", rule)
                 for q in cases for rule in (False, True)]
        wrong_hold = sum(alert and not rule for alert, rule in twins)
        missed = sum(rule and not alert for alert, rule in twins)
        require(section["meter_flag_as_legal_proxy_in_paired_worlds"] == {
            "twins": len(twins), "unrestricted_held": wrong_hold, "restricted_missed": missed}, condition)
        require(wrong_hold + missed == len(cases), condition)
    d = r["constructed_sites"]["D"]
    require(d["status"]["E04"] == "no-exclusion" and d["status"]["E11"] == "withheld", "Boundary checks")
    require(d["meter_flags_by_minimum_pct"]["80"] == 2, "Floor stress")
    marginal = r["constructed_sites"]["additional_D_over_C"]
    require(marginal["cases"] == ["E05", "E09", "E16"] and marginal["incremental_usd"] == 590,
            "Marginal costs")
    require(r["constructed_sites"]["naive_fixed_grid_threshold"]["false_flags"] == 5, "Adverse control")
    for row in study.records("instruments.csv"):
        require(study.allocation(study.parse_case(row)) == row["expected"], row["id"])
    for row in study.records("counters.csv"):
        require(study.energy_counter(study.parse_case(row)) == row["expected"], row["id"])
    pool = r["constructed_instruments"]["power_pool_tco2e"]
    for key in ("same_grid_average", "assigned_to_A", "assigned_to_B"):
        require(sum(map(study.D, pool[key])) == study.D(pool["physical_total"]), key)
    require(sum(map(study.D, pool["A_with_claim_B_uses_grid_average"])) == 30, "Residual allocation")
    require(r["physical"]["baseboards"]["board_delta_kg"] == 962, "PCF units")
    require(p["products"]["B200"]["fp16_pflops"] > p["products"]["H100"]["fp16_pflops"], "Board mix")
    print("15 period-edition reconciliations including two repeated differences, 16 toy sites, "
          "32 legal twins per condition plus 9 allocation and 7 counter tests replayed")


def column(doc, number, period):
    # Preserve the column position. Matching a value anywhere on a page would accept a shifted year.
    words = doc[number - 1].get_text("words")
    head = next(w for w in words if w[0] > 350 and w[4] == f"FY{period%100}")
    x = (head[0] + head[2]) / 2
    cells = []
    for w in sorted(words, key=lambda z: z[1]):
        if abs((w[0] + w[2]) / 2 - x) >= 20 or w[1] <= head[1]:
            continue
        word = w[4]
        if word == "12,9521":  # Superscript footnote 1 in FY25 p.29
            word = "12,952"
        if re.fullmatch(r"[\d,]+[a-z%]?", word):
            cells.append(int(re.sub(r"[^0-9]", "", word)))
    return cells


def numbers(doc, row):
    year, period = row["edition"], row["period"]
    ghg_page, energy_page = {2021: (73, 75), 2022: (52, 54), 2023: (37, 38),
                             2024: (29, 30), 2025: (29, 30), 2026: (30, 31)}[year]
    base = column(doc, ghg_page, period)
    if year == 2021:
        cells = [base[0], base[5], *column(doc, 74, period)[1:11]]
    elif year == 2022:
        cells = [base[0], base[5], *base[9:19]]
    elif year == 2023:
        # FY21 and FY22 lack a numeric chemicals row above the Scope 2 subtotal.
        cells = [base[0], base[-12], *base[-10:]]
    else:
        cells = [base[0], base[1], *base[3:13]]
    keys = ["scope1", "scope2_market", "scope2_location", "scope3_reported",
            *[f"c{n}" for n in range(1, 9)]]
    require(cells == [row[k] for k in keys], f"GHG column {year} / {period}: {cells}")
    energy = column(doc, energy_page, period)
    start = next(i for i, v in enumerate(energy) if v > 100000)
    values = energy[start:]
    if year == 2021:
        observed = [values[0], values[2], values[4], values[5]]
    else:
        pct_position = 6 if year == 2022 else 7 if (year, period) == (2026, 2026) else 5
        observed = [values[0], values[1], values[2] + values[3], values[pct_position]]
    require(observed == [row[k] for k in ("total_energy_mwh", "nonrenewable_mwh", "renewable_mwh", "matched_pct")],
            f"Energy column {year} / {period}: {values}")
    return len(cells) + len(observed)


def published_criteria(folder):
    """Confirm selected status and method anchors on their attributed pages."""
    import pymupdf

    def page(name, n):
        with pymupdf.open(folder / f"{name}.pdf") as doc:
            return " ".join(doc[n - 1].get_text().split()).lower()

    for year, pg in [(20, 44), (21, 51), (22, 47), (23, 65)]:
        text = page(f"NV-CDP{year}", pg)
        heading = "use of sold products evaluation status"
        require(heading in text and text.split(heading, 1)[1].startswith(" relevant, not yet calculated"),
                f"Category 11 status for CDP {year}")
        if year == 23:
            require("end of life" in text.split(heading, 1)[1][:180], "CDP 2023 explanation")
    for source, n, terms in (
        ("NV-CDP20", 40, ("224687", "indirect purchasing only")),
        ("NV-CDP21", 47, ("1,857,415", "carnegie mellon", "partners 0")),
        ("NV-CDP22", 43, ("2,506,722", "carnegie mellon", "partners 0")),
        ("NV-CDP23", 58, ("1,755,666", "purchase order receipt", "partners 0")),
        ("NV-PWC24", 12, ("category 1", "change in emissions factors")),
        ("NV-PWC25", 7, ("purchased goods and services", "spend-based method")),
        ("NV-PWC26", 5, ("supplier-specific emission factors", "quantities purchased", "spend-based")),
        ("NV-2024", 20, ("over 60% of our scope 3 category 1",)),
        ("NV-2025", 20, ("over 80% of our scope 3 category 1",)),
        ("NV-2026", 21, ("audits on 45%", "past two years to 93%")),
        ("MS-2026", 3, ("9,044,000",)),
        ("MS-2026", 12, ("78%", "imec.netzero")),
        ("TS-2025", 98, ("2,109", "1,702", "1,966", "860", "412")),
    ):
        text = page(source, n)
        require(all(token in text for token in terms), f"Source anchor {source} p.{n}")
    article = (folder / "NV-PCF.html").read_text("utf-8")
    require(all(v["grams_per_exaflop"] in article for v in study.read("parameters.json")["products"].values()),
            "Embodied intensity")


def original_documents(folder, registry, annual_only=False):
    import pymupdf
    annual_files = {f"NV-{year}.pdf" for year in range(2021, 2027)}
    for s in registry.values():
        if annual_only and s["file"] not in annual_files:
            continue
        path = folder / s["file"]
        require(path.is_file() and path.stat().st_size == s["bytes"], f"Source length changed: {path.name}")
        with path.open("rb") as f:
            require(hashlib.file_digest(f, "sha256").hexdigest() == s["sha256"], f"Source changed: {path.name}")
        if path.suffix == ".pdf":
            with pymupdf.open(path) as doc:
                require(len(doc) == s["pages"], path.name)
    count = 0
    for row in study.records("inventory.csv"):
        with pymupdf.open(folder / f'NV-{row["edition"]}.pdf') as doc:
            count += numbers(doc, {k: int(v) for k, v in row.items()})
    if annual_only:
        print(f"Only the six annual PDF hashes and {count} annual values checked against primary files")
        return
    published_criteria(folder)
    params = study.read("parameters.json")
    with (folder / "EPA-v13.csv").open(encoding="utf-8-sig", newline="") as f:
        rates = {row[0]: row[4:7] for row in csv.reader(f)}
    for code, expected in params["epa_rates"]["factors"].items():
        require(rates[code] == expected, f"EPA factor {code}")
    for product, pc in params["products"].items():
        with pymupdf.open(folder / f"NV-{product}.pdf") as doc:
            for i, token in [(1, f'{pc["fp16_pflops"]} PFLOPS'), (2, f'{pc["supplier_mass_above_pct"]}%'),
                             (3, f'{pc["board_kg_co2e"]:,} kg'), (3, f'{pc["memory_kg"]:,}'),
                             (3, str(pc["thermal_kg"])), (3, str(pc["ic_kg"]))]:
                require(token in " ".join(doc[i-1].get_text().split()), f"{product} p.{i}: {token}")
    index = json.loads((folder / "NV-submissions.json").read_text("utf-8"))["filings"]["recent"]
    for key in ("NV-Proxy2024", "NV-Proxy2025", "NV-Proxy2026", "NV-8Kvote", "NV-10K25", "NV-H20", "NV-Q1"):
        s = registry["EN-" + key]
        acc, filename = s["url"].split("/")[-2:]
        i = next(i for i, raw in enumerate(index["accessionNumber"]) if raw.replace("-", "") == acc)
        require(index["filingDate"][i] == s["publicBy"] and index["primaryDocument"][i] == filename, key)
    print(f"{len(registry)} native hashes, {count} annual values, four EPA rows, "
          "two baseboard records, selected source anchors and seven SEC dates checked")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument("--documents", type=Path, help="Optional folder containing the original primary records")
    scope.add_argument("--annual-only", type=Path, help="Check only six source PDFs against the inventory")
    opts = parser.parse_args()
    records_by_id = catalog()
    replay()
    if opts.documents:
        original_documents(opts.documents, records_by_id)
    elif opts.annual_only:
        original_documents(opts.annual_only, records_by_id, annual_only=True)
    else:
        print("Original bytes were not checked. Pass --documents for source verification.")
