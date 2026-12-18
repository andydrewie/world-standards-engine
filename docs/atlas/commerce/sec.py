"""Official exhibit and filing links. Check these exact paths against the local source ledgers."""
ORIGIN = "https://www.sec.gov/Archives/edgar/"
ISSUER = ORIGIN + "data/1045810/"
AGREEMENT = ORIGIN + "data/1769628/000176962826000129/ex1011.htm"
RECORDS = {
    "wiretime": (
        ("DN-CW40", AGREEMENT, "Exhibit 10.1 §§2.04, 4.02, 8.04 and 9.01",
         "附件 10.1 第 2.04、4.02、8.04 及 9.01 條"),
    ),
    "postdraw": (
        ("DN-CW40", AGREEMENT, "Exhibit 10.1 §§1.01, 1.05, 2.03(b), 5.22 and 5.29",
         "附件 10.1 第 1.01、1.05、2.03(b)、5.22 及 5.29 條"),
    ),
    "minimum": (
        ("DN-CW40", AGREEMENT, "Exhibit 10.1 §§1.01, 2.03(b) and 4.02(j)",
         "附件 10.1 第 1.01、2.03(b) 及 4.02(j) 條"),
    ),
    "edgar": (
        ("staff", ISSUER + "000000000025007684/filename1.pdf",
         "Staff letter p. 1, comment 1", "證交會人員來函第 1 頁，意見 1"),
        ("c192", ISSUER + "000104581025000192/filename1.htm",
         "NVIDIA response 1, outside-China paragraph", "NVIDIA 回函第 1 點，中國境外市場段落"),
        ("q2", ISSUER + "000104581025000209/nvda-20250727.htm",
         "Q2 10-Q, Item 2 pp. 24–25", "第二季 10-Q，第 2 項第 24 至 25 頁"),
        ("cfo2", ISSUER + "000104581025000207/q2fy26cfocommentary.htm",
         "8-K Exhibit 99.2, H20 reconciliation", "8-K 附件 99.2，H20 調節表"),
        ("idx13", ORIGIN + "daily-index/2026/QTR1/master.20260113.idx",
         "13 January dissemination index, lines 72–74", "1 月 13 日發布索引，第 72 至 74 行"),
    ),
    "proxy": (
        ("k0", ISSUER + "000104581025000082/nvda-20250409.htm",
         "8-K, Item 8.01, notice and filing dates", "8-K 第 8.01 項，通知及申報日期"),
        ("PROXY2026", ISSUER + "000104581026000036/nvda-20260512.htm",
         "DEF 14A pp. 44–48, goals, caps and reconciliation", "DEF 14A 第 44 至 48 頁，目標、上限及調節表"),
        ("MA20260512", ORIGIN + "daily-index/2026/QTR2/master.20260512.idx",
         "12 May dissemination index, line 113", "5 月 12 日發布索引，第 113 行"),
    ),
}
URLS = frozenset(url for group in RECORDS.values() for _, url, _, _ in group)


def links(key, lang):
    return ("**SEC records**" if not lang else "**美國證交會原始資料**") + " · " + " · ".join(
        f"[{labels[lang]}]({url})" for _, url, *labels in RECORDS[key])
