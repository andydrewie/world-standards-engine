"""Replay the TWSE Taiwan 20 extracts independently of the evaluator. Python 3.12."""
import argparse
from datetime import date
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
SOURCES = json.loads((HERE / "sources.json").read_bytes())
COHORT = "2330 2303 2454 3711 2317 2382 3231 4938 2324 2308 6505 2002 1101 2603 2618 2412 2881 2882 2891 1216".split()
BASIC, SALES, GENERAL, FINANCE, GHG, ENERGY, HUMAN = (
    "t187ap03_L", "t187ap05_L", "t187ap07_L_ci", "t187ap07_L_fh",
    "t187ap46_L_1", "t187ap46_L_2", "t187ap46_L_5",
)
# Keep these fields verbatim, including TWSE's trailing spaces. Omit personal/contact details.
IDENTITY = (
    "出表日期", "公司代號", "公司名稱", "公司簡稱", "產業別", "營利事業統一編號",
    "上市日期", "網址", "普通股每股面額", "已發行普通股數或TDR原股發行股數", "特別股",
    "實收資本額", "編制財務報表類型",
)
FINANCIAL = {
    GENERAL: {"assets": "資產總計", "liabilities": "負債總計", "equity": "權益總計",
              "currentAssets": "流動資產", "currentLiabilities": "流動負債",
              "nonCurrentAssets": "非流動資產", "nonCurrentLiabilities": "非流動負債"},
    FINANCE: {"assets": "資產總額", "liabilities": "負債總額", "equity": "權益總額",
              "cash": "現金及約當現金", "loans": "貼現及放款－淨額",
              "investments": "透過其他綜合損益按公允價值衡量之金融資產",
              "equipment": "不動產及設備－淨額", "contractAssets": "保險合約資產及再保險合約資產－淨額",
              "contractLiabilities": "保險合約負債及再保險合約負債", "deposits": "存款及匯款"},
}
SALES_MAP = {
    "revenue": ("營業收入-當月營收", "2026-11"),
    "revenuePrior": ("營業收入-去年當月營收", "2025-11"),
    "revenueYtd": ("累計營業收入-當月累計營收", "2026-01/2026-11"),
    "revenuePriorYtd": ("累計營業收入-去年累計營收", "2025-01/2025-11"),
    "revenuePrevious": ("營業收入-上月營收", "2026-10"),
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def roc(value):
    return date(1911 + int(value[:3]), int(value[3:5]), int(value[5:])).isoformat()


def boundary(text):
    # Match whole descriptions, never substrings that might silently discard exclusions.
    tag = text.strip()
    if tag in {"已完成合併財務報表之母子公司", "合併財務報表之母子公司"}:
        return "group"
    if tag in {"母公司", "僅母公司", "已完成母公司", "個體財報營運邊界"}:
        return "parent"
    return "reported"


def derive(code, native):
    """Transform only the pinned December edition. A later publication requires a new review."""
    sources, facts, absent = {}, {}, {}
    rows = {key: entry["fields"] for key, entry in native.items()}
    require((set(rows) == {BASIC, SALES, GENERAL, GHG, ENERGY, HUMAN}
             or set(rows) == {BASIC, FINANCE, GHG, ENERGY, HUMAN}), f"incomplete tables for {code}")
    for key, entry in native.items():
        row = entry["fields"]
        src = SOURCES[key]
        require(row["公司代號"] == code, "other issuer")
        require(roc(row["出表日期"]) == src["asOf"], "wrong version")
        if key in (GHG, ENERGY, HUMAN):
            require(row["報告年度"] == "114", "wrong ESG year")
        sources[key] = {
            **src, "locator": f"/{entry['index']} • 公司代號 {code}",
            "rowSha256": entry["rowSha256"], "projectionSha256": sha256(canonical(row)).hexdigest(),
            "rights": "FSC Securities and Futures Bureau via TWSE OpenAPI. Open Government Data License Taiwan 1.0. Selected fields and WSE mappings.",
        }

    def add(key, src, field, unit, period, scope, description, **annotations):
        raw = rows[src][field]
        if raw in ("N/A", "", "-"):
            absent[key] = {"source": src, "field": field, "raw": raw}
            return
        value = raw.removesuffix("%") if unit == "percent" else raw
        require(re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", value), f"{key} non-numeric input")
        require(unit != "percent" or raw.endswith("%"), "unknown percent scale")
        facts[key] = {
            "source": src, "field": field, "value": value, "unit": unit, "period": period,
            "scope": scope, "boundaryZh": description, "asOf": SOURCES[src]["asOf"], **annotations,
        }

    basic = rows[BASIC]
    common = "已發行普通股數或TDR原股發行股數"
    require(set(basic) == set(IDENTITY), "unexpected issuer fields")
    par = re.fullmatch(r"新台幣\s+([0-9.]+)元", basic["普通股每股面額"])
    require(par and Decimal(par[1]) * (int(basic[common]) + int(basic["特別股"])) ==
            Decimal(basic["實收資本額"]), "capital denomination not reconciled")
    for key, field, unit in (("capital", "實收資本額", "TWD"), ("commonShares", common, "shares"),
                             ("preferredShares", "特別股", "shares")):
        add(key, BASIC, field, unit, SOURCES[BASIC]["asOf"], "issuer", "上市發行人")
    if SALES in rows:
        require(rows[SALES]["資料年月"] == "11511", "wrong sales month")
        for name, (field, period) in SALES_MAP.items():
            add(name, SALES, field, "sales-unit", period, "sales-report", "上市公司每月營業收入彙總表列示範圍")
    bs = FINANCE if FINANCE in rows else GENERAL
    sheet = rows[bs]
    require(sheet["年度"] == "115" and sheet["季別"] == "3", "wrong balance sheet date")
    for key, field in FINANCIAL[bs].items():
        add(key, bs, field, "statement-unit", "2026-09-30", "statement", SOURCES[bs]["titleZh"] + "列示範圍")
    require(Decimal(facts["assets"]["value"]) == Decimal(facts["liabilities"]["value"]) +
            Decimal(facts["equity"]["value"]), "statement does not balance")
    for i, numeral in enumerate("一二三", 1):
        stem = "範疇" + numeral
        description = rows[GHG][stem + "資料邊界"]
        add("scope" + str(i), GHG, stem + "排放量(噸CO2e)", "tCO2e", "2025",
            boundary(description), description, verificationReportedZh=rows[GHG][stem + "取得驗證"])
    description = rows[ENERGY]["資料範圍"]
    add("renewables", ENERGY, "使用率(再生能源/總能源)", "percent", "2025", boundary(description),
        description, verificationReportedZh=rows[ENERGY]["取得驗證"])
    add("salary", HUMAN, "員工薪資平均數(仟元/人) ", "thousand-TWD/person", "2025", "reported",
        "人力發展表的員工薪資平均數，未另列母子公司或廠區邊界")
    site = basic["網址"].strip()
    return {
        "version": "1.0", "code": code, "nameZh": basic["公司名稱"], "shortZh": basic["公司簡稱"],
        "industryZh": rows[SALES]["產業別"] if SALES in rows else "金控業",
        "businessId": basic["營利事業統一編號"], "listed": date.fromisoformat(basic["上市日期"]).isoformat(),
        "website": site if site.startswith(("http://", "https://")) else "https://" + site,
        "facts": facts, "absent": absent, "sources": sources, "native": native,
    }


def extract(cache):
    projected = {code: {} for code in COHORT}
    for key, src in SOURCES.items():
        raw = (cache / (key + ".json")).read_bytes()
        require(sha256(raw).hexdigest() == src["sha256"] and len(raw) == src["size"],
                f"Different response for {key}. Keep a new edition separate.")
        for i, row in enumerate(json.loads(raw)):
            code = row["公司代號"]
            if code not in projected:
                continue
            require(key not in projected[code], f"duplicate issuer {code} in {key}")
            fields = {k: row[k] for k in IDENTITY} if key == BASIC else row
            if key == HUMAN:
                fields = {k: row[k] for k in ("出表日期", "公司代號", "報告年度", "公司名稱", "員工薪資平均數(仟元/人) ")}
            projected[code][key] = {"index": i, "rowSha256": sha256(canonical(row)).hexdigest(), "fields": fields}
    return projected


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--originals", type=Path, help="Compare to already acquired dated original JSON files.")
    parser.add_argument("--acquire", type=Path, help="Create a private local directory of current TWSE responses.")
    args = parser.parse_args()
    evidence = json.loads((HERE / "acquisition.json").read_bytes())
    require(set(evidence["catalog"]) == set(SOURCES), "incomplete catalog")
    for key, src in SOURCES.items():
        meta = evidence["catalog"][key]
        require(meta["資料下載網址"] == src["catalogResource"]
                and meta["授權方式"] == src["license"] == "政府資料開放授權條款-第1版"
                and meta["提供機關"] == src["providerZh"]
                and meta["計費方式"] == "免費"
                and src["url"] == "https://openapi.twse.com.tw/v1/opendata/" + key
                and evidence["references"]["swagger"]["url"] in meta["備註"], "source or rights mismatch")
    if args.acquire:
        args.acquire.mkdir(mode=0o700, exist_ok=False)
        for key, src in SOURCES.items():
            with urlopen(src["url"], timeout=40) as reply:
                require(reply.headers.get_content_type() == "application/json", f"Unavailable data {key}")
                payload = reply.read()
            require(isinstance(json.loads(payload), list), "Not a TWSE data table")
            (args.acquire / (key + ".json")).write_bytes(payload)
            print(key, sha256(payload).hexdigest(), "pinned" if sha256(payload).hexdigest() == src["sha256"] else "different")
    originals = extract(args.originals) if args.originals else {}
    count = 0
    for code in COHORT:
        raw = (HERE / f"{code}.json").read_bytes()
        require(sha256(raw).hexdigest() == evidence["issuerSha256"][code], f"Changed extract {code}")
        record = json.loads(raw)
        native = originals[code] if args.originals else record["native"]
        require(derive(code, native) == record, f"Changed mapping or source metadata for {code}")
        count += len(record["facts"])
    require(count == 392, "incomplete release population")
    print(len(COHORT), "TWSE issuers,", count, "mapped observations. Original response check:", bool(originals))
