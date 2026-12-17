"""Crosswalk for the NVIDIA diagram. Pair each scope with its first usable public version."""

# Known dates come from the dated project view. Check against records() in claims.py.
# Several observations share a publication. In particular, the agreement and the
# related filing describe one facility.
REFERENCES = (
    ("foundry", "2026-02-25", "UP-085", "nv26", "NVIDIA", "TSMC", "foundry",
     "NVIDIA names TSMC as a foundry. The filing identifies no specific fab or lot.",
     "NVIDIA 列出台積電為晶圓代工廠，未指明廠址或批次。"),
    ("memory", "2026-02-25", "UP-082", "nv26", "NVIDIA", "SK hynix", "memory",
     "The same filing names SK hynix for memory without specifying models or quantities.",
     "同一份申報列出記憶體供應商 SK hynix，未載明型號或數量。"),
    ("package", "2025-04-14", "UP-068", "nv-az", "NVIDIA", "SPIL", "packaging",
     "NVIDIA names SPIL in an Arizona packaging and test plan. The start of operations is unverified.",
     "NVIDIA 亞利桑那州封測計畫列出矽品，未確定商轉日期。"),
    ("rack", "2025-11-17", "DN-034", "DN-QCT25", "NVIDIA", "Quanta Cloud Technology", "rack integration",
     "Quanta Cloud Technology (QCT) described its AI POD for SC25 without identifying a deployment.",
     "廣達雲端科技（QCT）介紹將在 SC25 展示的 AI POD，未提供部署紀錄。"),
    ("factory", "2026-07-30", "DN-036", "DN-WIS26", "Wistron", "NVIDIA", "manufacturing",
     "NVIDIA reported GB300 production at Wistron D1 in Fort Worth without specifying output.",
     "NVIDIA 說明緯創沃斯堡 D1 廠生產 GB300，未指明產量。"),
    ("module", "2026-10-30", "DN-038", "DN-DSX", "NVIDIA", "Hon Hai", "modular integration",
     "Hon Hai described a DSX POD demonstration. Site acceptance requires separate proof.",
     "鴻海介紹 DSX POD 展示。現場驗收須另查。"),
    ("vendor", "2026-03-03", "DN-055", "DN-ING25", "NVIDIA", "Ingram Micro", "distribution",
     "Ingram Micro named NVIDIA as a vendor. Check the terms for each order.",
     "英邁將 NVIDIA 列為供應商，訂單條款須逐筆確認。"),
    ("award", "2025-09-23", "DN-053", "DN-NET25", "NVIDIA", "TD SYNNEX", "distribution recognition",
     "NVIDIA recognized TD SYNNEX for distribution. No particular delivery is identified.",
     "NVIDIA 肯定 TD SYNNEX 的經銷表現，未指明特定交貨。"),
    ("operator", "2026-11-12", "DN-080", "DN-CW26Q3", "NVIDIA", "CoreWeave", "GPU dependence",
     "CoreWeave reported using NVIDIA GPUs. Individual devices remain unverified.",
     "CoreWeave 表示使用 NVIDIA GPU，未獨立核實個別設備。"),
    ("service", "2023-08-14", "DN-062", "DN-P5", "NVIDIA", "Amazon Web Services", "cloud availability",
     "The August version of the July AWS announcement describes H100 EC2 P5 availability without naming a tenant.",
     "AWS 7 月公告的 8 月版本說明推出搭載 H100 的 EC2 P5，未指明租戶。"),
    ("borrower", "2026-03-31", "FN-036", "CW-DDTL40", "CoreWeave",
     "CoreWeave Compute Acquisition Co. VIII, LLC", "limited recourse",
     "CoreWeave reported a facility for its subsidiary. The parent guarantee covers specified bad acts.",
     "CoreWeave 申報子公司取得融資額度，母公司僅就特定不當行為提供保證。"),
    ("bank", "2026-03-31", "DN-103", "DN-CW40", "CoreWeave Compute Acquisition Co. VIII, LLC",
     "MUFG Bank, Ltd.", "device evidence terms",
     "MUFG Bank, Ltd. is the administrative agent. On receipt of the specified GPU list, the borrower owes commercially reasonable efforts to send copies.",
     "MUFG Bank, Ltd. 為行政代理行。借款人收到指定 GPU 清單後才須盡商業上合理努力提供副本。"),
    ("bank", "2026-03-31", "FN-030", "CW-DDTL40A", "MUFG Bank, Ltd.",
     "CoreWeave Compute Acquisition Co. VIII, LLC", "lender",
     "MUFG also signed as one lender. Its individual balance and any link to a chip remain unknown.",
     "MUFG 另以貸款人之一的身分簽約。個別餘額與特定晶片的關係均未確認。"),
)


def crosswalk(lang):
    columns = ("Public version | Row · source | What the record supports",
               "可用版本日期 | 紀錄 · 來源 | 紀錄涵蓋範圍")[lang]
    lines = [f"| {columns} |", "| --- | --- | --- |"]
    for _, date, row, source, _, _, _, en, zh in REFERENCES:
        lines.append(f"| {date} | `{row}` · `{source}` | {(en, zh)[lang]} |")
    return "\n".join(lines)


def verify():
    """Check names, dates, relationships and filing overlap in the dated commerce index."""
    from xml.etree import ElementTree as ET

    from wse.commerce.ecosystem import index
    from .catalog import CODES, Graph, HERE, PLATES
    from .ecosystem import SECTORS

    view = index("2026-12-17")
    rows = {row["id"]: row for row in view["links"]}
    plate = next(p for p in PLATES if p.key == "ecosystem")
    corporate = {key for _, members, _ in SECTORS for key in members}
    if corporate != {r[0] for r in REFERENCES} - {"borrower", "bank"}:
        raise ValueError("Mismatched role list")
    aliases = {"rack": "QCT", "service": "AWS"}
    graph = Graph(plate, "en")
    for node, date, key, source, start, stop, relation, _, _ in REFERENCES:
        r = rows[key]
        expected = (date, source, start, stop, relation, "documented", False)
        observed = tuple(r[k] for k in ("known", "source", "from", "to", "relationship", "status",
                                        "maySatisfyTransaction"))
        if observed != expected:
            raise ValueError(f"Check the role and date for {key}")
        if node in corporate:
            company = start if stop == "NVIDIA" else stop
            if "NVIDIA" not in (start, stop) or graph.nodes[node][0] != aliases.get(node, company):
                raise ValueError(f"Check the company for {key}")
        else:
            borrower = " ".join(graph.nodes["borrower"])
            party = graph.nodes["parent" if node == "borrower" else "bank"][0]
            if borrower not in (start, stop) or not any(value.startswith(party) for value in (start, stop)):
                raise ValueError(f"Check the facility participant for {key}")
    for keys in (("UP-085", "UP-082"), ("FN-030", "FN-036", "DN-103")):
        if len({rows[k]["overlap"] for k in keys}) != 1:
            raise ValueError("Check related publications")
    if rows["FN-030"]["sha256"] != rows["DN-103"]["sha256"]:
        raise ValueError("Check the bank's two roles in the same exhibit")
    edges = ["hub --- chip & systems & channel & cloud",
             *(f"{name} --- " + " & ".join(keys) for name, keys, _ in SECTORS),
             "facility --- borrower", "facility --- bank", "borrower --- parent"]
    for code in CODES:
        graph = Graph(plate, code)
        if graph.edges != edges:
            raise ValueError(f"Check undirected, separate branches in {graph.slug}")
        for suffix in ("", "-small"):
            path = HERE / f"{graph.slug}{suffix}.svg"
            doc = ET.parse(path)
            labels = [t.text for t in doc.findall(".//{http://www.w3.org/2000/svg}text")]
            for lines in (*graph.nodes.values(), *graph.meta.values()):
                for line in lines:
                    if not any(line.upper() in label.upper() for label in labels):
                        raise ValueError(f"Missing {line} in {path.name}")
    print(f"Matched {len(REFERENCES)} dated rows, two source overlaps and both role maps in both layouts")


if __name__ == "__main__":
    verify()
