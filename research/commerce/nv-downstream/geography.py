"""Reconcile revenue presentation on a fixed sales population. All money in USD millions.

The path expressions name published columns, never customers or physical routes.
Calendar availability is an input to each expression, including both sides of differences.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from itertools import product
import re

from extract import read


AREA = ("United States", "Taiwan", "China including Hong Kong", "Residual")
# Within a row, quarter columns precede year-to-date columns. B means bill-to and
# H means direct customer headquarters. The third field gives dates in print order.
VIEWS = {
    "K24": ("B", "FY24 FY23 FY22", "2024-01-28 2023-01-29 2022-01-30"),
    "Q251": ("B", "25Q1 24Q1", "2024-04-28 2023-04-30"),
    "Q252": ("B", "25Q2 24Q2 25H1 24H1", "2024-07-28 2023-07-30"),
    "Q253": ("B", "25Q3 24Q3 25M9 24M9", "2024-10-27 2023-10-29"),
    "K25": ("B", "FY25 FY24 FY23", "2025-01-26 2024-01-28 2023-01-29"),
    "Q261": ("B", "26Q1 25Q1", "2025-04-27 2024-04-28"),
    "Q262": ("B", "26Q2 25Q2 26H1 25H1", "2025-07-27 2024-07-28"),
    "Q263": ("H", "26Q3 25Q3 26M9 25M9", "2025-10-26 2024-10-27"),
    "K26": ("H", "FY26 FY25 FY24", "2026-01-25 2025-01-26 2024-01-28"),
    "Q271": ("H", "27Q1 26Q1", "2026-04-26 2025-04-27"),
    "Q272": ("H", "27Q2 26Q2 27H1 26H1", "2026-07-26 2025-07-27"),
    "Q273": ("H", "27Q3 26Q3 27M9 26M9", "2026-10-25 2025-10-26"),
}
COUNTRY = re.compile(
    r"United States|Taiwan|Singapore|China \(including Hong Kong\)|Other(?: countries)?|Total revenue"
)
KEYS = {"United States": "US", "Taiwan": "TW", "Singapore": "SG",
        "China (including Hong Kong)": "CNHK", "Other": "Other", "Other countries": "Other",
        "Total revenue": "World"}
PREFIX = "DN-NV-"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def extract_columns(folder, catalog):
    """Find one geographic table in each primary filing and check its row and date layout."""
    tables = {}
    for key, (basis, order, dates) in VIEWS.items():
        source = catalog[PREFIX + key]
        text = read((folder / source["file"]).read_bytes())
        rows = []
        # Anchor on labels and currency punctuation, then check nearby period headings.
        for first in re.finditer(r"United States (?:\([0-9]+\) )?\$ [0-9]", text):
            start = first.start()
            before = text[max(0, start - 1100):start]
            clock = "billing" if basis == "B" else "headquarters"
            if clock not in before.lower() or "Ended" not in before:
                continue
            header = before[before.rfind("Ended"):]
            unique_dates = dates.split()
            printed = unique_dates * (len(order.split()) // len(unique_dates))
            spelled = [date.fromisoformat(d).strftime("%b %d, %Y") for d in printed]
            if not (" ".join(spelled) in header or
                    " ".join(date.fromisoformat(d).strftime("%B %d, %Y") for d in printed) in header):
                continue
            width = len(order.split())
            total = re.search(r"Total revenue ((?:\$ [0-9,]+ ?)+)", text[start:start + 530])
            if not total:
                continue
            table = text[start:start + total.end()].strip()
            parts = COUNTRY.split(table)
            labels = COUNTRY.findall(table)
            values = {}
            for label, block in zip(labels, parts[1:], strict=True):
                payload = re.sub(r"^\s*\([0-9]\)", "", block)
                cells = payload.replace("$", " ").replace(",", "").split()
                require(KEYS[label] not in values and len(cells) == width
                        and all(cell.isdecimal() for cell in cells), f"bad {key} {label} cells")
                values[KEYS[label]] = list(map(int, cells))
            expected = {"US", "TW", "CNHK", "Other", "World"}
            if basis == "B" and key != "K24":
                expected.add("SG")
            require(set(values) == expected, f"geographic labels differ in {key}")
            rows.append({"source": source["id"], "basis": basis, "columns": order.split(),
                         "ends": printed, "start": start, "stop": start + len(table), "USDm": values})
        require(len(rows) == 1, f"expected one geographic revenue table for {key}, got {len(rows)}")
        tables[key] = rows[0]
    return tables


@dataclass(frozen=True)
class Measure:
    vector: tuple[int, ...]
    # Error allowance expressed as an integer count of half-million increments.
    radius: tuple[int, ...]
    total: int
    total_radius: int
    available: str
    path: str

    def __sub__(self, right):
        v = tuple(a - b for a, b in zip(self.vector, right.vector, strict=True))
        require(min(v) >= 0, "negative result of period subtraction")
        return Measure(v, tuple(a + b for a, b in zip(self.radius, right.radius, strict=True)),
                       self.total - right.total, self.total_radius + right.total_radius,
                       max(self.available, right.available), f"({self.path} - {right.path})")


def observations(tables, catalog, through="2026-12-17"):
    require(date.fromisoformat(through).isoformat() == through, "expected an ISO date")
    require(not tables.keys() - VIEWS.keys(), "unrecognized geographic table")
    known = {}
    by_period = {}
    for code, (basis, order, dates) in VIEWS.items():
        document = catalog.get(PREFIX + code)
        if not document or document["known"] > through:
            continue
        require(code in tables, "absent geographic table " + code)
        item = tables[code]
        columns = order.split()
        expected_dates = dates.split() * (len(columns) // len(dates.split()))
        require(item["source"] == document["id"] and item["columns"] == columns
                and item["basis"] == basis and item["ends"] == expected_dates
                and item["ends"][0] == document["filing"]["periodEndOrEvent"],
                f"incompatible filing dates or columns {code}")
        keys = {"US", "TW", "CNHK", "Other", "World"}
        if basis == "B" and code != "K24":
            keys.add("SG")
        data = item["USDm"]
        require(set(data) == keys and all(len(v) == len(columns) and
                all(type(n) is int and n >= 0 for n in v) for v in data.values()),
                f"unexpected geographic values {code}")
        for i, period in enumerate(columns):
            world = data["World"][i]
            v = (data["US"][i], data["TW"][i], data["CNHK"][i],
                 data["Other"][i] + (data["SG"][i] if "SG" in data else 0))
            require(world > 0 and sum(v) == world, f"geography does not foot {code} {period}")
            path = code + "." + period
            measure = Measure(v, (1, 1, 1, 2 if "SG" in data else 1), world, 1,
                              document["known"], path)
            known[path] = measure
            # Comparatives are checks on the published presentation. They do not
            # change the historical date of the original column.
            key = (basis, period)
            record = (v, world, item["ends"][i])
            require(by_period.setdefault(key, record) == record, f"comparatives changed {key}")
    return known


def bounds(left, right):
    """Nominal TV distance and conservative rounding interval under common total.

    Any subset's net change equals minus its complement's. Use the smaller summed
    half-width. Bound the maximum over all subsets, including the empty subset.
    """
    require(left.total == right.total, "different worldwide revenue")
    change = tuple(y - x for x, y in zip(left.vector, right.vector, strict=True))
    require(sum(change) == 0, "unequal populations")
    minimum = sum(max(x, 0) for x in change)
    require(minimum * 2 == sum(abs(x) for x in change), "total variation mismatch")
    error = [x + y for x, y in zip(left.radius, right.radius, strict=True)]
    lower = upper = 0
    for mask in product((0, 1), repeat=4):
        shift = sum(m * d for m, d in zip(mask, change, strict=True))
        r = sum(m * e for m, e in zip(mask, error, strict=True))
        r = min(r, sum(error) - r)
        lower = max(lower, 2 * shift - r)
        upper = max(upper, 2 * shift + r)
    require(0 <= lower <= 2 * minimum <= upper, "invalid rounding bounds")
    return {
        "billing": left.path, "headquarters": right.path,
        "available": max(left.available, right.available),
        "billingUSDm": list(left.vector), "headquartersUSDm": list(right.vector),
        "worldUSDm": left.total, "changeUSDm": list(change), "minimumUSDm": minimum,
        "minimumPercent": round(minimum * 100 / left.total, 3),
        "roundingUSDm": [lower / 2, upper / 2],
        "worldRadiusUSDm": min(left.total_radius, right.total_radius) / 2,
    }


def compare(tables, catalog, through="2026-12-17"):
    """Publish a result only once every operand is available on its own clock."""
    m = observations(tables, catalog, through)

    def difference(path):
        parts = path.split()
        if any(key not in m for key in parts):
            return None
        result = m[parts[0]]
        for key in parts[1:]:
            result -= m[key]
        return result

    # Expressions are in subtraction order. An absent or later column leaves
    # the comparison unavailable. No future operand is used to build a result.
    pairs = [
        ("25H1", "Q252.25H1", "Q263.25M9 Q263.25Q3"),
        ("25Q3", "Q253.25Q3", "Q263.25Q3"),
        ("25M9", "Q253.25M9", "Q263.25M9"),
        ("26H1", "Q262.26H1", "Q263.26M9 Q263.26Q3"),
        ("FY24", "K24.FY24", "K26.FY24"),
        ("FY25", "K25.FY25", "K26.FY25"),
        ("25Q4", "K25.FY25 Q253.25M9", "K26.FY25 Q263.25M9"),
        ("26Q1", "Q261.26Q1", "Q271.26Q1"),
        ("26Q2", "Q262.26Q2", "Q263.26M9 Q263.26Q3 Q271.26Q1"),
        ("26Q2-direct", "Q262.26Q2", "Q272.26Q2"),
        ("26H1-direct", "Q262.26H1", "Q272.26H1"),
    ]
    result = {}
    for name, left, right in pairs:
        b = difference(left)
        h = difference(right)
        if b is not None and h is not None:
            result[name] = bounds(b, h)
    for base in ("26H1", "26Q2"):
        if base + "-direct" in result and base in result:
            require(result[base]["changeUSDm"] == result[base + "-direct"]["changeUSDm"],
                    "subsequent explicit comparative disagrees")
    return result
